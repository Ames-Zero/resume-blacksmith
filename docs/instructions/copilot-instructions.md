# Resume Blacksmith — Copilot Instructions

## Project Overview
Resume Blacksmith is a single-user, self-hosted web application for managing a master content library and generating tailored resume PDFs. Users maintain all their resume components (experiences, projects, skills, education) in a central library, then create multiple resume versions by selecting and ordering specific content. Each resume compiles to a professional PDF using LaTeX.

**Deployment Model:** Single-user instances where each person runs their own independent deployment (Frontend on Vercel, Backend on Render, MongoDB Atlas free tier). No shared infrastructure between users.

**Full specification:** Always consult `.github/project-context.md` for complete architecture, workflows, and implementation details.

---

## Tech Stack & Decisions

### Frontend
- **Framework:** React 18 with TypeScript
- **Build Tool:** Vite
- **UI Library:** shadcn/ui components with Tailwind CSS
- **State Management:** Zustand for global state
- **Routing:** React Router v6
- **Drag & Drop:** @dnd-kit for reordering bullets and items
- **HTTP Client:** Axios
- **Package Manager:** pnpm (recommended)

### Backend
- **Framework:** FastAPI (Python 3.11+)
- **Database:** MongoDB with Motor (async driver)
- **Template Engine:** Jinja2 for LaTeX template rendering
- **PDF Generation:** pdflatex (subprocess calls)
- **Parsing:** PyMuPDF and pdfplumber for PDF parsing, python-docx for Word documents
- **Package Manager:** pip with requirements.txt (or poetry for lock file)

### Infrastructure
- **Containerization:** Docker with full LaTeX installation (texlive-latex-base, texlive-latex-extra)
- **Authentication:** Argon2 password verification with signed, expiring bearer tokens
- **Database:** MongoDB Atlas free tier (512MB) or local MongoDB for development
- **Deployment:** Backend on Render (Docker), Frontend on Vercel (static site)

---

## Repository Structure

```
.github/                    # CI/CD workflows, PR templates, copilot instructions
  ├── copilot-instructions.md
  ├── project-context.md    # Complete implementation guide (source of truth)
  └── workflows/            # GitHub Actions for CI/CD

frontend/                   # React TypeScript application
  ├── src/
  │   ├── components/       # React components (kebab-case filenames)
  │   ├── pages/            # Page-level components (Dashboard, Editor, ContentLibrary)
  │   ├── stores/           # Zustand stores
  │   ├── lib/              # Utilities, API client, types
  │   └── App.tsx
  ├── tests/                # Vitest tests mirroring src/
  └── package.json

backend/                    # FastAPI Python application
  ├── app/
  │   ├── main.py           # FastAPI app entry point
  │   ├── routers/          # API route handlers
  │   ├── models/           # Pydantic models for request/response
  │   ├── services/         # Business logic (PDF generation, parsing)
  │   └── db/               # MongoDB connection and operations
  ├── tests/                # Pytest tests
  ├── requirements.txt
  └── Dockerfile

templates/                  # LaTeX templates
  └── resume.tex.j2         # Jinja2 template for resume PDF generation

scripts/                    # Helper scripts
  ├── seed-data.py          # Seed example content library
  └── export-backup.py      # Backup/export utilities

docker/                     # Docker configuration
  ├── Dockerfile.dev        # Development image
  └── docker-compose.dev.yml # Local development setup

docs/                       # Documentation
  ├── deployment.md         # Vercel/Render deployment instructions
  └── api.md                # API documentation

tests/                      # Integration/E2E tests
```

---

## Development Conventions

### Code Style

**General:**
- Prefer small, single-responsibility functions and modules
- Name files and directories in `kebab-case`
- Use descriptive variable names — avoid abbreviations except well-known ones (`id`, `url`, `config`, `ctx`)
- Export one primary thing per module; co-locate helpers in the same file

**TypeScript (Frontend):**
- Use TypeScript strict mode
- Define interfaces for all API responses and component props
- Use PascalCase for component names, camelCase for functions/variables
- Prefer named exports over default exports

**Python (Backend):**
- Follow PEP 8 style guide
- Use type hints for all function signatures
- Use snake_case for functions/variables, PascalCase for classes
- Use pydantic models for all API request/response schemas

