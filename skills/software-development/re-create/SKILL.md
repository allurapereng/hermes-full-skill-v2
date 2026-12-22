---
name: re-create
description: "Use when a rotted module must be deleted and rebuilt."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Re create — Controlled Erasure & Rebuild (Hollow Purple)

Rewrites are dangerous not because rebuilding is hard, but because it is easy to silently erase
behavior that was working and expected. This skill enforces a complete inventory of what must
survive before a single line is deleted, and a full verification that everything survived after
the rebuild.

## When to use

- Use when a file, module, or component needs to be completely deleted and rewritten from scratch.
- Use when structural rot is so deep that individual fixes would only make it worse.
- Use when accumulated technical debt makes the code unmaintainable.
- Use when the target is fundamentally broken and beyond saving.
- Bukan untuk: partial refactor, perbaikan satu fungsi, rename, atau patch terarah — pakai edit
  biasa; mengganti kode hanya karena "rapi" tanpa masalah struktural; menambah fitur saat menulis
  ulang (itu tugas terpisah).

## Alur kerja

1. **Phase 1 — Justify the erasure.** Prove that a full rewrite is necessary by answering:
   - **What specifically is broken or unsalvageable?** (not "it's messy" — specific structural
     problems that make targeted fixes impossible or counterproductive)
   - **Why would targeted edits make things worse, not better?** Patching on top of rot compounds
     complexity and architectural mismatch.
   - **What is the concrete cost of keeping the current implementation?** Maintenance burden,
     bug surface, performance, developer velocity.
2. **Phase 2 — Build the preservation list.** Before touching code, list:
   - **Public interfaces** — functions, classes, types, or exports that other parts of the
     codebase call
   - **Implicit contracts** — behaviors that other files depend on even if not formally typed
   - **Working behaviors** — things the current implementation does correctly that must continue
     to work
   - **Non-obvious logic** — edge cases, guards, or special handling that looks incidental but
     is intentional
3. **Phase 3 — Map the blast radius.** List every file that imports from or depends on the
   target, and read each one before erasure.
4. **Phase 4 — Write the erasure plan** (template below) and get explicit confirmation. Pause if
   scope expands: if deletion reveals unexpected dependencies not in the blast-radius list, stop
   and report before continuing.
5. **Phase 5 — Delete cleanly and rebuild.** Delete only the declared target: not commented out,
   not renamed to `_old`, not archived in place. No bonus features: the rebuild implements what
   was declared; improvements and cleanup of adjacent things are a separate task.
6. **Phase 6 — Verify and report.** Re-read each dependent file and confirm it still uses the new
   implementation; verify signatures, exports, and behaviors it relied on; flag any breakage and
   propose a fix before declaring done.

## Aturan kerja

- **DO NOT** use for partial refactors, single-function fixes, or targeted edits.
- **No deletion before user confirmation.** Ever.
- **Delete only the declared target.** Nothing outside the declared scope is touched during
  erasure.
- **Pause if scope expands.** Stops and reports before continuing.
- **No bonus features.** New improvements, extra functionality, and cleanup of adjacent things
  are a separate task.

## Perintah nyata

```bash
# 0. kerja di cabang supaya penghapusan bisa dipulihkan
git switch -c rewrite/<target>

# 1. jejak sejarah dan semua pemakai (termasuk impor dinamis/string)
git log --oneline -8 -- <path>
git grep -nE "(from|import) .*<module>" -- '*.py'
git grep -n "<symbol>" -- . ':!<target>'
git grep -nE "['\"\w.<module>['\"\w]" -- '*.py'   # referensi string/registry

# 2. inventaris ekspor yang wajib selamat
python3 -c "import ast; m=ast.parse(open('<path>').read()); \
print([n.name for n in m.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))])"
grep -n "__all__" <path>

# 3. hapus target lalu cek tidak ada sisa
git rm -r <target> && find . -name "__pycache__" -path "*<target>*" -prune -exec rm -rf {} +
git grep -n "<module>" -- . ':!<target>'

# 4. bukti pascarebuild
pytest -q tests/ -x
git diff --stat main...HEAD
git status --short
```

## Template erasure plan

```
HOLLOW PURPLE — ERASURE PLAN
─────────────────────────────────────────
TARGET FOR ERASURE:
  [file path or module name]

WHY TARGETED FIXES ARE WRONG:
  [specific justification — architectural rot, fundamental mismatch, etc.]

PRESERVATION LIST (must survive the rewrite):
  - [public interface / export 1] → [what it does, who depends on it]
  - [public interface / export 2] → [what it does, who depends on it]
  - [working behavior 1]          → [what it does, why it must be kept]
  - [non-obvious logic 1]         → [what it guards against]

BLAST RADIUS (files that depend on the target):
  - [file path] → depends on [what specifically]

NEW IMPLEMENTATION PLAN:
  [Description of what the rebuild will look like — structure, approach, key decisions]

WHAT WILL NOT BE PRESERVED:
  [Anything intentionally dropped and why — dead code, deprecated behavior, etc.]
─────────────────────────────────────────
Confirm to proceed with erasure and rebuild.
```

```
REBUILD PROGRESS
─────────────────────────────────────────
Preservation List:
  ✓ [interface 1]         → implemented
  ✓ [working behavior 1]  → implemented
  ✗ [non-obvious logic 1] → pending
─────────────────────────────────────────
```

```
HOLLOW PURPLE — VERIFICATION
─────────────────────────────────────────
Preservation List:          ALL ITEMS ✓
Blast radius files checked:
  - [file] → ✓ compatible with new implementation
New issues introduced:      NONE / [describe if found]
─────────────────────────────────────────
Status: CLEAN ✓  /  NEEDS FOLLOW-UP ⚠
```

## Jebakan

- **Impor dinamis dan string registry tidak tertangkap grep impor.** Cari juga nama modul sebagai
  literal string, entri `importlib.import_module("...")`, dan plugin registry.
- **Test bisa men-monkeypatch fungsi privat.** `git grep -n "<nama_fungsi>" -- tests/` sebelum
  menghapus; kalau test memakai `monkeypatch.setattr`, fungsi itu bagian dari kontrak.
- **`__init__.py` dan `__all__` adalah permukaan publik.** Re-export di paket bisa membuat
  pemakai tidak terlihat oleh grep impor langsung.
- **Hapus berarti hapus.** File `_old`, kode yang dikomentari, atau arsip di tempat membuat
  kebingungan dan tetap dihitung sebagai utang.
- **Verifikasi hanya dengan test lama tidak cukup.** Tambah minimal satu cek impor nyata dan satu
  cek tanda tangan fungsi yang dipreservasi.
- **Jangan menjalankan git reset/checkout yang mengklaim ulang perubahan user.** Simpan di
  cabang `rewrite/...` agar bisa dibandingkan.

## Rujukan

- references/asli.md

## Sumber

- https://martinfowler.com/bliki/TechnicalDebt.html
- https://refactoring.com/catalog/
- https://martinfowler.com/bliki/StranglerFigApplication.html
- https://google.github.io/eng-practices/review/

## Verifikasi

- `pytest -q tests/ -x` harus lulus pada cabang rewrite, bukan hanya di main.
- `git grep -n "<module>" -- . ':!<target>'` harus kosong sesudah penghapusan.
- Jalankan template HOLLOW PURPLE — VERIFICATION dan isi setiap baris dengan bukti; item
  `pending` berarti belum selesai.
- Uji satu kasus gagal: ubah sementara satu tanda tangan fungsi yang dipreservasi → test harus
  merah, bukan tetap hijau.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
