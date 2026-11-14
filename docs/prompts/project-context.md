

# **Resume Blacksmith - Complete Implementation Guide**

## **Project Vision**

Build a web-based resume builder called "Resume Blacksmith" that allows users to manage a master content library of all their resume components (experiences, projects, skills, education) and create multiple tailored resume versions by selecting and ordering specific content. Each resume version compiles to a professional PDF using LaTeX. The application is designed for single-user deployments where each user runs their own independent instance.

***

## **Architecture Overview**

### **Deployment Model**

Single-user instances where each person deploys their own copy:

- Frontend hosted on Vercel (static site, free tier)
- Backend hosted on Render (Docker container, free tier)
- Database on MongoDB Atlas (free tier, 512MB)
- No shared infrastructure between users
- Each deployment is completely independent


### **Technology Stack**

**Frontend:**

- React 18 with TypeScript for type safety
- Vite as build tool for fast development
- shadcn/ui component library with Tailwind CSS for modern UI
- @dnd-kit for drag-and-drop functionality (bullets and items)
- Zustand for global state management
- React Router v6 for navigation
- Axios for HTTP requests

**Backend:**

- FastAPI (Python 3.11) for async API performance
- Motor (async MongoDB driver) for database operations
- Jinja2 for LaTeX template rendering
- PyMuPDF and pdfplumber for parsing uploaded PDFs
- python-docx for parsing Word documents
- Subprocess calls to pdflatex for PDF compilation

**Infrastructure:**

- Docker container with full LaTeX installation (texlive-latex-base, texlive-latex-extra)
- Environment variable-based password protection
- CORS configured for cross-origin requests
- MongoDB collections: content_library (single doc) and resume_configs (multiple docs)

***

## **Data Architecture**

### **Content Library Structure**

A single MongoDB document per user containing ALL their resume content. Think of this as the master database from which all resume versions pull.

**Personal Information Section:**
Name, email, phone, LinkedIn URL, personal website, location. Simple key-value pairs that appear in the resume header.

**Education Section:**
Array of education entries, each with unique ID, institution name, degree title, location, graduation date, and optional coursework description. Each entry is independently selectable per resume.

**Experience Section:**
Array of work experiences, each containing company name, role title, employment type (full-time/part-time/internship), location, date range, and an array of bullet points. Each bullet has its own unique ID, text content, and order number. Bullets are independently selectable and reorderable per resume.

**Projects Section:**
Array of projects, each with unique ID, project name, optional subtitle (awards/description), optional GitHub/demo link, and array of bullet points. Bullets structured same as experience bullets - independently selectable and reorderable.

**Skills Section:**
Organized as categories (Languages, ML Frameworks, Developer Tools, etc.). Each category has a unique ID, category name, and array of individual skills. Each skill has its own ID, name, and order. Skills support two-level selection: select entire category, or expand and select individual skills within category (hybrid approach).

**Custom Sections:**
Array of user-defined sections (Activities, Certifications, Publications, Awards, etc.). Each section has unique ID, user-defined title string, and array of bullet points. Completely freeform - users can create any section title they want. All custom sections use bullet point format only (for MVP simplicity).

### **Resume Configuration Structure**

Multiple MongoDB documents, one per resume version (ML Engineer Resume, Full-Stack Resume, Research Resume, etc.).

**Metadata:**
Resume name, creation timestamp, last updated timestamp, unique ID.

**Selected Content Object:**
This object defines which pieces from the content library are included in this resume:

- Education: Array of education IDs to include
- Experiences: Array of objects, each containing experience ID and array of selected bullet IDs with custom order per bullet
- Projects: Same structure as experiences
- Skills: Object containing array of selected category IDs, and for each category, array of selected skill IDs (supports both full-category and individual-skill selection)
- Custom Sections: Array of objects with section ID and selected bullet IDs

**Section Order Array:**
Defines the order of major sections in final PDF: ["education", "skills", "experiences", "projects", "custom_sections"]. Can be reordered per resume (though fixed order is fine for MVP).

**Template Preferences:**
For future extensibility - font size, margins, template variant. For MVP, all resumes use single fixed template extracted from your current LaTeX resume.

***

## **Core User Workflows**

### **Initial Setup (First Time User)**

User deploys their instance to Vercel and Render, sets ADMIN_PASSWORD environment variable. On first visit, they're prompted for password. After authentication succeeds, password stored in sessionStorage. User sees empty dashboard with "Manage Content Library" and "New Resume" buttons.

User clicks "Manage Content Library" to reach content management page. They can either manually add content (via modal forms) or import existing resume (upload LaTeX or PDF file).

