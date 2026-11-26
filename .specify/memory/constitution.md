<!--
SYNC IMPACT REPORT (temporary review scratch; remove before committing)
Version change: template scaffold → 1.0.0 (initial ratification)
Modified principles: none (initial version; template placeholders replaced)
Added sections: Core Principles (4 principles), Technology Constraints,
  Development Workflow & Quality Gates, Governance
Removed sections: template example comments; template Principle 5 slot
  (user requested four principles)
Version bump rationale: initial adoption → 1.0.0
Deferred TODOs: none
Hooks: .specify/extensions.yml not present; no hooks checked
-->

# Food Nutrition Tracker Constitution

## Core Principles

### I. Simple, Clean Structure
- Code MUST be readable: small functions with one responsibility, descriptive names,
  type hints on public functions, and PEP 8 formatting.
- Nutrition calculations and other business logic MUST live in plain Python modules,
  separate from web routes and storage, so they can be tested without starting a server.
- Dependencies MUST be minimal. A third-party package MUST be added only when the
  standard library cannot reasonably do the job, and the justification MUST be stated in
  the change description.
- The UI MUST be responsive: layouts MUST work at phone and desktop widths using simple
  CSS (flexible layouts and media queries) and MUST NOT depend on heavy frontend frameworks.
- Rationale: a beginner-friendly codebase is easier to learn, maintain, and debug.

### II. Basic Validation
- All incoming user data (form fields, JSON bodies, query parameters) MUST be validated
  at the request boundary before it reaches business logic.
- Invalid input MUST be rejected with a clear, human-readable message that names the
  field and the rule broken (for example, "calories must be a number between 0 and 10000"),
  using an appropriate HTTP status such as 400 or 422.
- Validation failures MUST NOT surface unhandled exceptions, stack traces, or internal
  details to the user.
- Nutrition values MUST be numeric and non-negative within sensible bounds. Required
  fields MUST be checked for presence and for non-empty content.

### III. Essential Testing
- Core calculations and business logic (for example, calorie and macronutrient totals and
  daily summaries) MUST have pytest unit tests covering typical values, zero, boundary
  values, and invalid input.
- Each main endpoint (create, list, update, delete food entries, and the daily summary)
  MUST have at least one pytest test for a successful request and one for invalid input.
- Tests MUST be simple and readable, and the full suite MUST run with a single `pytest`
  command. Tests SHOULD avoid external services and use temporary test data instead of
  real user data.
- A feature is not complete until its tests pass.
- Rationale: a small, understandable suite still protects core behavior and is
  approachable for beginners.

### IV. Basic Security and Data Isolation
- Every request that reads or changes user data MUST require authentication. Unauthenticated
  requests MUST be rejected.
- Users MUST only access their own data. Every query for food entries, goals, or summaries
  MUST be scoped by the authenticated user's ID. Requests for another user's record MUST
  return 404 Not Found so the record's existence is not revealed.
- Passwords MUST be stored only as salted hashes produced by a well-established function.
  Plaintext passwords MUST NOT be stored, logged, or committed.
- Secrets (such as the application secret key) MUST be read from environment variables and
  MUST NOT be hardcoded or committed.
- Database access MUST use parameterized queries. Template output MUST be auto-escaped to
  prevent cross-site scripting.
- Error responses MUST NOT expose stack traces, SQL, or file paths.

## Technology Constraints

- Language: Python 3.11 or newer.
- Web layer: one lightweight web framework, chosen once and recorded in the project docs.
- Storage: the standard library `sqlite3` module is the default; an ORM MUST NOT be added
  without a documented justification.
- Testing: `pytest` is the only permitted test dependency beyond the chosen framework.
- Local database files, `.env` files, and other secrets MUST be listed in `.gitignore`.

## Development Workflow and Quality Gates

- Every change MUST pass the full `pytest` suite before it is merged.
- Changes that touch validation, authentication, or data access MUST include tests for
  both the accepted and the rejected cases.
- Code review MUST verify compliance with all four Core Principles.
- Each change SHOULD deliver one small, self-contained user-facing behavior to keep reviews
  simple.

## Governance

This constitution supersedes other project practices. Amendments MUST be made by a change
that updates this file, records a Sync Impact Report, and bumps the version as described
below.

- Versioning policy (semantic versioning):
  - MAJOR: removing or redefining a principle in a backward-incompatible way.
  - MINOR: adding a principle or section, or materially expanding guidance.
  - PATCH: clarifications, wording, typo fixes, and non-semantic refinements.
- Compliance review: every pull request and code review MUST verify compliance with this
  constitution. Any added complexity or dependency that goes beyond these principles MUST be
  justified in the change description.

**Version**: 1.0.0 | **Ratified**: 2026-11-26 | **Last Amended**: 2026-11-26
