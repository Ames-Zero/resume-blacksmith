# Resume Blacksmith Frontend

React 18 + TypeScript + Vite frontend for Resume Blacksmith.

## Setup

```bash
# Install dependencies
pnpm install

# Development server
pnpm dev

# Build for production
pnpm build

# Run tests
pnpm test
```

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
