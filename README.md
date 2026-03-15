# Resume Blacksmith

A self-hosted, single-user resume builder that separates resume content from tailoring. Maintain a master library of all your experiences, education, projects, and skills, then create multiple resume versions by selecting and ordering specific content. Each resume compiles to a professional PDF using LaTeX.

![Status](https://img.shields.io/badge/status-active-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)
![Version](https://img.shields.io/badge/version-1.0.0-blue)

## Key Features

- **Content Library:** Single source of truth for all resume components (experiences, education, projects, skills)
- **Multiple Resume Versions:** Create unlimited tailored resumes from the same content library
- **PDF Generation:** Server-side LaTeX compilation for professional, publication-ready PDFs
- **Resume Import:** Parse existing PDFs, LaTeX files, or Word documents to populate your library
- **Drag & Drop Reordering:** Easily arrange bullets and sections within resumes
- **Self-Hosted:** Deploy to your own infrastructure (Vercel + Render + MongoDB Atlas)
- **Single User:** Password-protected, designed for personal use (not a SaaS platform)

## Tech Stack

### Frontend
- **React 18** + TypeScript
- **Vite** for fast dev server and optimized builds
- **Tailwind CSS** + **shadcn/ui** components
- **Zustand** for state management
- **@dnd-kit** for drag-and-drop
- **Axios** for API communication

### Backend
- **FastAPI** (Python 3.11+)
- **MongoDB** with Motor (async driver)
- **Jinja2** for LaTeX templating
- **pdflatex** for PDF compilation
- PyMuPDF + pdfplumber for PDF parsing

### Deployment
- **Frontend:** Vercel (free tier)
- **Backend:** Render (free tier)
- **Database:** MongoDB Atlas (free tier)

## Quick Start

### Local Development

```bash
# Prerequisites: Node.js 18+, Python 3.11+, Docker, pnpm

# Clone repository
git clone https://github.com/yourusername/resume-blacksmith.git
cd resume-blacksmith

# Start all services with Docker Compose
docker-compose -f docker/docker-compose.dev.yml up

# Services:
# Frontend:  http://localhost:5173
# Backend:   http://localhost:8000
# MongoDB:   localhost:27017
# Swagger:   http://localhost:8000/docs
```

### Production Deployment

See [docs/deployment.md](docs/deployment.md) for complete Vercel/Render/MongoDB Atlas setup guide.

```bash
# Quick summary:
# 1. MongoDB Atlas: Create free cluster + user + connection string
# 2. Render: Deploy backend (Dockerfile), set environment variables
# 3. Vercel: Deploy frontend, set VITE_API_URL environment variable
# 4. Done! Your personal resume builder is live
```

## Project Structure

```
resume-blacksmith/
├── frontend/                 # React TypeScript application
│   ├── src/
│   │   ├── components/      # shadcn/ui components
│   │   ├── pages/           # Login, Dashboard, Editor, ContentLibrary
│   │   ├── stores/          # Zustand state management
│   │   ├── lib/             # Utils, API client, types
│   │   └── App.tsx
│   └── package.json
│
├── backend/                  # FastAPI Python application
│   ├── app/
│   │   ├── main.py          # FastAPI app entry point
│   │   ├── config.py        # Settings management
│   │   ├── models/          # Pydantic validation models
│   │   ├── routers/         # Auth, content, resumes, import endpoints
│   │   ├── services/        # PDF generation, parsing, database ops
│   │   └── db/              # MongoDB connection
│   ├── tests/               # Pytest test suite
│   ├── requirements.txt
│   └── Dockerfile
│
├── templates/
│   └── resume.tex.j2        # Jinja2 LaTeX template for PDF rendering
│
├── docker/
│   ├── Dockerfile
│   └── docker-compose.dev.yml
│
├── docs/
│   ├── deployment.md        # Full deployment guide
│   └── api.md               # API documentation
│
└── .github/
    ├── copilot-instructions.md  # AI agent guidelines
    └── workflows/           # GitHub Actions CI/CD
```

## Usage

### 1. Login
Enter your password (set via `ADMIN_PASSWORD` environment variable).

### 2. Add Content
Go to **Content Library** to add:
- Professional experiences with bullet points
- Education entries
- Projects and portfolio items
- Skills organized by category
- Custom sections (certifications, publications, etc.)

Or import from existing resume:
- Upload PDF, LaTeX, or Word document
- System parses and extracts content

### 3. Create Resume
Click **New Resume**, then:
- Select which content items to include
- Reorder bullets within each experience
- Arrange sections on the page

### 4. Download PDF
Click **Download PDF** to compile LaTeX and get professional PDF file.

### 5. Clone & Customize
Duplicate a resume config to create variations:
- Same base content, different selections
- Tailor for specific job descriptions
- Keep versions for different industries

## API Endpoints

### Authentication
- `POST /api/auth/verify` - Verify password, get session token

### Content Library
- `GET /api/content-library` - Fetch all saved content
- `PUT /api/content-library` - Update entire library

### Resumes
- `GET /api/resumes` - List all resume configs
- `POST /api/resumes` - Create new resume
- `GET /api/resumes/{id}` - Fetch specific resume config
- `PUT /api/resumes/{id}` - Update resume config
- `POST /api/resumes/{id}/clone` - Clone with new name
- `DELETE /api/resumes/{id}` - Delete resume
- `GET /api/resumes/{id}/generate-pdf` - Generate and download PDF

### Import
- `POST /api/import/parse` - Upload and parse resume file (PDF/LaTeX/DOCX)

[Full API Docs](http://localhost:8000/docs) available via Swagger UI when backend is running.

## Development Commands

### Frontend
```bash
cd frontend

# Development
pnpm dev              # Start Vite dev server on :5173
pnpm build            # Build for production
pnpm preview          # Preview production build
pnpm test             # Run Vitest
pnpm lint             # Run ESLint
pnpm format           # Format with Prettier
```

### Backend
```bash
cd backend

# Development
uvicorn app.main:app --reload    # Auto-reload server on :8000
pytest                            # Run tests
pytest --cov=app                 # Run with coverage
black .                          # Format code
ruff check .                     # Lint code
ruff check --fix .              # Auto-fix lint issues
```

## Testing

### Frontend (Vitest)
```bash
cd frontend
pnpm test
pnpm test:watch
pnpm test:coverage
```

### Backend (Pytest)
```bash
cd backend
pytest                      # Run all tests
pytest -v                   # Verbose output
pytest -k test_auth         # Run specific test
pytest --cov=app           # With coverage report
```

## Configuration

### Environment Variables

**Frontend (.env)**
```bash
VITE_API_URL=http://localhost:8000
```

**Backend (.env)**
```bash
# Authentication
ADMIN_PASSWORD=your-secure-password

# Database
MONGODB_URI=mongodb://localhost:27017/resume-blacksmith

# Security
SECRET_KEY=your-super-secret-key-change-this

# CORS
CORS_ORIGINS=http://localhost:5173,https://your-domain.com

# File Upload
MAX_UPLOAD_SIZE=5242880

# LaTeX
PDFLATEX_TIMEOUT=30
```

## Customization

### LaTeX Template
Edit [templates/resume.tex.j2](templates/resume.tex.j2) to:
- Change fonts, colors, spacing
- Add/remove sections
- Customize date formats
- Add logos or branding

### Theme Colors
Edit [frontend/tailwind.config.js](frontend/tailwind.config.js) to customize UI colors.

### Validation Rules
Modify Pydantic models in [backend/app/models](backend/app/models) to change validation rules.

## Performance

- **Frontend:** Vite dev server (~200ms first load), hot module replacement
- **Backend:** FastAPI async operations, MongoDB indexes on frequently-searched fields
- **PDF Generation:** LaTeX compilation takes ~5-10 seconds per resume
- **Free Tier Latency:** Render free tier may sleep after 15 minutes (first request ~30s)

## Limitations (Free Tier)

- **MongoDB Atlas:** 512MB storage (enough for ~500 bullet points)
- **Render:** Auto-sleeps after 15 minutes of inactivity
- **Vercel:** Function execution limits (sufficient for static site)
- **All:** No shared infrastructure — each user needs their own deployment

## Known Issues

- PDF parsing may fail on scanned PDFs (no OCR support)
- LaTeX special characters must be escaped by system (already handled)
- Maximum resume PDF size ~10MB (limited by pdflatex)

## Contributing

This is a personal project. Ideas and feedback welcome via issues, but development is not open to external contributors at this time.

## License

MIT License - see [LICENSE](LICENSE) file

## Support

- Check [docs/deployment.md](docs/deployment.md) for deployment issues
- See [backend/README.md](backend/README.md) and [frontend/README.md](frontend/README.md) for component-specific docs
- Review [.github/project-context.md](.github/project-context.md) for architecture details
- API docs available at `/docs` endpoint when backend is running

## Roadmap

- [ ] Support multiple resumes in parallel (non-blocking preview)
- [ ] Custom LaTeX templates per resume
- [ ] Skill endorsements/proficiency levels
- [ ] LinkedIn profile import
- [ ] Dark mode UI theme
- [ ] Mobile-optimized editor
- [ ] Collaborative sharing (read-only preview links)
- [ ] Resume analytics (downloads, views)

## Acknowledgments

- [shadcn/ui](https://ui.shadcn.com/) for component library
- [FastAPI](https://fastapi.tiangolo.com/) for web framework
- [Vercel](https://vercel.com/) and [Render](https://render.com/) for hosting
- LaTeX community for PDF generation engine

---

**Made with ❤️ for job seekers who want full control over their resume.**