**Manual Entry Path:**
Click "Add Experience" → Modal opens with form fields (company, role, dates, location). Add bullets one at a time (each gets a textarea). Click Save → Experience added to library with unique IDs generated. Repeat for all experiences, projects, education, skills, custom sections.

**Import Path:**
Click "Import Resume" → File upload (accept .tex or .pdf). Backend parses file, extracts structure (sections, bullets, dates). Returns extracted data to frontend. Frontend shows review form with all extracted content in editable fields, warnings highlighted (e.g., "couldn't parse date"). User corrects any issues, clicks "Import to Library" → Content saved to MongoDB content_library collection.

### **Creating First Resume**

From dashboard, click "New Resume" → Modal asks for resume name (e.g., "ML Engineer Resume"). New resume config created in MongoDB with ALL content initially selected (default "master resume" state). User automatically navigated to Resume Editor page.

Editor has three main areas: top toolbar, left panel (content selection), right panel (preview).

**Top Toolbar:**
Resume name dropdown (to switch between resumes), Save button, Download PDF button, Back to Dashboard link.

**Left Panel (Content Editor):**
Collapsible sections for each content type.

Education section shows all education entries with checkboxes - check to include in resume, uncheck to exclude.

Skills section shows all categories. Each category has checkbox (include/exclude). Categories can be expanded to show individual skills with their own checkboxes (hybrid selection).

Experience section shows all jobs. Each job has checkbox to include/exclude entire job. When job is included, expand it to see all its bullets. Each bullet has checkbox AND a grab handle (⋮ icon). User can check/uncheck bullets to include/exclude them. User can drag bullets by handle to reorder them within that job. The job card itself also has a grab handle - can drag entire jobs to reorder them within Experience section.

Projects section works identically to Experience - checkbox per project, expandable to show bullets, drag handles on bullets and projects for reordering.

Custom sections same structure.

**Right Panel (Preview):**
Two modes toggled by dropdown: "HTML Preview" (default) and "PDF Preview".

HTML Preview renders resume content as styled HTML/CSS that approximates LaTeX output. Updates live as user checks/unchecks items or drags to reorder. Fast, instant feedback.

PDF Preview mode shows iframe with actual compiled PDF. Has "Compile PDF" button (compilation takes 1-3 seconds). When clicked, backend receives selected content, merges with content library data, renders LaTeX template, compiles to PDF, returns PDF blob. Frontend displays in iframe. User can download from here.

User makes selections, reorders content, saves config, downloads PDF. Done.

### **Creating Additional Resume Versions**

User on Dashboard clicks existing resume card menu (three dots) → "Clone". Modal asks for new name ("Full-Stack Resume"). Backend duplicates resume config with new ID and name, preserving all selections from original. User can now edit this version independently - different bullet selections, different ordering - without affecting original resume.

### **Managing Content Library**

Separate page accessible from Dashboard "Manage Content Library" button. Shows all content organized by type (Education, Experience, Projects, Skills, Custom Sections).

Each content type has "Add New" button that opens modal form. Each existing item has "Edit" and "Delete" buttons (modals for editing).

**Important principle:** Changes to content library (editing bullet text, adding new experience) automatically reflect in ALL resume configs that reference that content. This is the power of the separation - content is source of truth, configs just point to content.

For example: User edits text of bullet "exp_1_b1" in content library. Both "ML Resume" and "Full-Stack Resume" configs reference this bullet ID. Both resumes now show updated text when rendered - no manual syncing needed.

### **Export and Backup**

Dashboard settings menu has export options:

- Export Content Library → Downloads JSON file with entire content library
- Export All Resumes → Downloads JSON with all resume configs
- Export Complete Backup → Downloads JSON with both library and configs

User can download these files as backup. If they want to migrate to new instance or share structure with friend, they upload JSON via Import feature. Backend validates JSON structure, replaces database content with imported data (with warning shown first).

***

## **Key Features Implementation Details**

### **Authentication System**

Simple password protection via environment variable. Backend has ADMIN_PASSWORD in config loaded from environment. Frontend shows password prompt on load. User enters password, frontend sends to `/api/auth/verify` endpoint. Backend compares against environment variable. If match, returns success. Frontend stores password in sessionStorage and adds it to Authorization header (Bearer token format) on all subsequent API requests. Backend middleware checks this header, validates password, allows/denies request.

No user accounts, no JWT tokens, no database auth storage. Just environment variable comparison. Secure enough for personal deployment. If sessionStorage cleared (browser closed), user re-enters password.

### **Drag and Drop Implementation**

Using @dnd-kit library for accessible, flexible drag-and-drop.

**Two drag contexts:**

