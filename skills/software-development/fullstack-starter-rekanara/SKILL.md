---
name: fullstack-starter-rekanara
description: "Use when scaffolding an admin panel with Rekanara."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- fullstack
- nestjs
- golang
- starter
triggers:
- butuh panel admin/API dengan auth, RBAC, 2FA siap pakai
- memilih antara starter NestJS dan Go
- menyalin basis kode ke proyek baru lalu mengganti nama
dependencies:
- /root/rekanara/monorepo-vite-nestjs atau /root/rekanara/govite-fullstack
- pnpm, docker compose, postgres/redis
metadata:
  hermes:
    category: software-development
---

# Rekanara fullstack starters

## When to Use

Building or extending an admin panel/API and a ready-made baseline is wanted instead of a
blank repo: auth + RBAC + 2FA + audit log + uploads are already implemented in both starters.
Pick one of the two, copy it to `/root/<project>`, rename, and extend. Local copies live at
`/root/rekanara/monorepo-vite-nestjs` and `/root/rekanara/govite-fullstack` (shallow clones).

- Butuh starter admin panel dengan auth + RBAC + 2FA + audit log siap pakai.
- Perlu memilih, menyalin, atau memindahkan panel antara varian NestJS dan Go.

- Bukan untuk: proyek yang memang harus mulai dari nol (pilih framework sendiri), aplikasi mobile, atau stack di luar NestJS/Go (mis. Laravel, Django); bukan pula untuk men-deploy starter apa adanya ke produksi tanpa rename, ganti kredensial, dan ganti port.

## 1. Choose the variant

| | `monorepo-vite-nestjs` | `govite-fullstack` |
|---|---|---|
| API | NestJS 11 + Express 5 + Prisma 6 | Go 1.26 + Fiber v2 + pgx/sqlc + goose |
| Web | Vite 8 + React 19 + TanStack Router/Query | Vite + React, `fe/apps/admin` |
| Repo shape | pnpm workspace + Turborepo (`apps/api`, `apps/web`, `packages/*`) | `be/` (one Go module) + `fe/` (pnpm workspace, no Turbo) |
| Tests | Vitest unit + e2e (postgres_test 5433) | `go test` unit + e2e (postgres_test 5436) + Playwright |
| Use when | TypeScript end-to-end, Prisma migrations, Swagger in dev | smaller binary, sqlc, single Go module, same HTTP contract |

Both ship: JWT access + rotating refresh cookie, forgot/reset password, invites, RBAC
(`self|team|all` scopes, fail-closed), TOTP 2FA with backup codes, users bulk/CSV import-export,
audit log, in-app + FCM push notifications, announcements, branding/settings, system status +
Prometheus-style metrics, verified idempotent Midtrans webhooks, API keys, MinIO/S3 uploads.
The HTTP contract (paths, `{data,meta?,error?,status}` envelope, cookies, error codes) is
**intentionally identical** between the two — a panel built on one can be ported to the other.

## Alur kerja

1. **Tentukan varian** — pilih NestJS (TypeScript end-to-end) atau Go (binary kecil, sqlc) dari tabel.
2. **Salin** — `cp -a /root/rekanara/<variant> /root/<project>` lalu hapus `.git`.
3. **Rename** — nama workspace/package, brand string di settings, dan bucket MinIO.
4. **Set port unik** di `docker-compose.yml` + `.env` agar tidak bentrok panel lain.
5. **Bring up** — migrasi, seed, jalankan API + web sesuai varian.
6. **Login super admin**, aktifkan 2FA untuk role admin, lalu verifikasi smoke.
7. **Verifikasi sebelum klaim selesai** — lint/typecheck/test + smoke + daftar URL/port.

## 2. Bring it up (per variant)

NestJS variant:
```bash
pnpm install
cp .env.example .env && cp apps/web/.env.example apps/web/.env
docker compose up -d postgres redis mailpit minio      # 5432 / 6379 / 8025+1025 / 9000+9001
pnpm --filter @workspace/api exec prisma migrate deploy
pnpm --filter @workspace/api db:seed
pnpm --filter @workspace/api start:dev                 # :3000, Swagger /api/docs
pnpm --filter web dev                                  # :5173
```

Go variant:
```bash
docker compose up -d postgres redis mailpit minio      # 5434 / 6380 / 8025+1025 / 9100+9101
cd be && cp .env.example .env && make migrate seed && make dev   # :3000, /api/v1
cd fe && pnpm install && cp apps/admin/.env.example apps/admin/.env && pnpm dev  # :5173, proxies /api -> :3000
```

