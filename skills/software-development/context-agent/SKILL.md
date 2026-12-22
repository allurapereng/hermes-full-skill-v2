---
name: context-agent
description: "Use when a session summary must persist across sessions."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [context, session, handoff, jsonl, sqlite, continuity]
triggers:
  - "menyimpan konteks sesi agar sesi berikutnya bisa melanjutkan"
  - "membuat briefing dari session-NNN.md dan ACTIVE_CONTEXT.md"
  - "mencari keputusan atau tugas lama di riwayat sesi (FTS5)"
  - "mengarsipkan sesi lama sebelum konteks menumpuk"
metadata:
  hermes:
    category: software-development
---
# Context agent

## When to Use

- Quando o usuario mencionar "salvar contexto", "salva o contexto", "resumo sessao", "briefing sessao", "proxima sessao" atau "continuidade sessao".
- Butuh merangkum sesi JSONL (Claude Code) menjadi `session-NNN.md` lalu memperbarui `ACTIVE_CONTEXT.md` (maks 150 baris) untuk sesi berikutnya.
- Ingin mencari kembali keputusan/tugas/berkas yang pernah disentuh lintas sesi (`search`, FTS5).
- Mau mengarsipkan atau memadatkan sesi lama (`archive`, `maintain`) sebelum data membengkak.

- Bukan untuk: memori jangka panjang lintas proyek milik Hermes (pakai `honcho`/memori profil), ringkasan rapat tunggal (pakai `meeting-notes`), atau transkripsi audio (pakai `audio-transcriber`).

## Alur kerja

1. Tentukan lokasi data: default `data/` di folder skill (dibuat oleh `init`), berisi `sessions/`, `archive/`, `ACTIVE_CONTEXT.md`, `PROJECT_REGISTRY.md`, `context.db`.
2. Inisialisasi sekali: `python3 scripts/context_manager.py init` (membuat struktur + skema SQLite FTS5).
3. Arahkan ke satu berkas JSONL yang memang diizinkan: `save --session "/caminho/sessao.jsonl"`. Parser membaca pesan, tool call, dan hasilnya.
4. Tulis ringkasan terstruktur: Tópicos, Decisões, Tarefas concluídas/pendentes, Arquivos modificados, Descobertas, Erros resolvidos. Simpan sebagai `sessions/session-NNN.md`.
5. Perbarui `ACTIVE_CONTEXT.md` dan `PROJECT_REGISTRY.md` (status proyek, sesi terakhir, next action).
6. Saat sesi baru dibuka: `load` atau `briefing` untuk memuat konteks; `search "kata kunci"` untuk mencari riwayat.
7. Rawat berkala: `status`, lalu `archive`/`maintain` setelah ada backup. Jangan jalankan `archive`/`maintain` tanpa persetujuan eksplisit.

## Perintah nyata

```sh
python3 scripts/context_manager.py init
python3 scripts/context_manager.py save --session "/caminho/sessao-autorizada.jsonl"
python3 scripts/context_manager.py status
python3 scripts/context_manager.py search "decisao cache"
python3 scripts/context_manager.py briefing
python3 scripts/context_manager.py archive
python3 scripts/context_manager.py maintain
```

```sh
# cek hasil tanpa membuka seluruh berkas
ls -la data/sessions data/archive
sed -n '1,40p' data/ACTIVE_CONTEXT.md
sqlite3 data/context.db "SELECT count(*) FROM sessions;" 2>/dev/null || true
```

## Jebakan

- `init`, `save`, `archive`, `maintain` menulis ke disk dan bisa memindahkan/menghapus ringkasan lama: konfirmasi path dulu, backup sebelum `archive`/`maintain`.
- Parser hanya membaca JSONL yang diberikan; jangan mengarang isi sesi yang tidak ada di berkas.
- `ACTIVE_CONTEXT.md` dibatasi ~150 baris — ringkas, bukan salin seluruh session.
- Path `data/` relatif terhadap tempat skrip dijalankan bila `config.py` tidak diubah; jalankan dari folder skill atau set path eksplisit.
- Ringkasan harus memisahkan keputusan dari diskusi; tugas tanpa pemilik ditandai, bukan diisi nama karangan.
- Data sesi bisa memuat rahasia (token, isi pelanggan): redaksi sebelum menyimpan atau membagikan.

## Verifikasi

- `python3 scripts/context_manager.py status` keluar exit 0 dan menampilkan jumlah sesi/proyek nyata.
- `save` pada satu JSONL contoh menghasilkan `sessions/session-NNN.md` baru yang bisa dibaca; jalankan 2× dan pastikan tidak ada duplikasi tak terkendali.
- `search` mengembalikan hit untuk kata yang ada di ringkasan dan kosong untuk kata yang tidak ada.
- Periksa `ACTIVE_CONTEXT.md` tetap di bawah batas baris setelah `save`.

## Rujukan

- references/context-format.md
- references/compression-rules.md
- references/asli.md
- scripts/context_manager.py, scripts/session_parser.py, scripts/active_context.py, scripts/search.py
- scripts/compressor.py, scripts/project_registry.py, scripts/context_loader.py, scripts/config.py, scripts/models.py

## Sumber

- https://github.com/sickn33/antigravity-awesome-skills/tree/main/skills/context-agent
- https://github.com/sickn33/antigravity-awesome-skills/blob/main/skills/context-agent/references/context-format.md
- https://github.com/sickn33/antigravity-awesome-skills/blob/main/skills/context-agent/references/compression-rules.md