**Bullet Reordering (within experience/project):**
Each bullet has grab handle icon (⋮). User clicks and drags handle. Visual feedback shows bullet being dragged and gap where it will drop. On drop, frontend updates bullet order numbers in local state. When user clicks Save, updated order sent to backend, stored in resume config selected_bullets array with new order values.

**Item Reordering (experiences/projects):**
Each experience/project card has grab handle at top. User drags entire card up/down in list. Same visual feedback and state update pattern. Order stored in resume config experiences/projects array order.

DnD library provides: sortable context, sensor detection (mouse/touch/keyboard), collision detection, drag overlays, accessibility attributes. Frontend uses these primitives to build smooth reordering UX.

### **LaTeX PDF Generation**

Backend receives PDF generation request with resume_id. Backend queries MongoDB for:

1. Content library document (all content)
2. Resume config document (selections and order)

Backend merges these - filters content library to only selected items, orders them per config. Creates data object with final content.

Backend loads Jinja2 template (resume.tex.j2) from filesystem. Template is your current LaTeX resume structure converted to Jinja2 template with variables and loops. Example structure:

Header section renders personal_info variables. Education section loops through selected education entries. Skills section loops through selected categories and their selected skills. Experience section loops through selected experiences, for each experience loops through selected bullets in specified order. Similar for projects and custom sections.