### Git & Commits
- Use [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`
- Keep commits atomic — one logical change per commit
- Branch naming: `feat/short-description`, `fix/short-description`
- Write descriptive commit messages explaining *why*, not just *what*

### Testing

**Frontend (Vitest + Testing Library):**
- Place tests in `frontend/tests/` mirroring `frontend/src/` structure
- Name test files with `.test.ts` or `.test.tsx` suffix
- Test user interactions, not implementation details
- Mock API calls using MSW or Axios mocks

**Backend (Pytest):**
- Place tests in `backend/tests/` mirroring `backend/app/` structure
- Name test files with `test_*.py` prefix
- Use FastAPI TestClient for endpoint testing
- Mock external dependencies (pdflatex, MongoDB) where appropriate
- Test edge cases: PDF parsing failures, LaTeX compilation errors, invalid input

**Coverage:**
- Every new feature requires at least one test
- Critical paths (PDF generation, content parsing, resume selection logic) must have comprehensive test coverage

### Error Handling

**Backend:**
- Use FastAPI HTTPException for API errors with appropriate status codes
- Create custom exception classes for domain errors: `ResumeParseError`, `PDFCompilationError`, `ContentNotFoundError`
- Never swallow errors silently — always log and return meaningful messages
- Parse pdflatex error logs and return actionable error messages

**Frontend:**
- Use try/catch for async operations
- Display user-friendly error messages via toast notifications (shadcn/ui Toast)
- Log errors to console for debugging
- Provide fallback UI for error states

---

## Local Development Setup

### Prerequisites
- Node.js 18+ and pnpm
- Python 3.11+
- Docker and Docker Compose
- MongoDB (or use docker-compose to run it)

### Getting Started

1. **Clone and install dependencies:**
   ```bash
   # Frontend
   cd frontend && pnpm install
   
   # Backend
   cd backend && pip install -r requirements.txt
   ```

2. **Environment setup:**
   - Copy `.env.example` to `.env` in both `frontend/` and `backend/`
   - Generate and set `ADMIN_PASSWORD_HASH`, plus a 32+ character `SECRET_KEY`, in backend `.env`
   - Set `MONGODB_URI` (or use docker-compose default)

3. **Run with Docker Compose:**
   ```bash
   docker-compose -f docker/docker-compose.dev.yml up
   ```
   This starts: frontend (Vite dev server), backend (FastAPI with hot reload), MongoDB, and LaTeX-enabled container.

4. **Run tests:**
   ```bash
   # Frontend
   cd frontend && pnpm test
   
   # Backend
   cd backend && pytest
   ```

### Seed Data
Run `python scripts/seed-data.py` to populate MongoDB with example content library and resume configs for testing.

---

## Testing & CI

### Pre-commit Checks
Configure pre-commit hooks (optional but recommended):
- **Python:** black (formatter), isort (import sorting), ruff or flake8 (linting)
- **TypeScript:** prettier (formatter), eslint (linting)

### CI Pipeline (GitHub Actions)
Create `.github/workflows/ci.yml`:
- Run frontend tests (vitest)
- Run backend tests (pytest)
- Run linters (eslint, ruff/flake8)
- Build Docker image and verify it starts
- Run on: pull requests, pushes to `main`

---

## Data Architecture

### MongoDB Collections

**`content_library` (single document per user):**
- `personal_info`: name, email, phone, LinkedIn, website, location
- `education`: array of education entries with IDs
- `experiences`: array of work experiences, each with array of bullets (each bullet has unique ID)
- `projects`: array of projects with bullets
- `skills`: array of categories, each with array of individual skills
- `custom_sections`: array of user-defined sections with bullets

**`resume_configs` (one document per resume version):**
- `name`: resume name (e.g., "ML Engineer Resume")
- `selected_content`: object defining which content IDs are included and their order
- `section_order`: array defining section ordering
- `created_at`, `updated_at`: timestamps

### API Design
- Use RESTful conventions: GET for reads, POST for creates, PUT/PATCH for updates, DELETE for deletes
- All endpoints return JSON
- Use pydantic models for request/response validation
- Document all endpoints with OpenAPI descriptions (FastAPI generates docs automatically)

**Key endpoints:**
- `GET /api/content-library` - fetch entire library
- `PUT /api/content-library` - update library
- `GET /api/resumes` - list all resume configs
- `POST /api/resumes` - create new resume
- `GET /api/resumes/{id}` - fetch specific resume config
- `PUT /api/resumes/{id}` - update resume config
- `POST /api/resumes/{id}/clone` - clone resume
- `POST /api/resumes/{id}/generate-pdf` - compile LaTeX and return PDF
- `POST /api/import/parse` - parse uploaded PDF/LaTeX file

---

## Domain Concepts

**Core Terms:**
- **Content Library:** Master repository of all resume components (single source of truth)
- **Resume Config:** A saved selection and arrangement of content library items
- **Bullet:** Individual achievement/responsibility point within an experience or project
- **Tailoring:** Process of selecting/ordering content to match a specific role
- **LaTeX Template:** Jinja2 template (`resume.tex.j2`) that renders selected content to LaTeX

**Key Workflows:**
- **Import:** Parse existing PDF/LaTeX resume → extract structure → populate content library
- **Selection:** Choose which library items appear in a specific resume config
- **Ordering:** Arrange bullets within experiences and sections within resume
- **Compilation:** Merge config + library → render Jinja2 template → run pdflatex → return PDF
- **Clone:** Duplicate resume config to create variant without affecting original

---

## Security & Operations

### Authentication
- Backend verifies the single-user password against `ADMIN_PASSWORD_HASH`
- Frontend stores only the eight-hour signed token in sessionStorage
- Protected API routers validate the bearer token; there are no database user accounts

### Environment Variables
- Never commit secrets or passwords
- Provide `.env.example` files with placeholder values
- Document all required env vars in README

### Backup & Export
- Users can export content library and resume configs as JSON files
- Import functionality validates JSON structure before replacing database
- Deployment docs should recommend regular backups via export feature

### Deployment
- Document Render/Vercel deployment steps in `docs/deployment.md`
- Include instructions for setting environment variables
- Specify required Docker build settings for LaTeX support

---

## AI Agent Guidelines (Copilot-Specific)

### Before Writing Code
1. **Always read `.github/project-context.md` first** — it contains complete architecture, UI/UX specs, and workflow details
2. Check for existing utilities/helpers before creating new ones
3. Understand the data flow: content library (source) → resume config (selection) → LaTeX template (rendering) → PDF

### When Generating Code
- **Follow the repository structure** — place files in correct directories (`frontend/src/components/`, `backend/app/routers/`, etc.)
- **Use provided types/models** — TypeScript interfaces for frontend, pydantic models for backend
- **Include tests** — every new feature needs at least one test (unit or integration)
- **Handle errors gracefully** — use custom error types, provide actionable error messages
- **Document complex logic** — add comments explaining *why*, especially for LaTeX escaping, PDF parsing heuristics, drag-and-drop state management

### When Adding Dependencies
- **Justify the addition** — add a comment explaining why the library is needed
- **Prefer existing solutions** — use stdlib or already-installed packages when possible
- **Check bundle size** — for frontend deps, verify impact on bundle size
- **Add to both requirements** — update `package.json` or `requirements.txt` AND document in project-context if significant

### When Uncertain
- **Leave TODO comments** — explain the tradeoff and recommended follow-up
  ```typescript
  // TODO: Consider memoizing this computation if resume configs grow large
  // Current approach recalculates on every render but works for MVP
  ```
- **Don't guess** — if design decision unclear, mark it and ask for clarification
- **Test edge cases** — especially for parsing (malformed PDFs, missing sections) and LaTeX compilation (special characters, overfull boxes)

### Code Quality Checklist
- [ ] Follows file naming conventions (kebab-case)
- [ ] TypeScript/Python type annotations present
- [ ] Error handling implemented with custom exceptions
- [ ] At least one test written
- [ ] No hardcoded secrets or passwords
- [ ] LaTeX special characters escaped before rendering
- [ ] API endpoints documented with pydantic models
- [ ] UI components use shadcn/ui and Tailwind CSS
- [ ] Drag-and-drop uses @dnd-kit (not custom implementation)

### Common Pitfalls to Avoid
- Don't create PDF generation logic outside `backend/app/services/pdf.py`
- Don't bypass LaTeX character escaping — always escape user input before rendering
- Don't store passwords or secrets in code or config files
- Don't add dependencies without justification
- Don't skip tests for critical paths (PDF generation, parsing, resume selection)
- Don't mutate content library from resume editor — configs only reference IDs
- Don't use inline styles — use Tailwind utility classes

---

## References & Resources

- **Project Context:** `.github/project-context.md` (complete implementation guide)
- **FastAPI Docs:** https://fastapi.tiangolo.com/
- **shadcn/ui:** https://ui.shadcn.com/
- **@dnd-kit:** https://docs.dndkit.com/
- **Jinja2 Templates:** https://jinja.palletsprojects.com/
- **LaTeX Documentation:** https://www.latex-project.org/help/documentation/

---

**Remember:** This is a greenfield project. Every file, every convention starts here. Follow these guidelines from the first commit to maintain consistency and quality throughout development.
