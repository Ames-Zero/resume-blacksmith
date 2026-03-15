# Resume Blacksmith Backend

FastAPI backend for Resume Blacksmith resume builder.

## Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env with your values
ADMIN_PASSWORD=your_secure_password
MONGODB_URI=mongodb://localhost:27017/resume-blacksmith
```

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

- `POST /api/auth/verify` - Authenticate with password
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

The backend uses a simple password-based authentication model suitable for single-user deployments:

1. User enters password in frontend login
2. Frontend sends to `/api/auth/verify`
3. Backend compares against `ADMIN_PASSWORD` env variable
4. Returns token stored in sessionStorage
5. Frontend sends token in Authorization header on all requests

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
ADMIN_PASSWORD          # Password for authentication (required)
MONGODB_URI            # MongoDB connection string
SECRET_KEY             # Secret key for signing
CORS_ORIGINS           # Comma-separated list of allowed CORS origins
MAX_UPLOAD_SIZE        # Maximum file upload size in bytes
PDFLATEX_TIMEOUT       # Timeout for PDF generation in seconds
```