Verify before claiming anything works: NestJS `pnpm lint && pnpm typecheck && pnpm test`;
Go `cd be && make lint test`; FE `cd fe && pnpm lint && pnpm typecheck && pnpm test`.
Smoke: `scripts/smoke.sh` (needs `API_BASE_URL` + `SUPER_ADMIN_*` without 2FA).

## 3. Pitfalls that cost real time

- **Root `.env` only (NestJS)**: the API loads `../../.env` relative to cwd, so run API scripts
  via `pnpm --filter`, never `node dist/main` from inside `apps/api`.
- **`packages/contracts` resolves `src` for ESM but `dist` for CJS**: the API is CJS and has
  `prebuild`/`prestart:dev` steps — build contracts before running the API standalone.
- **`apps/web/src/routeTree.gen.ts` is generated** by the Vite plugin: committed, ignored by
  eslint/prettier, never hand-edit.
- **Ports differ per repo**: NestJS postgres 5432 / test 5433; Go postgres 5434 / test 5436.
  Both use mailpit 8025+1025 — do not start both stacks at once unless one mailpit is remapped.
- **Fiber v2 `Immutable: true`** (Go variant): never stash `c.Body()` / `c.Params()` slices; they
  are reused by fasthttp. Copy before keeping.
- **Errors are returned, not written**: `httpx.ErrorHandler` renders the envelope with Indonesian
  messages — keep handlers returning `error` instead of writing JSON directly.
- **Seed keeps the super admin**: re-running `make seed` preserves the existing password; the
  example credentials in `.env.example` are public, change them before exposing anything.
- **Migrations before traffic**: `prisma migrate deploy` / `make migrate`; behind a proxy set
  `TRUST_PROXY=true` or rate limits will see the proxy IP.

## 4. Turning a starter into a project

1. `cp -a /root/rekanara/<variant> /root/<project>` and delete `.git` before initialising a new repo.
2. Rename the workspace/package names, brand strings in settings, and the MinIO buckets.
3. Set a unique set of ports in `docker-compose.yml` + `.env` so it can coexist with the
   operator's existing panels (8080, 8099, 8101, 8105, 8199 are already used on this VPS).
4. Run migrate + seed, sign in as super admin, then enable required 2FA for the admin role.
5. Serve with PM2 (`pm2 start ... --name <project>`) and keep the SPA and API on one origin so
   the refresh cookie (path `/api/v1/auth`, `Secure`) works.

## Perintah kunci

```bash
# cek kedua salinan starter ada
ls -d /root/rekanara/monorepo-vite-nestjs /root/rekanara/govite-fullstack

# salin ke proyek baru + buang riwayat git
cp -a /root/rekanara/govite-fullstack /root/<project> && rm -rf /root/<project>/.git

# smoke test setelah stack hidup
API_BASE_URL=http://127.0.0.1:3000 SUPER_ADMIN_EMAIL=... SUPER_ADMIN_PASSWORD=... \
  bash scripts/smoke.sh

# lihat port yang sudah dipakai sebelum memilih
ss -ltnp | grep -E ':(3000|5173|5432|5434|6379|6380|8025|9000)\b'
```

## 5. Before reporting done

- migrations applied against the real DB, seed ran, login works;
- `lint/test/build` for the side you touched;
- the exact ports/URLs listed in the reply;
- say plainly which variant was used and which features were not exercised.

Detailed command reference: `references/perintah-lengkap.md`.

## Guardrail

- Jangan pernah men-deploy starter dengan kredensial contoh dari `.env.example`.
- Jangan pernah menjalankan starter langsung di `/root/rekanara/`; selalu salin ke proyek baru.
- Jangan memakai port yang sudah terpakai panel lain; cek `ss -ltnp` dulu.
- Jangan mengklaim selesai tanpa migrasi + seed + login nyata dan test yang relevan.

## Kriteria selesai

- [ ] Varian dipilih dan disebut alasannya.
- [ ] Repo baru di `/root/<project>`, `.git` lama terhapus, nama/brand/bucket/port sudah diganti.
- [ ] Migrasi dan seed berjalan; login super admin berhasil; 2FA admin aktif.
- [ ] Lint/typecheck/test sisi yang disentuh lulus; smoke.sh lulus.
- [ ] Port dan URL persis disebut; fitur yang belum diuji disebut jujur.

## Sumber

- https://docs.nestjs.com/
- https://www.prisma.io/docs
- https://gofiber.io/
- https://sqlc.dev/
