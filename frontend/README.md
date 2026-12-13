# Resume Blacksmith Frontend

React 18 + TypeScript + Vite frontend for Resume Blacksmith.

## Setup

```bash
# Install dependencies
pnpm install

# Configure the backend URL
cp .env.example .env

# Development server
pnpm dev

# Build for production
pnpm build

# Run tests
pnpm test
```

## Authentication

The frontend sends the entered password to `POST /api/auth/login`. On success, it stores the returned eight-hour bearer token in `sessionStorage`; it never stores the password. Protected API requests include that token in the `Authorization` header. An expired or invalid session returns `401`, clears the token, and sends the user back to login.

`VITE_API_URL` is the only frontend environment variable required for this flow. Password hashes and signing secrets belong only in the backend environment and must never use the `VITE_` prefix.

## Project Structure

- `src/components/` - Reusable React components (shadcn/ui)
- `src/pages/` - Page-level components
- `src/stores/` - Zustand state management
- `src/lib/` - Utilities, API client, types, constants
- `tests/` - Unit and integration tests

## Adding shadcn/ui Components

```bash
npx shadcn-ui@latest add button
```

See [shadcn/ui docs](https://ui.shadcn.com/) for more.
