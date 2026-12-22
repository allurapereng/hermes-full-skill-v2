---
name: devcontainer-setup
description: "Use when drafting a devcontainer for a project."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Devcontainer Setup

Membuat/menambah `.devcontainer/` untuk lingkungan pengembangan terisolasi: pilih bahasa,
tulis `devcontainer.json` (+ Dockerfile bila perlu), verifikasi JSON, lalu uji build/exec.
Sumber upstream: `trailofbits/skills` (lihat `UPSTREAM-NOTICE.md`); bundle ini **tidak**
menyertakan template Dockerfile/resources — draft konfigurasi minimal yang direview manual.

## When to Use

- User minta "set up a devcontainer" / "add devcontainer support", atau ingin environment Claude Code tersandbox.
- Butuh env pengembangan terisolasi dengan konfigurasi persisten (bahasa, CLI, tools) per proyek.
- Menyesuaikan `devcontainer.json` yang sudah ada (tambah feature, port, lifecycle command).
- Bukan untuk: sekadar bertanya Docker/container umum; bukan untuk deploy container produksi (ini dev only); bukan untuk menyalin template upstream yang tidak ada di bundle.

## Alur kerja

1. **Recon proyek.** Tentukan nama (urutan: `package.json` → `name`, `pyproject.toml` → `project.name`,
   `Cargo.toml` → `package.name`, `go.mod` → module path segmen terakhir, fallback nama direktori);
   slug = lowercase, spasi/underscore → `-`.
2. **Deteksi stack** dari file: Python (`pyproject.toml`, `*.py`), Node/TS (`package.json`, `tsconfig.json`),
   Rust (`Cargo.toml`), Go (`go.mod`, `go.sum`). Multi-bahasa: prioritas Python → Node → Rust → Go
   (Python pakai Dockerfile untuk uv+Python; lainnya pakai feature).
3. **Pilih basis.** `image` (jadi, cepat) atau `build.dockerfile` (butuh versi/tool spesifik).
   Cek tag image yang dipakai memang ada; jangan mengarang tag.
4. **Tulis `.devcontainer/devcontainer.json`** (JSON valid, tanpa trailing comma): `name`, `image` atau `build`,
   `features`, `postCreateCommand` (opsional), `forwardPorts`, `remoteUser`, `customizations`.
   Feature harus versi patch (`"ghcr.io/devcontainers/features/node:1"`), bukan `latest`.
5. **Lifecycle hanya bila lockfile ada & direview**: `uv sync --locked && npm ci`; npm lock (`package-lock.json`) → `npm ci`;
   `pnpm-lock.yaml` → `pnpm install --frozen-lockfile`; `yarn.lock` → `yarn install --immutable` (Yarn modern) atau
   `yarn install --frozen-lockfile` (Classic).
6. **Validasi + uji.** Parse JSON, lalu `npx @devcontainers/cli up --workspace-folder .` (butuh Docker);
   masuk dengan `devcontainer exec`. Tanpa Docker CLI, setidaknya validasi JSON dan review isi.

## Perintah nyata

```bash
mkdir -p .devcontainer
python3 - <<'PY'
import json, pathlib
p = pathlib.Path(".devcontainer/devcontainer.json")
json.load(open(p)); print("ok", p)
PY

# Dev Containers CLI (butuh Docker daemon)
npx @devcontainers/cli up --workspace-folder .
npx @devcontainers/cli exec --workspace-folder . bash -lc 'python --version && node --version'
npx @devcontainers/cli build --workspace-folder .
```

Contoh minimal (Python + uv, tanpa template upstream):

```json
{
  "name": "my-project",
  "build": { "dockerfile": "Dockerfile" },
  "features": {
    "ghcr.io/devcontainers/features/node:1": { "version": "22" }
  },
  "postCreateCommand": "uv sync --locked",
  "forwardPorts": [8000],
  "remoteUser": "vscode"
}
```

```dockerfile
FROM mcr.microsoft.com/devcontainers/base:ubuntu
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
RUN uv python install 3.13 --default
```

## Jebakan

- **Template upstream tidak dibundel** → jangan jalankan helper/Dockerfile yang tidak ada; jangan mengarang `post_install.py`/`.zshrc`/`install.sh`.
- **`postCreateCommand` menjalankan kode repo** → review script/lockfile dulu; jangan aktifkan bila dependensi/izin belum jelas; tidak ada `postCreateCommand` lebih aman daripada asal jalan.
- **Feature butuh jaringan & distro cocok** (banyak feature Debian/Ubuntu); cek base image.
- **Versi feature mengambang**: pakai major (`:1`) dan catat; jangan `:latest`.
- **Keamanan**: devcontainer menjalankan kode image/feature/lifecycle dan me-mount host; hindari Docker socket, kredensial host, `privileged`, `NET_ADMIN`; jangan sebut ini isolasi kuat.
- **Volume persisten** bisa menyimpan kredensial; scope per proyek/user.
- **`forwardPorts` "db:5432"** untuk service lain (Compose), bukan port lokal; `portsAttributes` untuk label.
- **`remoteUser` salah** → permission/Docker socket error di dalam container.
- Jangan ubah lockfile existing hanya agar lifecycle jalan; hormati pilihan package manager proyek.

## Rujukan

- references/asli.md
- references/dockerfile-best-practices.md
- references/features-vs-dockerfile.md
- UPSTREAM-NOTICE.md

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- `json.load` sukses + `devcontainer up` sukses + perintah cek versi di dalam container keluar 0.

## Sumber

- https://containers.dev/implementors/json_reference/
- https://containers.dev/implementors/features/
- https://github.com/devcontainers/cli
- https://github.com/trailofbits/skills
