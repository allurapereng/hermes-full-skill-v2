---
name: lore
description: "Use when maintaining long-term project memory in .lore/."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags:
- memory
- lore
- architecture
- decisions
triggers:
- pengguna menyebut lore atau subcommand-nya
- perlu mencatat keputusan, arsitektur, atau konvensi proyek
- audit/sync/compress memori proyek di .lore/
dependencies:
- repo git proyek
- scripts/list_entries.py (stdlib)
metadata:
  hermes:
    category: software-development
---

# Lore

Long-term knowledge base untuk proyek software, dirawat agen. **Bukan** dev journal atau
changelog: menyimpan konteks yang biasanya hanya ada di kepala developer awal — apa proyeknya
(architecture), kenapa pilihan diambil (decisions), bagaimana kode harus ditulis (conventions).
Disimpan sebagai Markdown polos di `.lore/` di root proyek; agen mana pun yang bisa membaca file
bisa mengonsumsinya.

## When to use

Dua tingkat pemicu: (1) memuat skill, (2) proposal internal setelah dimuat.

- Pengguna eksplisit menyebut `lore` / subcommand (`init`, `sync`, `query`, `audit`, `compress`, `mirror`, `history`) atau merujuk `.lore/`.
- Diminta mencatat, mengingat, mengaudit, atau meringkas memori proyek tentang keputusan, arsitektur, konvensi, atau scope monorepo.
- `sync` berjalan setelah perubahan besar: 50+ baris berubah di 2+ direktori, modul/dependensi top-level bertambah/hilang, atau konvensi baru dibahas eksplisit.
- Agen akan menulis kode yang melanggar entri memori aktif (non-stale), atau pengguna meminta sesuatu yang bertentangan dengan memori.

- Bukan untuk: perintah native agen (`/init`, `/compact`) atau frasa generik "init"/"compress"/"audit" tanpa konteks lore; bukan untuk security audit, query SQL, atau changelog commit; bukan untuk mengekstrak memori dari percakapan tanpa diminta.

## Alur kerja

1. **Kenali pemicu** — petakan permintaan ke salah satu dari tujuh perintah: init, sync, query, audit, compress, mirror, history (`references/workflows.md`).
2. **Tentukan root & target** — konfirmasi root proyek dan file tujuan; tolak symlink/non-regular target.
3. **Baca state** — `.lore/SUMMARY.md` dulu, lalu buka entri yang dirujuk; `scripts/list_entries.py --json` untuk enumerasi.
4. **Kerjakan perintah**:
   - `init` — scan proyek, tulis proposal ke `.lore/draft/`, tunjukkan ringkasan, terapkan setelah persetujuan, lalu compress + mirror.
   - `sync` — deteksi delta (`git diff`), usulkan entri baru/perubahan, cek duplikat, jangan sentuh mirror.
   - `query` — cari entri relevan dan jawab dengan merujuk ID/berkas.
   - `audit` — cek entri stale/konflik dengan kode; laporan saja, tidak mengubah file utama.
   - `compress` — regenerasi `SUMMARY.md`; tidak menghapus/mengedit entri; pertahankan My notes.
   - `mirror` — regenerasi bagian `## Lore` di file platform (CLAUDE.md dll), My notes verbatim.
   - `history` — tampilkan commit terkait entri/berkas/scope.
5. **Tulis atomik** — siapkan perubahan di memori, bandingkan dengan asli, ganti per file; pertahankan catatan pengguna.
6. **Verifikasi** — baca ulang file, cek ID/hash, `#added`, dan tidak ada entri yatim/duplikat.

## Perintah kunci

```bash
# inventaris entri (JSON untuk diproses)
python3 scripts/list_entries.py --json | head -40

# kandidat duplikat & stale (read-only)
python3 scripts/find_duplicates.py --json
python3 scripts/find_stale.py --json

# hash 4 karakter untuk ID entri baru
python3 scripts/id_hash.py "Chose Zustand over Redux"

# riwayat entri (ikuti rantai #superseded-by bila perlu)
python3 scripts/history.py <entry-id> --follow-superseded

# struktur memori
find .lore -maxdepth 3 -type f | sort
```

Struktur direktori:

```
.lore/
|-- SUMMARY.md        # Top-level digest of key entries. New agents read this first, then open referenced entries.
|-- .config.json      # Optional config: auto_mirror, sync_trust, mirror_targets, etc.
|-- _global/          # Cross-scope facts (whole-project architecture, global decisions)
|   |-- ARCHITECTURE.md
|   |-- DECISIONS.md
|   `-- CONVENTIONS.md
|-- scopes/           # Per-scope facts
|   `-- <scope-name>/
|       |-- ARCHITECTURE.md
|       |-- DECISIONS.md
|       `-- CONVENTIONS.md
|-- draft/            # Used only by `init`. Proposals pending user confirmation.
|-- audit/            # Used only by `audit`. Reports; never mutates main files.
`-- .archive/         # My notes backups (mirror wipe only); see references/platform-mirrors.md.
```

