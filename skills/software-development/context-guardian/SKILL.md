---
name: context-guardian
description: 'Use when preserving context before compaction or handoff.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Context guardian

## When to Use

- Pengguna menyebut "compactacao contexto", "perda de contexto", "snapshot contexto", "preservar contexto", "contexto critico", atau "antes de compactar".
- Sesi sudah memakai ~60–70% jendela context, banyak file diedit, atau banyak tool call dan ada tugas berikutnya yang berpotensi menghasilkan output panjang.
- Pengguna minta "salva o estado antes de comprimir", "faz um checkpoint", "snapshot do contexto", "nao quero perder nada dessa sessao", atau "prepara pra compactacao".
- Bukan untuk: persistensi antar-sesi setelah sesi selesai (pakai `context-agent`), ringkasan biasa tanpa snapshot, atau tugas umum yang tidak menyentuh context.

Perbedaan peran:
- **context-guardian**: proteção em tempo real, DURANTE a sessão (sebelum kompaksi).
- **context-agent**: persistência entre sessões, APOS a sessão.

## Alur

1. Deteksi tanda bahaya: context ±60–70%, sesi berat, atau tugas panjang berikutnya.
2. Baca `references/extraction-protocol.md`; ekstrak hanya yang kritikal dengan skema tetap (file tersentuh, bug, keputusan, tugas pending, konvensi).
3. Cek kelengkapan dengan `references/verification-checklist.md` (tiap item: path absolut, alasan, alternatif, dependensi; tidak ada angka yang saling bertentangan).
4. Buat snapshot: `python3 scripts/context_snapshot.py save --project "..." --phase "..." --summary "..."`.
5. Skrip hanya menulis header — **tambahkan isi hasil ekstraksi ke file snapshot** sesuai protokol.
6. Verifikasi: daftar snapshot, baca yang terbaru, cocokkan dengan checklist; prune yang lama tanpa menghapus yang masih dipakai.
7. Susun briefing transisi 30 detik / 1 menit / 2 menit (lihat bawah) untuk serah terima.

### Briefing transisi

- **30 detik** — tulis mini-briefing: tugas pending, keputusan yang diambil, path file penting.
- **1 menit** — usulkan update `MEMORY.md` dengan informasi P0 (butuh izin pengguna).
- **2 menit** — bila diizinkan, tunjuk JSONL untuk `save --session` di Context Agent.

## Perintah nyata

```bash
# Buat snapshot (header saja; isi ditambahkan setelahnya)
python3 scripts/context_snapshot.py save \
  --project "proyek-a" --phase "implementasi" --summary "sebelum kompaksi konteks"

# Daftar snapshot + baca yang terbaru
python3 scripts/context_snapshot.py list
python3 scripts/context_snapshot.py latest

# Baca satu snapshot berdasarkan nama kanonik
python3 scripts/context_snapshot.py read snapshot-20261221-101500.md

# Bersihkan, simpan N terbaru
python3 scripts/context_snapshot.py prune --keep 10
```

Lokasi data: `data/` di dalam folder skill ini; file dinamai `snapshot-YYYYMMDD-HHMMSS.md`.
Skrip tidak mengenal `--help` — memanggil subcommand tak dikenal akan menghasilkan JSON error dan exit 1.

## Skema isi snapshot (checklist verifikasi)

- □ Setiap file yang dimodifikasi: path absolut, sifat perubahan, alasan.
- □ Setiap bug yang diperbaiki: gejala, root cause, solusi, file.
- □ Setiap keputusan: apa, mengapa, alternatif yang ditolak.
- □ Setiap tugas pending: deskripsi, prioritas, dependensi.
- □ Setiap pola/konvensi: aturan, alasan, contoh.
- □ Tidak ada info antarbagian yang saling bertentangan.
- □ Referensi silang konsisten (angka yang sama muncul di semua tempat).
- □ Semua path lengkap (absolut, bukan relatif).

## Jebakan

- `save` **tidak** mengisi isi snapshot; ia hanya membuat header. Kalau berhenti di sini, snapshot kosong.
- Nama file divalidasi regex `^snapshot-\d{8}-\d{6}\.md$`; nama lain ditolak.
- Folder `data/` tidak boleh symlink; snapshot harus file regular (bukan symlink), dibaca dengan `O_NOFOLLOW`.
- Mode direktori dibuat `0700`; jangan memindahkan snapshot ke folder berbagi.
- CLI tidak punya `--help`; subcommand valid: `save`, `list`, `latest`, `read`, `prune`.
- `prune` default menyimpan 10 terbaru; jangan buat `--keep 0`.
- Jangan menganggap ini pengganti `context-agent`: guardian untuk sebelum kompaksi, agent untuk setelah sesi.

## Rujukan

- references/asli.md
- references/extraction-protocol.md
- references/verification-checklist.md
- scripts/context_snapshot.py

## Verifikasi

- `save` mengembalikan JSON `{"status":"ok","action":"snapshot_created","path":...}` dan file benar-benar ada.
- `list` 2× stabil; `latest` menunjuk file yang baru dibuat.
- Tambahkan isi ekstraksi, lalu `read` dan cocokkan dengan checklist — tidak ada bagian kosong.
- Uji nama file salah (`read ../x.md`): harus ditolak, bukan membaca file lain.

## Sumber

- https://platform.claude.com/docs/en/build-with-claude/context-windows — perilaku jendela context dan kompaksi.
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices — struktur skill dan instruksi yang dapat diuji.
- https://agentskills.io/ — spesifikasi ekosistem Agent Skills.
