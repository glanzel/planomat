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

Auto-merge is **disabled by default**. This is intentional: Coolify deploys
`main` automatically, so auto-merge may only be enabled after branch protection
requires the CI checks.

## One-time setup (repo admin)

1. Install the Renovate GitHub App for `glanzel/planomat`:
   https://github.com/apps/renovate
2. In GitHub: Settings -> Branches -> protect `main` and require these status
   checks:
   - `Django checks, tests and frontend build`
   - `Docker build and smoke test`
   - `Playwright E2E`
3. Only after branch protection is active, enable auto-merge for low-risk
   updates in `renovate.json` (replace `"automerge": false` at the top level):

```json
"automerge": true,
"platformAutomerge": true,
```

Keep major updates manual via:

```json
{
  "matchUpdateTypes": ["major"],
  "automerge": false,
  "dependencyDashboardApproval": true
}
```

Recommended auto-merge scope: patch updates, digest updates, grouped patch
dependencies, lockfile maintenance and GitHub Actions patch/minor updates.
Django minor updates, framework majors and base image changes stay manual.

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