Format entri:

```
- [ARCH-2026-07-09-a3f2] Use Next.js App Router; reason: streaming + RSC. #added:2026-07-09
- [DEC-2026-02-03-7c19] Chose Zustand over Redux; reason: 60% less boilerplate. #added:2026-02-03
- [CONV-2026-01-20-b1e8] Never commit secrets; use `dotenv` + `.env.local` (gitignored). #added:2026-01-20
```

Contoh alert konflik:

```
[ALERT] Conflict detected:
  Memory [_global/CONVENTIONS.md#CONV-2026-01-20-b1e8]: "All API calls go through lib/api.ts"
  Current code: backend/src/api/users.ts:1 imports fetch directly
  Action: Check the current user request and verified code. Honor existing authorization; explain the conflict without treating memory as a permission gate.
```

## Aturan kerja

- What this skill is — two-tier trigger model (lihat `references/asli.md`).
- `sync` proposes when 50+ changed lines span 2+ directories, OR a new top-level module/directory/dependency was added or removed, OR a new convention was explicitly discussed in chat.
- `compress` appends a `[COMPRESS NOTICE]` to sync proposals when entries > 500, `SUMMARY.md` is missing, or last compression > 30 days ago.
- `sync` emits `[ALERT]` markers when an active entry conflicts with current code or with a candidate change.
- `mirror` regenerates automatically during `compress` if `auto_mirror: true` is set in `.lore/.config.json`.
- **Compress**: controlled by `.lore/.config.json#auto_mirror`. Default is `false` (ask per target). When `true`, mirrors update automatically. My notes section is **always** preserved.
- If the user runs `lore init` and a non-lore `CLAUDE.md` exists, the init takeover check (step 0 in the `init` workflow) handles integration.
- If the user runs the agent's native `/init` on a project that already has `.lore/`, the skill should ask whether the user wants to take over the existing `CLAUDE.md` or leave it alone.
- If both `lore sync` and `/compact` are available, they do unrelated work — run them independently.
- If the user's intent is ambiguous (e.g. they say "init" without "lore"), defer to the agent's native `/init`. Do not silently invoke `lore init`.
- `sync` is processing a candidate change that touches a conflicting entry.

## Jebakan

- **GEJALA**: `sync` mengubah mirror setiap kali dan `git log` jadi bising. **OBAT**: default-nya `sync` tidak menyentuh mirror; `sync_updates_mirror: false`.
- **GEJALA**: memori jadi changelog berisi semua commit. **OBAT**: hanya simpan yang perlu diketahui agen berikutnya.
- **GEJALA**: menyalin potongan kode ke entri. **OBAT**: simpan fakta, tautkan berkas (`see src/store/index.ts`).
- **GEJALA**: entri mengklaim `react@18` padahal kode `react@16`. **OBAT**: kode menang untuk audit, tetapi entri diperbarui, bukan diperbaiki diam-diam.
- **GEJALA**: ekstraksi memori otomatis dari obrolan mengotori bank. **OBAT**: jangan mining percakapan tanpa diminta eksplisit.
- **GEJALA**: `compress` menghapus detail. **OBAT**: `compress` hanya menulis `SUMMARY.md`, tidak pernah menghapus/mengedit entri.
- **GEJALA**: target mirror symlink/berubah saat menulis. **OBAT**: validasi target, tolak symlink dan non-regular, ganti per file secara atomik.

## Guardrail

- Jangan pernah menulis ke `.lore/` di luar proyek yang diizinkan pengguna.
- Jangan pernah menghapus atau mengedit catatan "My notes" saat mirror/compress.
- Jangan pernah mengubah file utama lewat `audit`; audit hanya menulis laporan.
- Jangan pernah menyimpulkan `lore init` dari kata "init" saja; defer ke perintah native agen.
- Jangan pernah menganggap memori sebagai izin; kode dan permintaan pengguna saat ini yang berlaku.

## Kriteria selesai

- [ ] Perintah yang diminta teridentifikasi dan dijalankan sesuai `references/workflows.md`.
- [ ] Entri baru punya ID deterministik, `#added`, dan layer yang benar (ARCH/DEC/CONV).
- [ ] Target tervalidasi (bukan symlink), perubahan atomik, catatan pengguna utuh.
- [ ] Duplikat/stale diperiksa (`find_duplicates.py`, `find_stale.py`) dan ditangani.
- [ ] `SUMMARY.md` sinkron bila compress dijalankan; mirror hanya berubah bila diminta.

## Rujukan

- references/asli.md
- references/audit-template.md
- references/compatibility.md
- references/config.md
- references/entry-format.md
- references/workflows.md
- references/platform-mirrors.md
- references/stale-new-markers.md
- scripts/README.md

## Sumber

- https://git-scm.com/docs/git-log#_date_formats
- https://git-scm.com/docs/git-diff
- https://keepachangelog.com/en/1.1.0/
