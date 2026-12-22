---
name: cc-skill-project-guidelines-example
description: "Use when a project needs a concrete guidelines example."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Project Guidelines — worked example (Next.js + FastAPI + Supabase)

Contoh guideline proyek lengkap yang bisa disalin ke `CLAUDE.md` / `AGENTS.md` sebuah repo:
aturan kode, struktur folder, pola API, syarat test, dan checklist rilis. Pakai sebagai cetakan,
bukan sebagai kebenaran mutlak untuk semua stack.

## When to use

- A repo needs a concrete, copyable project-guidelines file for a Next.js 15 + FastAPI +
  Supabase + Cloud Run stack and you want a proven starting shape.
- You are writing or reviewing a project-specific skill and need one complete example of rules,
  file layout, response format, and completion checklist in one place.
- Onboarding a codebase that already matches this stack and wants a baseline standard for
  immutability, TDD, file size, validation, and error handling.
- Bukan untuk: menjalankan proyek contoh ini sebagai produk jadi; memilih stack untuk ide baru
  (pakai `idea-to-blueprint`); aturan generik penulisan skill (pakai `hermes-skill-creator` atau
  `agent-instructions`).

## Alur kerja

1. Baca seluruh contoh; tandai bagian yang relevan dengan repo target (stack, test runner,
   deployment).
2. Buang bagian yang tidak berlaku — jangan biarkan contoh menjadi aturan mati yang membuat
   agen mengejar perintah yang tidak ada.
3. Salin hasil yang sudah dipangkas ke `CLAUDE.md` (Claude Code) atau `AGENTS.md` (Codex/Hermes)
   di root repo.
4. Cocokkan setiap perintah di bagian checklist dengan `package.json` / `pyproject.toml` nyata;
   ganti yang tidak ada.
5. Jadikan checklist bagian "Verification checklist" sebagai gerbang PR; jalankan perintahnya dan
   lampirkan hasil.

## Prinsip kode (dari contoh)

- **No emojis** in code, comments, or documentation
- **Immutability** - never mutate objects or arrays
- **TDD** - write tests before implementation
- **80% coverage** minimum
- **Many small files** - 200-400 lines typical, 800 max
- **No console.log** in production code
- **Proper error handling** with try/catch
- **Input validation** with Pydantic/Zod

## Stack yang dicontohkan

- **Frontend**: Next.js 15 (App Router), TypeScript, React
- **Backend**: FastAPI (Python), Pydantic models
- **Database**: Supabase (PostgreSQL)
- **AI**: Claude API with tool calling and structured output
- **Deployment**: Google Cloud Run
- **Testing**: Playwright (E2E), pytest (backend), React Testing Library

## Arsitektur

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend                            │
│  Next.js 15 + TypeScript + TailwindCSS                     │
│  Deployed: Vercel / Cloud Run                              │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                         Backend                             │
│  FastAPI + Python 3.11 + Pydantic                          │
│  Deployed: Cloud Run                                       │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
        ┌──────────┐   ┌──────────┐   ┌──────────┐
        │ Supabase │   │  Claude  │   │  Redis   │
        │ Database │   │   API    │   │  Cache   │
        └──────────┘   └──────────┘   └──────────┘
```

## Struktur file

```
project/
├── frontend/
│   └── src/
│       ├── app/              # Next.js app router pages
│       │   ├── api/          # API routes
│       │   ├── (auth)/       # Auth-protected routes
│       │   └── workspace/    # Main app workspace
│       ├── components/       # React components
│       │   ├── ui/           # Base UI components
│       │   ├── forms/        # Form components
│       │   └── layouts/      # Layout components
│       ├── hooks/            # Custom React hooks
│       ├── lib/              # Utilities
│       ├── types/            # TypeScript definitions
│       └── config/           # Configuration
│
├── backend/
│   ├── routers/              # FastAPI route handlers
│   ├── models.py             # Pydantic models
│   ├── main.py               # FastAPI app entry
│   ├── auth_system.py        # Authentication
│   ├── database.py           # Database operations
│   ├── services/             # Business logic
│   └── tests/                # pytest tests
│
├── deploy/                   # Deployment configs
├── docs/                     # Documentation
└── scripts/                  # Utility scripts
```

## Pola respons API (FastAPI)

```python
from pydantic import BaseModel
from typing import Generic, TypeVar, Optional

T = TypeVar('T')

class ApiResponse(BaseModel, Generic[T]):
    success: bool
    data: Optional[T] = None
    error: Optional[str] = None

    @classmethod
    def ok(cls, data: T) -> "ApiResponse[T]":
        return cls(success=True, data=data)

    @classmethod
    def fail(cls, error: str) -> "ApiResponse[T]":
        return cls(success=False, error=error)
```

## Perintah nyata

```bash
# frontend: typecheck + build + cari sisa console.log
cd frontend && npx tsc --noEmit && npm run build
grep -rn "console\.log" src --include='*.ts' --include='*.tsx'

# backend: test + gerbang coverage (angka 80 ditegakkan, bukan ditulis)
cd backend && poetry run pytest -q --cov --cov-fail-under=80
poetry run pytest tests/test_api.py -q -x

# E2E
cd frontend && npx playwright test

# pemeriksaan cepat rahasia hardcoded
grep -rniE "(api_key|secret|password|token)[[:space:]]*=[[:space:]]*['\"][^'\"]+" \
  backend frontend/src --include='*.py' --include='*.ts' --include='*.tsx'

# ukuran file yang melanggar batas 800 baris
find frontend/src backend -name '*.py' -o -name '*.ts' -o -name '*.tsx' | xargs wc -l | sort -n | tail -5
```

## Verification checklist (gerbang PR)

- [ ] All tests passing locally
- [ ] `npm run build` succeeds (frontend)
- [ ] `poetry run pytest` passes (backend)
- [ ] No hardcoded secrets
- [ ] Environment variables documented

## Jebakan

- **Contoh bukan kontrak.** Jangan paksa `npm run build` atau `poetry` bila repo memakai pnpm/uv;
  cocokkan perintah dengan lockfile nyata sebelum menyalin checklist.
- **Angka 80% harus ditegakkan alat.** Menulis "80% coverage minimum" di panduan tidak
  menghentikan PR; butuh `--cov-fail-under=80` atau gate CI.
- **Pydantic v1 vs v2.** Contoh `Generic[T]` + `class Config` lama bisa gagal di v2; cek
  `pydantic.__version__` dan pakai `model_config` bila perlu.
- **Next.js App Router ≠ Pages API.** Route handler ada di `app/api/.../route.ts`, bukan
  `pages/api`; pola `console.log` dan `use client` beda aturannya.
- **Jangan salin domain/contoh kredensial** (`xxx.supabase.co`, `api.example.com`) ke kode nyata.
- **"No console.log" jangan sampai menghapus logging error yang sah** — pakai logger, bukan
  menghapus semua output.
- **Imutabilitas ekstrem bisa memperlambat hot path.** Dokumentasikan pengecualian dengan alasan.

## Rujukan

- references/asli.md

## Sumber

- https://github.com/anthropics/skills
- https://github.com/sickn33/antigravity-awesome-skills
- https://agentskills.io/specification
- https://hermes-agent.nousresearch.com/docs/developer-guide/creating-skills

## Verifikasi

- Jalankan `npx tsc --noEmit` dan `poetry run pytest -q --cov --cov-fail-under=80`; exit code 0
  dan ringkasan coverage nyata harus terlihat.
- Uji gate coverage dengan menghapus satu test sementara → harus exit non-zero.
- `grep -rn "console\.log" src` harus 0 match pada kode produksi.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
