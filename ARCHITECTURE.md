# ARCHITECTURE.md

## Stack
- Flask: routes and backend
- Flask-SocketIO: live update notification (the display currently also polls for changes)
- SQLite: visitor/photo metadata
- Pillow: actual image validation
- HTML/CSS/JavaScript: pages and slideshow

## Data model
**Visitor:** id, token, name, created_at  
**Photo:** id, visitor_id, filename, original_name, created_at, consent

One visitor has many photos. Photo records reference visitors with a foreign key.

## Flow
1. Upload form obtains browser visitor token.
2. Flask checks consent, count, size, extension and image format.
3. Files are saved with random UUID names; database records are created.
4. Display fetches photo list and rotates photos.
5. Photo management fetches the visitor's records and permits removal.

## Diagram
```mermaid
flowchart TD
 Visitor --> UploadForm
 UploadForm --> Flask
 Flask --> Validate
 Validate --> Files[Photo files]
 Validate --> DB[(SQLite)]
 Flask --> Display
 Display --> Slides[Slideshow]
 Visitor --> Manage[My Photos]
 Manage --> Flask
```

## Limitations / production improvements
The visitor token is not authentication. Add a secure login or email-based ownership recovery, HTTPS, rate limiting, CSRF protections for state-changing requests, moderation, persistent object storage, and careful deletion/backup policies before public production deployment.
