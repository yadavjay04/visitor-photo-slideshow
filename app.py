import os, sqlite3, uuid, io
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO
from PIL import Image, UnidentifiedImageError

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / os.getenv("UPLOAD_FOLDER", "uploads")
DB_PATH = BASE_DIR / os.getenv("DATABASE_PATH", "instance/slideshow.db")
MAX_PHOTO_BYTES = int(os.getenv("MAX_UPLOAD_MB", "5")) * 1024 * 1024
MAX_PHOTOS = int(os.getenv("MAX_PHOTOS", "10"))
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_PHOTO_BYTES * MAX_PHOTOS
socketio = SocketIO(app, cors_allowed_origins=[])

def db():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS visitors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            visitor_id INTEGER NOT NULL REFERENCES visitors(id) ON DELETE CASCADE,
            filename TEXT UNIQUE NOT NULL,
            original_name TEXT NOT NULL,
            created_at TEXT NOT NULL,
            consent INTEGER NOT NULL DEFAULT 0
        )""")
init_db()

def get_visitor(token):
    if not token:
        return None
    with db() as con:
        return con.execute("SELECT * FROM visitors WHERE token=?", (token,)).fetchone()

def photo_json(row):
    return {"id": row["id"], "filename": row["filename"], "original_name": row["original_name"],
            "created_at": row["created_at"], "url": f"/photos/{row['filename']}"}

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/display")
def display():
    return render_template("display.html")

@app.route("/my-photos")
def my_photos():
    return render_template("my_photos.html")

@app.get("/api/photos")
def all_photos():
    with db() as con:
        rows = con.execute("""SELECT photos.* FROM photos JOIN visitors ON visitors.id=photos.visitor_id
            WHERE photos.consent=1 ORDER BY photos.created_at ASC""").fetchall()
    return jsonify([photo_json(r) for r in rows])

@app.get("/api/my-photos")
def visitor_photos():
    token = request.headers.get("X-Visitor-Token", "")
    visitor = get_visitor(token)
    if not visitor:
        return jsonify({"photos": [], "visitor": None})
    with db() as con:
        rows = con.execute("SELECT * FROM photos WHERE visitor_id=? ORDER BY created_at DESC", (visitor["id"],)).fetchall()
    return jsonify({"photos": [photo_json(r) for r in rows], "visitor": visitor["name"]})

@app.post("/api/upload")
def upload():
    token = request.form.get("visitor_token", "").strip()
    name = request.form.get("name", "").strip()
    consent = request.form.get("consent") == "yes"
    files_in = request.files.getlist("photos")
    if not token or len(token) > 200:
        return jsonify({"error": "Visitor ID is missing. Refresh the page and try again."}), 400
    if not name or len(name) > 80:
        return jsonify({"error": "Please enter a name (up to 80 characters)."}), 400
    if not consent:
        return jsonify({"error": "Please agree to public display before uploading."}), 400
    if not files_in or len(files_in) > MAX_PHOTOS:
        return jsonify({"error": f"Choose between 1 and {MAX_PHOTOS} photos per upload."}), 400

    stored = []
    now = datetime.now(timezone.utc).isoformat()
    # Validate all files before saving any of them.
    validated = []
    for file in files_in:
        if not file or not file.filename:
            return jsonify({"error": "A selected file is empty or missing."}), 400
        ext = Path(file.filename).suffix.lower()
        data = file.read(MAX_PHOTO_BYTES + 1)
        if len(data) > MAX_PHOTO_BYTES:
            return jsonify({"error": f"{file.filename} exceeds the {MAX_PHOTO_BYTES//1024//1024} MB limit."}), 400
        if ext not in ALLOWED_EXTENSIONS:
            return jsonify({"error": "Only JPG, JPEG, PNG and WEBP files are accepted."}), 400
        try:
            img = Image.open(io.BytesIO(data))
            img.verify()
            fmt = img.format
            if fmt not in ALLOWED_FORMATS:
                return jsonify({"error": "The image format is not supported."}), 400
            # Reopen to check dimensions and avoid accepting tiny/invalid images.
            img = Image.open(io.BytesIO(data))
            if img.width < 1 or img.height < 1:
                return jsonify({"error": "Invalid image dimensions."}), 400
        except (UnidentifiedImageError, OSError, ValueError):
            return jsonify({"error": f"{file.filename} is not a valid image."}), 400
        validated.append((file.filename[:255], data, ext))

    saved_paths=[]
    try:
        with db() as con:
            visitor = con.execute("SELECT id FROM visitors WHERE token=?", (token,)).fetchone()
            if visitor:
                con.execute("UPDATE visitors SET name=? WHERE token=?", (name, token))
                visitor_id = visitor["id"]
            else:
                cur = con.execute("INSERT INTO visitors(token,name,created_at) VALUES(?,?,?)", (token,name,now))
                visitor_id = cur.lastrowid
            for original, data, ext in validated:
                filename = uuid.uuid4().hex + ext
                path = UPLOAD_DIR / filename
                path.write_bytes(data)
                saved_paths.append(path)
                con.execute("INSERT INTO photos(visitor_id,filename,original_name,created_at,consent) VALUES(?,?,?,?,1)",
                            (visitor_id,filename,original,now))
                stored.append(filename)
    except Exception:
        for path in saved_paths:
            try: path.unlink()
            except OSError: pass
        return jsonify({"error": "Upload could not be saved. Please try again."}), 500

    socketio.emit("photos_updated", {"photos": stored})
    return jsonify({"message": f"Successfully uploaded {len(stored)} photo(s).", "count": len(stored)})

@app.delete("/api/photos/<int:photo_id>")
def delete_photo(photo_id):
    token = request.headers.get("X-Visitor-Token", "")
    visitor = get_visitor(token)
    if not visitor:
        return jsonify({"error": "Visitor not found."}), 404
    with db() as con:
        row = con.execute("SELECT * FROM photos WHERE id=? AND visitor_id=?", (photo_id, visitor["id"])).fetchone()
        if not row:
            return jsonify({"error": "Photo not found."}), 404
        con.execute("DELETE FROM photos WHERE id=?", (photo_id,))
    try: (UPLOAD_DIR / row["filename"]).unlink()
    except OSError: pass
    socketio.emit("photos_updated", {"deleted": photo_id})
    return jsonify({"message": "Photo removed."})

@app.get("/photos/<filename>")
def photo_file(filename):
    # Only serve filenames stored by this application; filenames are random UUIDs.
    return send_from_directory(UPLOAD_DIR, filename)

@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "Upload is too large. Please reduce the number or size of photos."}), 413

if __name__ == "__main__":
    socketio.run(app, host="127.0.0.1", port=5000, debug=True)
