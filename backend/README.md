# Resume Blacksmith Backend

FastAPI backend for Resume Blacksmith resume builder.

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Generate an Argon2 password hash, then put the output in .env
python scripts/hash_password.py
ADMIN_PASSWORD_HASH=<generated-hash>
SECRET_KEY=<at-least-32-random-characters>
# Generate an Argon2 hash for the password you will enter in the frontend
python -c "from getpass import getpass; from argon2 import PasswordHasher; print(PasswordHasher().hash(getpass('Admin password: ')))"

# Generate a secret used to sign login tokens
python -c "import secrets; print(secrets.token_urlsafe(48))"

# Edit .env with the generated values
ADMIN_PASSWORD_HASH='$argon2id$...'
SECRET_KEY=your_generated_secret_of_at_least_32_characters
MONGODB_URI=mongodb://localhost:27017/resume-blacksmith
```

Keep the Argon2 hash quoted when assigning it in a shell because it contains `$` characters. In an `.env` file, paste the generated hash exactly as printed.

## Development

```bash
# Start MongoDB (using Docker)
docker run -d -p 27017:27017 mongo:7.0

# Run development server
uvicorn app.main:app --reload

# Run tests
pytest
```

## API Documentation

Once running, visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

### Key Endpoints

- `POST /api/auth/login` - Authenticate with password
- `GET /api/auth/session` - Validate the current bearer token
- `GET /api/content-library` - Fetch content library
- `PUT /api/content-library` - Update content library
- `GET /api/resumes` - List all resumes
- `POST /api/resumes` - Create new resume
- `GET /api/resumes/{id}/generate-pdf` - Generate PDF

## Project Structure

- `app/main.py` - FastAPI application entry point
- `app/config.py` - Configuration management
- `app/models/` - Pydantic request/response models
- `app/routers/` - API route handlers
- `app/services/` - Business logic (PDF, parsing, etc.)
- `app/db/` - MongoDB connection and operations
- `tests/` - Test suite
- `templates/` - Jinja2 LaTeX template

## Authentication

The backend uses password authentication with an Argon2 password hash and an expiring JWT, suitable for single-user deployments:

1. User enters password in frontend login
2. Frontend sends the password to `POST /api/auth/login`
3. Backend verifies it against `ADMIN_PASSWORD_HASH`; the plaintext password is never stored in configuration
4. Backend returns an HS256 JWT that expires after eight hours
5. Frontend stores the token in `sessionStorage` and sends it as a bearer token on protected requests
6. Closing the session or receiving a `401` clears the stored token and requires another login

## LaTeX PDF Generation

The PDF generation pipeline:

1. Merge content library with resume selections
2. Escape LaTeX special characters in all text
3. Render Jinja2 template with merged content
4. Execute pdflatex to compile to PDF
5. Return PDF bytes to frontend

**Note:** Requires LaTeX installation (included in Docker image)

## Environment Variables

```bash
ADMIN_PASSWORD_HASH    # Argon2 hash of the admin password (required)
SECRET_KEY             # Random JWT signing secret, at least 32 characters (required)
MONGODB_URI            # MongoDB connection string
MONGODB_DATABASE       # MongoDB database name (default: resume-blacksmith)
CORS_ORIGINS           # Comma-separated list of allowed CORS origins
MAX_UPLOAD_SIZE        # Maximum file upload size in bytes
PDFLATEX_TIMEOUT       # Timeout for PDF generation in seconds
```
