# 9Router Upgrade Verification Reference

## Verified upgrade path

For the `/root/9router` Git checkout, the repository uses `master`, not `main`.

1. Check current package version and remote.
2. Preserve local changes with `git stash` when appropriate.
3. Pull with `git pull origin master`.
4. Run `npm install`.
5. Run `npm run build` and inspect the real build output.
6. Restart only the 9router PM2 process after a successful build.
7. Verify PM2 reports the expected version and `online`.
8. Verify HTTP directly: `/v1/models` must return 200; dashboard may redirect with 308.

## 2026-08-07 verified result

Upgrade completed from 0.5.45 to 0.5.50. The pull changed 180 files; build passed, PM2 stayed online, `/v1/models` returned 200, and `/dashboard/` returned 308.

## Pitfalls

- Do not pull `main`; this repository's default branch is `master`.
- Build before restart; PM2 serves the generated standalone artifacts.
- Do not use `npm audit fix --force` during an upgrade.
- A successful build is not enough for a route change; curl the actual URL.