Before rendering, backend escapes LaTeX special characters in all text content (\&, %, \$, \#, _, {, }, ~, ^, \) to prevent compilation errors. User writes naturally ("C++ \& Python") and it becomes valid LaTeX ("`C++` \& Python").

Template rendered with data produces complete .tex file as string. Backend writes to temporary file (/tmp/resume.tex). Backend executes subprocess: `pdflatex -output-directory=/tmp /tmp/resume.tex`. This runs pdflatex compiler (installed in Docker image).

If compilation succeeds: Backend reads /tmp/resume.pdf, returns PDF bytes to frontend with Content-Type application/pdf. Frontend creates blob URL, displays in iframe or triggers download.

If compilation fails: Backend parses pdflatex error log, returns error message to frontend: "PDF generation failed. Special characters detected or LaTeX syntax error. Check content." Frontend shows error toast, keeps HTML preview visible.

### **Resume Import/Parsing**

User uploads .tex or .pdf file. Backend receives file, checks extension.

**LaTeX Parsing:**
Straightforward - LaTeX is structured text. Backend uses regex patterns to find sections (\section{Education}, \section{Experience}). Within Experience, finds job headers (bold text + dates + location patterns). Extracts bullet points (\item commands). Parses dates using date patterns (MMM YYYY – MMM YYYY). Extracts skills from comma-separated lists. Returns structured JSON matching content library schema.

**PDF Parsing:**
Harder - PDFs are layout-focused, not semantic. Backend uses PyMuPDF or pdfplumber to extract text with position information. Uses heuristics: bold/larger text = section headers, indented text after dash/bullet = bullet points, text with date patterns = job headers. Not 100% accurate - warns user about uncertain extractions. Returns best-guess structured data.

Frontend receives extracted data, shows review form. All fields editable. User corrects parsing mistakes (fix misparsed dates, merge split bullets, fix section headers). Click "Import" → Frontend sends corrected data to content library update endpoint. Library updated in MongoDB.

### **Skills Section Management**

Skills stored in content library as nested structure: categories array, each category has items array of individual skills.

In Content Library page, skills section shows all categories with "Add Category" and "Add Skill to Category" buttons. Each category expandable to show its skills.

In Resume Editor, skills section shows categories with checkboxes:

- Checkbox at category level: Check to include entire category (all skills), uncheck to exclude
- Arrow to expand category: Shows individual skills with their own checkboxes
- If category checked, all skills auto-checked. User can expand and uncheck specific skills
- If category unchecked, all skills grayed out (can't partially include from excluded category)

This hybrid approach gives flexibility: most users include entire categories ("show all my ML skills"), power users can cherry-pick ("include PyTorch but not TensorFlow").

Resume config stores: selected_categories array with category IDs, and for each category, selected_skills array with skill IDs. LaTeX template renders only selected skills.

### **Custom Sections Flexibility**

Content library has custom_sections array. User clicks "Add Custom Section" in Content Library page. Modal with single input: "Section Title". User types anything ("Certifications", "Publications", "Languages", "Awards"). Section created with that title and empty bullets array.

User adds bullets to custom section same way as Experience bullets - click "Add Bullet", modal with textarea, save.

In Resume Editor, custom sections appear in left panel like other sections. Checkbox to include/exclude entire section. If included, expand to show bullets with checkboxes and drag handles.

LaTeX template has loop for custom sections. Renders section header (user's custom title) followed by bullet points. Simple and flexible.

### **Preview System**

Two preview modes to balance speed and accuracy.

**HTML Preview (default):**
Frontend renders selected content using React components styled with Tailwind to approximate LaTeX output. Uses similar fonts (system fonts that look professional), similar spacing, similar layout. Includes: personal info header, section headings, bullet points, dates, etc. Renders instantly as user makes changes - React re-renders preview panel whenever selection state changes.

Not pixel-perfect match to PDF - fonts slightly different, spacing approximate - but good enough to see content and layout. Primary use: quick iteration ("does this bullet belong here?").

**PDF Preview:**
User clicks "Generate PDF Preview" button. Frontend sends current selections to backend PDF generation endpoint. Backend compiles LaTeX (1-3 seconds). Returns PDF. Frontend shows in iframe. This IS the final output - exactly what download will produce.

Slower, so not default - used when user wants to check exact formatting before downloading final version.

Both modes available via dropdown toggle in preview panel toolbar.

### **Clone Resume Workflow**

User on Dashboard, sees resume cards. Each card has menu icon (⋮ or three dots). Click menu → options include "Edit", "Download", "Clone", "Delete".

Click "Clone" → Modal opens:

- Input field: "New Resume Name" (pre-filled with "Copy of [Original Name]")
- Original resume shown as label: "Cloning from: ML Engineer Resume"
- Cancel and Create Clone buttons

User changes name to "Research Resume", clicks Create Clone. Frontend sends clone request to backend with original_id and new_name. Backend:

1. Fetches original resume config
2. Duplicates entire selected_content object
3. Generates new UUID for new config
4. Sets name to new_name
5. Sets created_at and updated_at to current timestamp
6. Inserts new document into resume_configs collection

Returns success with new ID. Frontend refreshes dashboard, new card appears. User can now edit this resume independently - changing selections/order in one doesn't affect the other.

### **Error Handling Strategy**

Backend uses FastAPI exception handlers. All endpoints wrapped in try/except:

- Database errors (MongoDB connection issues) → 503 Service Unavailable with message
- Validation errors (invalid resume ID, malformed request) → 400 Bad Request with details
- Authentication failures → 401 Unauthorized
- LaTeX compilation errors → 500 with specific error message parsed from pdflatex log

Frontend handles errors with toast notifications (shadcn/ui Toast component):

- Network errors: "Could not connect to server. Check connection."
- Auth errors: "Invalid password" or redirect to login
- Save failures: "Failed to save. Try again."
- PDF generation failures: "PDF compilation failed. [specific error]"

User never sees generic errors - always actionable messages.

***

## **UI/UX Design Specifications**

### **Design System (shadcn/ui + Tailwind)**

Use shadcn/ui components for all interactive elements: buttons, modals (Dialog), form inputs, select dropdowns, checkboxes, toasts, cards. Components pre-styled with Tailwind classes matching professional, minimal aesthetic.

Color scheme: Neutral grays (50-900) for backgrounds and borders, indigo (500-700) for primary actions, red for destructive actions, green for success states. Dark mode optional (nice-to-have, not required).

Typography: System font stack (Inter, SF Pro, Segoe UI fallbacks). Headers bold weight, body regular, monospace for code/technical terms.

Spacing: Consistent Tailwind spacing scale (4px increments). Generous whitespace - not cluttered. Cards have padding, sections have margin-bottom.

### **Dashboard Page Layout**

Top bar: "Resume Blacksmith" logo/title on left, "Manage Content Library" button and "Settings" menu on right.

Main area: Grid of resume cards (3 columns on desktop, 2 on tablet, 1 on mobile). Each card:

- Resume name as heading
- Last updated timestamp
- Menu button (⋮) with dropdown (Edit, Download, Clone, Delete)
- Primary action button: "Edit" (navigates to editor)
- Secondary button: "Download PDF" (direct download without opening editor)

Empty state (no resumes): Large centered message "No resumes yet" with prominent "Create First Resume" button.

### **Content Library Page Layout**

Top bar: Back to Dashboard link, "Content Library" title, "Import Resume" button, "Export" button.

Main area: Vertical stack of sections (Education, Experience, Projects, Skills, Custom Sections). Each section:

- Section header with "Add New [Type]" button on right
- List of existing items as cards
- Each item card shows preview (company/school name, dates, first bullet preview) and Edit/Delete buttons
- Click Edit → Modal with full form for that item type

Skills section special: Shows categories, click category to expand and see/edit individual skills.

### **Resume Editor Layout**

Three-column layout:

- **Left Panel (30% width):** Content selection tree. Scrollable. Sections collapsible (accordion style). Checkboxes and drag handles throughout.
- **Right Panel (70% width):** Preview area with mode toggle dropdown at top. Preview fills panel, scrollable if content exceeds viewport.
- **Top Toolbar (full width):** Resume name dropdown on left (allows switching resumes without going back to dashboard), Save and Download buttons on right, back navigation breadcrumb.

Responsive behavior: On mobile/narrow screens, toggle between left panel (Edit mode) and right panel (Preview mode) - can't show both simultaneously.

### **Modal Design Patterns**

All modals use shadcn/ui Dialog component. Standard structure:

- Modal overlay (dark background, clicks to close)
- Modal card (white, centered, max-width constraint)
- Header with title and X close button
- Body with form fields or content
- Footer with Cancel (secondary) and Save/Confirm (primary) buttons

Form fields: Label above input, consistent spacing, clear placeholder text, validation errors shown below field in red.

Large text inputs (bullet text, descriptions) use textarea with auto-grow or fixed height. Multiple bullets: Each bullet in separate textarea with Remove button (X icon) and "Add Another Bullet" button below.

### **Drag Visual Feedback**

During drag operation:

- Dragged item becomes semi-transparent or lifts with shadow
- Drag handle cursor changes to grabbing hand
- Drop target shows blue highlight or gap indicator
- Other items shift to show space where item will drop
- On drop, smooth animation to final position

@dnd-kit provides these visual states, style them with Tailwind utilities.

### **Empty States**

Throughout app, when lists are empty, show helpful messages:

- No experiences yet: "Add your first work experience to build your resume"
- No bullets in experience: "Click 'Add Bullet' to describe your responsibilities"
- No resumes: "Create your first resume to get started"

Never show completely empty UI - always guide user to next action.

***

## **Backend API Specification**

### **Authentication Endpoints**

POST /api/auth/verify - Body: {password: string}. Returns: {valid: boolean, message: string}. Validates password against environment variable.

### **Content Library Endpoints**

GET /api/content/library - Returns entire content library document. Creates empty one if doesn't exist.

PUT /api/content/library - Body: complete ContentLibrary object. Replaces entire library. Use for bulk updates.

POST /api/content/experience - Body: new Experience object. Adds to experiences array, generates ID.

PUT /api/content/experience/{id} - Body: updated Experience object. Updates specific experience.

DELETE /api/content/experience/{id} - Removes experience from library. Also removes references from all resume configs.

Similar endpoints for: /api/content/project, /api/content/education, /api/content/skill, /api/content/custom-section.

### **Resume Config Endpoints**

GET /api/resume/configs - Returns array of all resume configs (name, id, timestamps only - not full content).

GET /api/resume/configs/{id} - Returns full config for specific resume.

POST /api/resume/configs - Body: {name: string}. Creates new resume with all content selected by default.

PUT /api/resume/configs/{id} - Body: complete ResumeConfig object. Updates config.

DELETE /api/resume/configs/{id} - Deletes resume config.

POST /api/resume/configs/{id}/clone - Query param: new_name. Clones config with new name.

### **PDF Generation Endpoints**

POST /api/pdf/generate - Body: {resume_id: string}. Fetches config + library, merges, compiles LaTeX, returns PDF bytes.

GET /api/pdf/download/{resume_id} - Same as generate but sets Content-Disposition header to force download.

### **Import Endpoints**

POST /api/import/parse - Multipart file upload (accept .tex, .pdf). Parses file, returns extracted JSON structure for review.

POST /api/import/confirm - Body: reviewed/corrected JSON structure. Merges into content library (creates new items, doesn't overwrite existing).

### **Export Endpoints**

GET /api/export/library - Returns content library as JSON download.

GET /api/export/configs - Returns all resume configs as JSON download.

GET /api/export/full - Returns both library and configs as single JSON download.

POST /api/import/restore - Body: JSON backup file. Replaces database content with imported data (warns user first via frontend).

***

## **Frontend State Management**

### **Zustand Stores**

Create separate stores for different concerns:

**authStore:**

- isAuthenticated boolean
- password string
- setAuthenticated(password) - stores in sessionStorage
- logout() - clears sessionStorage, redirects to login

**contentStore:**

- contentLibrary object (full content library from API)
- loadLibrary() - fetches from API
- updateLibrary(data) - sends PUT request
- addExperience(exp), updateExperience(id, exp), deleteExperience(id) - granular mutations
- Similar methods for projects, education, skills, custom sections

**resumeStore:**

- resumes array (list of resume configs)
- currentResume object (currently editing resume)
- loadResumes() - fetches list
- loadResume(id) - fetches specific config
- createResume(name), updateResume(id, data), deleteResume(id)
- cloneResume(id, newName)
- setCurrentResume(id) - sets active resume for editor

**editorStore:**

- selectedContent object (local copy of resume config selections - mutations happen here before save)
- toggleEducation(id), toggleExperience(id), toggleBullet(expId, bulletId)
- reorderBullets(expId, bulletIds), reorderExperiences(expIds)
- toggleSkillCategory(catId), toggleSkill(catId, skillId)
- isDirty boolean (has unsaved changes)
- save() - sends current state to API

Stores talk to API via service layer (api.ts). Components consume stores via hooks. When data changes, relevant components re-render.

### **React Router Structure**

Root route / - Dashboard component.
Route /content - ContentLibrary component.
Route /editor/:resumeId - ResumeEditor component (loads resume by ID from URL param).

Protected routes: All routes check authStore.isAuthenticated. If false, redirect to login (which just shows password prompt).

***

## **Deployment Configuration**

### **MongoDB Atlas Setup**

User creates free MongoDB Atlas account. Creates M0 free cluster (512MB, sufficient for personal use). Creates database user with read/write permissions. Whitelists IP addresses (0.0.0.0/0 for simplicity or specific IPs for security). Copies connection string in format: mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true\&w=majority.

### **Render Backend Deployment**

User pushes backend code to GitHub repository. Creates new Web Service on Render. Connects to GitHub repo. Selects Docker environment (Render detects Dockerfile). Sets environment variables in Render dashboard:

- MONGODB_URI: connection string from Atlas
- ADMIN_PASSWORD: user's chosen password
- CORS_ORIGINS: * (or specific Vercel URL for security)

Render builds Docker image (takes 5-10 min first time due to LaTeX installation), deploys container, provides public URL (e.g., https://resume-blacksmith.onrender.com).

### **Vercel Frontend Deployment**

User pushes frontend code to GitHub repository (can be same repo, separate directory, or different repo). Creates new project on Vercel. Connects to GitHub repo. Selects Vite framework preset. Sets environment variable: VITE_API_URL to Render backend URL. Vercel builds static site, deploys to CDN, provides URL (e.g., https://resume-blacksmith.vercel.app).

### **First-Time User Setup**

After deployment, user visits Vercel URL. Prompted for password. User enters ADMIN_PASSWORD they set on Render. Authenticated, sees empty dashboard. Clicks "Manage Content Library", begins adding content or importing existing resume.

### **Sharing with Friends**

User gives friends access to GitHub repository. Friends fork repo (or clone and push to their own repo). Friends follow same deployment steps (Render + Vercel + MongoDB Atlas), setting their own ADMIN_PASSWORD. Each friend has completely independent instance with their own data.

Alternatively, user could provide Docker Compose or local development instructions for friends who want to run entirely on localhost without cloud deployment.

***

## **LaTeX Template Design**

### **Template Structure**

Extract structure from your existing LaTeX resume. Convert to Jinja2 template with dynamic sections.

Document class: article, 11pt or 12pt, letter paper. Packages: geometry (margins), hyperref (links), enumitem (bullet customization), any fonts you use.

**Template sections in order:**

**Header:**
Center-aligned name (large, bold). Below: contact info (email, phone, LinkedIn, website, location) in smaller font, separator characters between items. Use Jinja2 variables: {{ personal_info.name }}, {{ personal_info.email }}, etc.

**Education Section:**
Bold section header "Education". For each education entry (Jinja2 loop: {% for edu in education %}): Institution and location on one line (institution left-aligned, location right-aligned), degree on next line with date, coursework on third line if present. Small vertical space between entries.

**Skills Section:**
Bold section header "Technical Skills". For each skill category ({% for cat in skills.categories %}): Category name in bold followed by colon, then comma-separated list of skills ({% for skill in cat.items %}{{ skill.name }}{% if not loop.last %}, {% endif %}{% endfor %}). Each category on new line.

**Experience Section:**
Bold section header "Professional Experience" or just "Experience". For each job ({% for exp in experiences %}): Company and location on one line (company left, location right), role and dates on next line (role left, dates right), bullet points below using itemize environment ({% for bullet in exp.bullets %}\item {{ bullet.text }}{% endfor %}). Space between jobs.

**Projects Section:**
Similar to experience. Section header "Projects". Project name, subtitle/award, and link on header line. Bullet points below. Loop structure same.

**Custom Sections:**
For each custom section ({% for section in custom_sections %}): User's custom title as section header, bullet points below. Fully dynamic - renders whatever title user provided.

**LaTeX Special Character Escaping:**
Before passing text to template, backend function escapes all special chars. Function replaces \& with \&, % with \%, \$ with \$, \# with \#, _ with \_, { with \{, } with \}, ~ with ̃{}, ^ with ˆ{}, \ with \{}.

This preprocessing ensures user content never breaks LaTeX compilation. User can write "Use C++ \& Python (50% of time)" and it renders correctly.

***

## **Testing Strategy**

### **Backend Testing**

After implementing endpoints, test each manually using tool like Postman or curl:

- Auth endpoint: Send valid and invalid passwords, verify responses
- Content library: Create library, fetch it, update fields, verify persistence
- Resume configs: Create, read, update, delete, clone - verify all operations
- PDF generation: Send resume with various content, verify PDF downloads
- Import: Upload sample LaTeX and PDF files, verify parsing accuracy

Use MongoDB Compass to inspect database directly - verify documents structure matches schema.

### **Frontend Testing**

After implementing UI:

- Test authentication flow: wrong password rejected, correct password grants access
- Test dashboard: create resume, view cards, click edit/download/delete
- Test content library: add experiences with multiple bullets, edit them, verify saves
- Test editor: toggle checkboxes, verify preview updates, drag bullets, verify order saves
- Test PDF download: generate PDF, verify content matches selections

Test responsive behavior: resize browser, verify layout adapts, mobile view works.

### **Integration Testing**

Full user workflows end-to-end:

- Start with empty instance, add content manually, create resume, customize selections, download PDF
- Import existing resume, create two configs from library (different selections), download both PDFs, verify differences
- Edit content in library (change bullet text), verify both resumes reflect change on next download
- Clone resume, modify selections in clone, verify original unchanged


### **Edge Cases**

- Empty sections: resume with no experience selected, verify PDF generates cleanly
- Special characters: content with lots of \&, %, \$, verify PDF compiles without errors
- Long content: resume with 20 bullets per job, verify PDF pagination works
- Large library: 50 experiences, verify performance stays acceptable
- Concurrent edits: rapidly toggle selections, verify state consistency

***

## **Development Workflow**

### **Initial Setup**

Developer clones repo. Sets up backend: creates virtual environment, installs requirements.txt, creates .env file with local MongoDB URI (or uses MongoDB Atlas), sets ADMIN_PASSWORD. Runs uvicorn app.main:app --reload. Backend runs on localhost:8000.

Sets up frontend: npm install, creates .env with VITE_API_URL=http://localhost:8000. Runs npm run dev. Frontend runs on localhost:5173. Opens browser to localhost:5173, enters password, starts developing.

### **Development Order**

Recommended sequence:

**Step 1:** Backend foundation - FastAPI app, database connection, auth middleware, health endpoint. Test: hit endpoints, verify auth works.

**Step 2:** Content library backend - models, CRUD endpoints for all content types. Test: Postman requests create/read/update/delete content.

**Step 3:** Resume config backend - models, CRUD endpoints. Test: create configs, verify selections stored correctly.

**Step 4:** Frontend foundation - React app, routing, auth store, password prompt. Test: login flow works.

**Step 5:** Dashboard UI - fetch and display resume cards, create/delete functions. Test: can create and see resumes.

**Step 6:** Content library UI - forms for adding content, modal components. Test: can build library through UI.

**Step 7:** Resume editor UI - selection tree with checkboxes, preview panel (HTML only). Test: selections update preview.

**Step 8:** Drag-and-drop - integrate @dnd-kit, implement bullet and item reordering. Test: drag works, order persists.

**Step 9:** LaTeX template - create Jinja2 template based on your resume. Test: hardcode data, verify template renders.

**Step 10:** PDF generation - backend endpoint, LaTeX compilation, error handling. Test: generate PDFs, verify output.

**Step 11:** Import/export - parsing logic, file upload, JSON export. Test: import your actual resume, verify parsing.

**Step 12:** Polish - error handling, loading states, empty states, responsive design. Test: full workflows, edge cases.

### **Incremental Deployment**

Deploy early and often. After step 5 (basic dashboard), deploy to Render and Vercel to verify deployment works. Continue developing, redeploy after major features. By time you reach step 12, deployment should be routine.

***

## **Future Enhancements (Phase 2)**

After MVP is solid, consider adding:

**ML Features:**

- Job description analyzer: paste job posting, backend extracts keywords using spaCy NLP, scores resume bullets by relevance, suggests which bullets to include
- ATS optimizer: checks resume for common ATS keywords, suggests additions
- Bullet point generator: LLM integration (OpenAI/Gemini) to rewrite bullets or generate new ones based on role description

**Template System:**

- Multiple LaTeX templates (modern, academic, minimal styles)
- Template selector in resume config
- Community template marketplace

**Collaboration Features:**

- Export resume as shareable link (read-only view)
- PDF with URL embedded for online version
- Version history (track changes over time)

**Advanced Editing:**

- Rich text editor for bullets (bold, italic, metrics highlighting)
- Drag-drop between sections (move bullet from one job to another)
- Bulk operations (select multiple bullets, move all at once)

**Analytics:**

- Track which resume versions you download most
- A/B testing suggestions (try two bullet orders, see which feels better)
- Resume strength score based on content analysis

***

## **Success Criteria**

The MVP is complete when:

✅ User can deploy their own instance to Vercel + Render + MongoDB Atlas
✅ Password authentication protects access
✅ User can manually add experiences, projects, education, skills, custom sections via UI
✅ User can import existing resume from LaTeX or PDF file
✅ User can create multiple resume configs from content library
✅ User can select/deselect bullets and items via checkboxes
✅ User can reorder bullets and items via drag-and-drop
✅ HTML preview updates live as selections change
✅ PDF generation compiles LaTeX and produces downloadable PDF
✅ Skills support hybrid selection (category and individual level)
✅ User can clone resume configs to create variations
✅ User can export/import data as JSON for backup
✅ LaTeX special characters are auto-escaped and don't break compilation
✅ Error handling provides clear messages when things fail
✅ UI is responsive and works on desktop and mobile
✅ Friends can deploy their own instances following same process

***

## **Final Implementation Notes**

**Code Organization:**
Keep backend and frontend in separate directories (backend/, frontend/) or separate repositories. Use clear, consistent naming. Comment complex logic. Follow Python PEP 8 and TypeScript conventions.

**Git Workflow:**
Commit frequently with descriptive messages. Branch for major features. Tag releases (v1.0.0 for MVP completion).

**Documentation:**
Create README.md with:

- Project description and features
- Setup instructions (local development)
- Deployment guide (Render + Vercel + MongoDB)
- Environment variables reference
- Troubleshooting common issues

**Environment Variables Summary:**

Backend (.env):

- MONGODB_URI=mongodb+srv://...
- DATABASE_NAME=resume_blacksmith
- ADMIN_PASSWORD=your_password
- CORS_ORIGINS=*

Frontend (.env):

- VITE_API_URL=http://localhost:8000 (dev) or https://your-backend.onrender.com (prod)

**Dependencies Management:**
Pin versions in requirements.txt and package.json to ensure reproducibility. Document any system dependencies (LaTeX installation in Docker, Node version requirements).

**Security Considerations:**
Environment password is adequate for personal use but not production multi-user system. For personal deployment, this is acceptable trade-off for simplicity. If sharing with non-technical friends, provide clear instructions on setting strong passwords.

MongoDB connection strings contain credentials - never commit to Git. Use .env.example files with placeholder values.

CORS set to * for simplicity - can restrict to specific Vercel URL for tighter security.

**Performance Considerations:**
MongoDB free tier (512MB) sufficient for personal resume data (even with 100 experiences, unlikely to hit limit). Render free tier may have cold starts (first request slow), acceptable for personal tool. Vercel free tier very fast for static frontend. LaTeX compilation in Docker is 1-3 seconds, acceptable for on-demand generation.

**Browser Compatibility:**
Target modern browsers (Chrome, Firefox, Safari, Edge - last 2 versions). Use standard web APIs, avoid experimental features. Drag-and-drop works on touch devices via @dnd-kit touch sensors.

***

## **Project Completion Checklist**

Before calling the project done:

- [ ] All backend endpoints implemented and tested
- [ ] All frontend pages and components implemented
- [ ] Authentication flow works correctly
- [ ] Content library CRUD operations work
- [ ] Resume config CRUD operations work
- [ ] Drag-and-drop reordering works for bullets and items
- [ ] Skills hybrid selection works
- [ ] HTML preview renders correctly and updates live
- [ ] PDF generation compiles LaTeX successfully
- [ ] LaTeX special characters escaped correctly
- [ ] Import from LaTeX/PDF works and shows review UI
- [ ] Export/import JSON backup works
- [ ] Clone resume function works
- [ ] Error handling covers all failure cases
- [ ] Loading states shown during async operations
- [ ] Empty states guide users when no content exists
- [ ] Responsive design works on mobile and desktop
- [ ] Deployed to Render (backend) successfully
- [ ] Deployed to Vercel (frontend) successfully
- [ ] MongoDB Atlas connected and working
- [ ] README.md with full setup instructions written
- [ ] Environment variable examples provided
- [ ] Friends can successfully deploy their own instances

***


