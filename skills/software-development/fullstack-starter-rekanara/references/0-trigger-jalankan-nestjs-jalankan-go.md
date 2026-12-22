# 0. Trigger: "jalankan nestjs" / "jalankan go"

## 0. Trigger: "jalankan nestjs" / "jalankan go"

Check the box first: `docker version --format '{{.Server.Version}}'`. When Docker is present use the
repo's own `docker compose` path (§2). When it is absent, the no-Docker recipe below stands both
panels up on host services (pnpm may also be missing):

```bash
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq postgresql redis-server
npm i -g pnpm@10
su postgres -c "psql -c \"CREATE ROLE app LOGIN PASSWORD 'app' SUPERUSER\""
su postgres -c "createdb -O app app"; su postgres -c "createdb -O app app_go"; su postgres -c "createdb -O app app_test"
# Go toolchain: /usr/local/go1.26/bin (export PATH, GOTOOLCHAIN=local)
```

One Postgres (5432) serves both stacks: DB `app` for NestJS, `app_go` for Go, `app_test` for tests.
Point both `.env` files at 5432 and Redis at 6379 (ignore the compose ports in the starters).

Ports used so the panels coexist with the operator's existing ones (8080/8099/8101/8105/8199):
NestJS API **3100**, web **5180**; Go API **3200**, web **5280**.

Sequence that works:
```bash
cp .env.example .env            # then set APP_PORT, DATABASE_URL, CORS_ORIGIN=http://<ip>:<web port>
pnpm install                    # NestJS root; for Go: cd fe && pnpm install
pnpm --filter @workspace/api exec prisma generate && pnpm --filter @workspace/api exec prisma migrate deploy
pnpm --filter @workspace/api db:seed
pnpm --filter @workspace/api build && pnpm --filter web build
# Go: cd be && cp .env.example .env && ./bin/api migrate && ./bin/api seed  (build: go build -o bin/api ./cmd/api)
#     cd fe && pnpm install && cp apps/admin/.env.example apps/admin/.env && pnpm --filter admin build
```

Run with PM2 (nest API entry is `dist/src/main.js`, cwd `apps/api` because the root `.env` is
loaded relative to cwd):
```bash
pm2 start /root/<p>/apps/api/dist/src/main.js --name <p>-api --cwd /root/<p>/apps/api
pm2 start npx --name <p>-web --cwd /root/<p>/apps/web -- vite preview --port 5180 --host 0.0.0.0
pm2 start /root/panel-go/be/bin/api --name panel-go-api --cwd /root/panel-go/be
pm2 start npx --name panel-go-web --cwd /root/panel-go/fe/apps/admin -- vite preview --port 5280 --host 0.0.0.0
```

Two blockers that always appear and their fixes:
- **MinIO**: `dl.min.io` answers `410 Gone` — MinIO server/mc are archived upstream, and Docker Hub /
  Quay pulls of `minio/minio` are not reachable from this VPS. Use **SeaweedFS** as the drop-in S3
  replacement (GitHub release `linux_amd64.tar.gz`, ~48 MB, extract `/opt/weed`):
  ```bash
  cat > /opt/s3.json <<'JSON'
  {"identities":[{"name":"panel","credentials":[{"accessKey":"<AK>","secretKey":"<SK>"}],"actions":["Admin","Read","Write","List","Tagging"]}]}
  JSON
  chmod 600 /opt/s3.json
  pm2 start /opt/weed --name storage-go -- server -dir=/root/seaweed-data \
    -ip=127.0.0.1 -ip.bind=127.0.0.1 -s3.ip.bind=0.0.0.0 \
    -s3 -s3.port=9100 -s3.config=/opt/s3.json -master.port=9333 -volume.port=8088 -filer -filer.port=8888
  ```
  Gotchas proven by upload tests: `-ip` (advertised) must be `127.0.0.1` too, otherwise the volume
  server hands out the public IP on 8088 and every PUT fails `dial tcp ...:8088` while bucket ops
  succeed; `-s3.ip.bind=0.0.0.0` publishes only the S3 port; the default `-volume.max=8` is consumed
  by the first bucket, so a second bucket fails every PUT with `failed to find writable volumes for
  collection:<name> … Not enough data nodes found!` — always pass `-volume.max=64` up front. In the app `.env` set
  `MINIO_ENDPOINT=127.0.0.1:9100`, `MINIO_PUBLIC_ENDPOINT=http://<ip>:9100` (needs scheme — it drives
  the presign host), and `STORAGE_PUBLIC_URL=http://<ip>:9100/<bucket>` (it is a base that is prefixed
  directly to the key, so it must include the bucket). Anonymous `GET /` stays 403; the bucket policy
  the app installs allows only `*/public/*` reads.

  Both starters can share one SeaweedFS instance with separate buckets (`app` for Go, `nest` for
  NestJS) as long as `-volume.max` leaves room for a volume per collection. NestJS reads
  `MINIO_ENDPOINT` + `MINIO_PORT` separately (no scheme) and creates the bucket + policy itself on
  boot, logging `Created bucket "<name>"`.
- **NestJS super admin**: the seed only sets `passwordHash` on create (re-running edits role only),
  and the Super Admin role ships with `require_two_factor = true`, so a fresh login returns
  `requiresTwoFactor` instead of a token. For a dev panel: `update "user" set password_hash=<argon2id>`
  and `update role set require_two_factor=false where name='Super Admin'`.

