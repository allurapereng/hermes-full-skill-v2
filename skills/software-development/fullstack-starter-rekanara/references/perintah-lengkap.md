# Perintah lengkap kedua starter

## monorepo-vite-nestjs (NestJS + Vite)

```bash
# install & env
pnpm install
cp .env.example .env
cp apps/web/.env.example apps/web/.env

# infra
docker compose up -d postgres redis mailpit minio

# db (jalankan di root, memakai --filter)
pnpm --filter @workspace/api exec prisma migrate deploy
pnpm --filter @workspace/api db:seed

# dev
pnpm --filter @workspace/api start:dev     # :3000, Swagger /api/docs, /api/docs-json, /api/docs-yaml
pnpm --filter web dev                      # :5173

# verifikasi
pnpm lint && pnpm typecheck && pnpm test && pnpm build
pnpm smoke                                 # API_BASE_URL, SUPER_ADMIN_*

# e2e
docker compose up -d postgres_test         # :5433
cd apps/api && DATABASE_URL=postgresql://app:app@localhost:5433/app_test pnpm exec prisma migrate deploy
pnpm --filter @workspace/api test:e2e

# shadcn (dari root)
pnpm dlx shadcn@latest add <name> -c apps/web

# prisma lain (di apps/api)
pnpm db:migrate      # migrate dev
pnpm db:deploy
```

Env penting: `DATABASE_URL` literal (Prisma CLI), `CORS_ORIGIN`, `VITE_API_BASE_URL` (harus
berakhir `/api/v1`), `JWT_ACCESS_SECRET`, `REFRESH_TOKEN_PEPPER`, `SUPER_ADMIN_PASSWORD`, `SENTRY_DSN` opsional.

## govite-fullstack (Go + Vite)

```bash
# infra
docker compose up -d postgres redis mailpit minio   # 5434 / 6380 / 8025+1025 / 9100 (console 9101)

# backend
cd be
cp .env.example .env
make migrate      # goose
make seed         # permission catalog + super admin
make dev          # air hot reload, :3000, prefix /api/v1
make run          # tanpa hot reload
make build        # bin/api
make lint test
make test-e2e     # butuh postgres_test :5436 (TEST_DATABASE_URL)
make gen          # policy Go -> TS (packages/contracts)

# frontend
cd ../fe
pnpm install
cp apps/admin/.env.example apps/admin/.env
pnpm dev          # :5173, Vite proxy /api -> :3000
pnpm lint && pnpm typecheck && pnpm test && pnpm build

# e2e browser & smoke (dari root repo)
scripts/e2e.sh
API_BASE_URL=http://localhost:3000/api/v1 scripts/smoke.sh
```

Aturan backend yang mudah dilanggar:
- Fiber `Immutable: true` → jangan simpan slice dari `c.Body()`/`c.Params()`.
- Handler mengembalikan `error`; `httpx.ErrorHandler` yang merender envelope.
- Helper sukses: `httpx.OK/Created/Page/NoContent/File`; list pakai `httpx.Pagination` + `httpx.NewPageMeta`.
- Validasi: `httpx.Body/Query` dengan tag `validate` (tag `password` membaca `policy.Security`).
- Route: publik di `api`, self-service di `me` (JWT saja), sisanya `rbac.Guarded`.
- Swagger `/api/docs` + `/api/docs-json|yaml` hanya di luar produksi.
