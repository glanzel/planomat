# Renovate setup

## What is configured

`renovate.json` in the repository root configures Renovate for:

- Poetry (`pyproject.toml`, `poetry.lock`)
- npm (`theme/static_src/package.json`, `theme/static_src/package-lock.json`, `e2e/package.json`)
- Dockerfile base image digest pinning (`Dockerfile`)
- monthly lockfile maintenance
- weekly schedule (Monday before 6am Europe/Berlin), at most 3 open PRs
- major updates require approval in the Dependency Dashboard
- `minimumReleaseAge` of 3 days
- lint/test/e2e updates grouped for patch releases

Auto-merge is enabled for low-risk updates with `"automerge": true` and
`"platformAutomerge": true`. This relies on branch protection on `main`
requiring all CI checks; Coolify deploys `main` automatically.

Auto-merged: patch and digest updates, grouped patch dependencies, lockfile
maintenance and GitHub Actions patch/minor updates. Kept manual: major updates
(also require Dependency Dashboard approval), Django minor updates and Docker
base image major/minor updates.

## One-time setup (repo admin, already configured)

1. Renovate GitHub App is installed for `glanzel/planomat`:
   https://github.com/apps/renovate
2. `main` is protected in GitHub with these required status checks:
   - `Django checks, tests and frontend build`
   - `Docker build and smoke test`
   - `Playwright E2E`

## CI checks

`.github/workflows/ci.yml` runs on every pull request and push to `main`:

- `Django checks, tests and frontend build`: `manage.py check`,
  `makemigrations --check --dry-run`, Django tests, Tailwind build,
  `collectstatic`
- `Docker build and smoke test`: builds `Dockerfile`, starts the container and
  checks `/healthz` and the start page
- `Playwright E2E`: migrates a test database, seeds deterministic data, starts
  Django, runs `e2e/tests/poll.spec.js` (complete poll flow, result ordering and
  Tailwind CSS loading)
