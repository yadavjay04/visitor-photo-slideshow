# ASSUMPTIONS.md

- Visitors are identified using a random browser token stored in localStorage. This is convenience identification, not authentication; clearing browser data or switching devices loses the link.
- Visitors enter a display name. No email or password is required.
- Visitors must agree to public display before uploading.
- Photos uploaded with consent are displayed in the public slideshow.
- Supported images: JPG/JPEG, PNG and WEBP.
- Per-image limit: 5 MB; maximum 10 files per upload.
- The slideshow advances every 10 seconds.
- The same browser token allows photo management/removal. This is not secure authentication and could be copied; do not deploy for sensitive photo collections as-is.
- Development stores images on the local filesystem and metadata in SQLite.
- Local hosting is intended for a demonstration; production needs persistent storage, HTTPS, abuse protection, moderation, and a more secure visitor identity/removal process.
