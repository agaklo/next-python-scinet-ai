# Project rules

Monorepo: `frontend/my-app` (Next.js), `backend/` (FastAPI – not created yet).

## Language

- All code is written in English: identifiers, file and folder names, route
  segments (URLs), object keys, types, comments, commit messages, test names.
- Polish is allowed only in user-facing **values** (string values, not keys)
  and in text content between HTML/JSX tags. Never translate existing Polish
  user-facing text.

## Architecture and design

- MVC:
  - **Model** – data, types and data access (`frontend/my-app/models/`,
    backend: models/repositories).
  - **View** – presentational components and pages (`frontend/my-app/components/`,
    `frontend/my-app/app/**/page.tsx`).
  - **Controller** – logic that connects them (backend: FastAPI routers/services;
    frontend: route handlers, server actions, hooks).
- Design patterns: Singleton is the preferred pattern for objects that must have
  exactly one shared instance (API client, configuration, DB engine/session
  factory). Do not force it where state is per-request or per-component.
- Follow DRY and SOLID. Repeated markup or styles become a shared component;
  repeated data becomes a model.

## Zero tolerance for dead code

Applies to frontend, backend and the database. Remove, do not comment out:

- unused files, components, exports, functions, variables, imports, types,
  props, CSS classes/variables, static assets (`public/`), dependencies;
- unreachable branches, commented-out code, placeholder/template comments;
- database: unused tables, columns, indexes, views, functions, triggers,
  enums and migrations that create objects nobody uses.

After every change, check for dead code introduced or left behind by it.

## Testing (TDD)

- Write the failing test first, then the code, then refactor.
- Required test levels: unit, integration, e2e (Playwright, headed mode),
  mutation tests – no mutant may survive.
- Tooling:
  - Frontend: ESLint, Playwright (e2e), Stryker (mutation).
  - Backend (Python): Black (formatting), PEP 8 via Ruff/Flake8, pytest,
    mutmut (mutation).
