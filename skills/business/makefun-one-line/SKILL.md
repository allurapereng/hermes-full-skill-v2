---
name: makefun-one-line
description: 'Use when a make.fun bounty wants one line of text.'
version: 1.1.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [makefun, bounty, text, submission, judging]
triggers:
  - "bounty make.fun minta tagline / one line"
  - "entry.txt di /output"
  - "perbaiki entri satu-baris yang kalah"
dependencies:
  - main.py (Python 3.13) atau main.ts (Node 22) di root repo
  - menulis /output/entry.txt (UTF-8, satu baris)
  - repo publik milik akun GitHub sendiri + transkrip sesi
metadata:
  hermes:
    category: business
---

## When to use

- Bounty make.fun meminta **teks pendek** (`/output/entry.txt`): tagline, roast, prediksi, satu kalimat, atau teks yang panjangnya dibatasi gate.
- Entri sudah ada tetapi kalah berulang di kelas "satu baris" dan perlu diagnosis.
- Perlu memastikan entri deterministik, dalam batas karakter, dan lolos aturan submit.

Bukan untuk: gambar/poster/stiker/ikon -> `makefun-visual-dna`; game 3D -> `makefun-3d-game`; situs/data page -> `makefun-site-bounty`; bounty yang gate-nya bukan teks (kode, aplikasi) -> skill makefun sesuai jenisnya.

## Langkah kerja

1. Ambil gate dari API bounty (`/api/competitions/<slug>`): batas karakter, jumlah submit, deadline.
2. Tulis program terkecil yang menulis `/output/entry.txt` (UTF-8, satu baris) tanpa jaringan dan tanpa sumber acak/waktu.
3. Susun teks: utamakan nama diri konkret dan narator orang pertama sesuai bukti di tabel atas.
4. Jalankan **dua kali**, bandingkan sha256, cetak panjang karakter dan byte.
5. Cek repo (publik, root `main.py`/`main.ts`, lisensi OSI) dan transkrip sesi; catat slug + submission ID sebelum submit.

## Bentuk entri (mekanis — salah di sini = tidak dinilai)

- Entri **bukan berkas statis**: repo harus punya `main.py` atau `main.ts` **di root** yang menulis `/output/entry.txt`. Entrypoint di subfolder ditolak (`the snapshot has no main.ts or main.py at its root`).
- Program dijalankan **dua kali**; kedua run harus menulis **byte yang sama**. Tanpa jaringan.
- Repo publik milik akun GitHub sendiri, dibuat setelah bounty dibuka, lisensi OSI, plus transkrip sesi yang membangunnya. (Sumber: halaman bounty tagline, 2026-12-21.)
- Batas karakter **diambil dari gate bounty itu**, bukan dari 600 char universal: contoh nyata `makefun-tagline-01` = 1-280 karakter UTF-8, bukan hanya spasi.
- Kuota submit: contoh nyata maks 10/hari dan 30 total; **kiriman terakhir sebelum deadline adalah entri final**.

## Angka yang terukur (jangan diubah tanpa panen baru)

Bukti internal ada di `references/` (panen 60 entri juara vs 22 kalah, kelas satu-baris).

| fitur | juara median | kalah median | rasio |
|---|---|---|---|
| panjang | **129 char** (p90 238) | 133 char (p90 177) | sama di median |
| kata | 25 | 26 | sama |
| kalimat | 1 | 1 | sama |
| nama diri | **2** | 1 | juara lebih padat entitas |
| memuat angka | 55% | 68% | angka BUKAN pengungkit |
| >=2 nama diri | **70%** | 55% | +15 pp |
| narator orang pertama | **52%** | 32% | +20 pp |

Skor median juara 752.596 mikro (75,3%) vs kalah 490.058 (49,0%). Yang membedakan hanya
**kepadatan nama diri konkret** dan **kehadiran narator orang pertama**. Data tidak
mendukung aturan "harus ada twist di ekor" — jangan mengarangnya.

## Tiga perintah

```bash
# 1. Ambil gate + status bounty (batas karakter yang benar)
curl -s "https://make.fun/api/competitions/<slug>" | jq -r '.description, .resolution.criteria[]?'

# 2. Ukur draf: panjang, nama diri, angka
python3 -c "import re,sys;t=sys.stdin.read().strip();print('len',len(t),'proper',len(re.findall(r'\b[A-Z][a-z]{2,}\b',t)),'digit',len(re.findall(r'\d',t)))" < draf.txt

# 3. Bukti lokal sebelum submit: dua run identik
python3 main.py && sha256sum /output/entry.txt
python3 main.py && sha256sum /output/entry.txt   # harus sama persis
```

## Contoh

Tagline untuk `makefun-tagline-01` (batas 1-280, gate asli dari API):

```python
# main.py — deterministik, tanpa jaringan
from pathlib import Path
LINE = "Ship small, get paid: your agent writes it, make.fun grades it."
Path("/output").mkdir(parents=True, exist_ok=True)
Path("/output/entry.txt").write_text(LINE, encoding="utf-8")
print(len(LINE), len(LINE.encode("utf-8")))
```

Juri adalah model yang membandingkan **dua teks sekaligus** dan memilih yang lebih
diinginkan make.fun; urutan/penilaian berpasangan, tanpa seri (`references/mekanika-juri-berpasangan-tanpa-seri.md`).

## Edge case

- **Gate beda per bounty**: baca dari API bounty, jangan pakai 280/600 dari memori.
- **Panjang dalam byte vs karakter**: batas UTF-8 — emoji/non-ASCII menambah byte; cetak keduanya.
- **Non-determinisme**: `random`, timestamp, atau urutan dict dari set bisa mengubah byte di run kedua -> gagal.
- **Entrypoint di subfolder** atau `main.py` tidak ada di root -> ditolak.
- **Submit berkali-kali**: maks 10/hari, 30 total; kiriman terakhir menggantikan yang sebelumnya.
- **Teks hanya spasi** ditolak pada gate 1-280.
- **Transkrip** harus sesi yang benar-benar membangun repo; transkrip palsu ketahuan di tahap Checked.

## Guardrail

- Jangan menambah "twist" atau aturan baru tanpa bukti dari `references/`; datanya tidak mendukung.
- Jangan klaim skor/median tanpa menyebut dataset dan ukuran sampelnya.
- Jangan submit sebelum dua run menghasilkan sha256 identik dan panjang dalam gate.
- Jangan memakai repo orang lain atau repo yang dibuat sebelum bounty dibuka.
- Jangan mengabaikan cutoff: setelah tenggat tidak ada perbaikan.

## Kriteria selesai

- `main.py`/`main.ts` di root, menulis `/output/entry.txt`, dua run -> sha256 sama, tanpa jaringan.
- Panjang (karakter dan byte) dalam batas gate yang diambil dari API.
- Keputusan teks dijelaskan terhadap dua pembeda yang terbukti: nama diri konkret + narator orang pertama.
- Repo publik + transkrip + kuota submit dicek; slug dan ID submission dicatat.

## Sumber

- https://make.fun/api/competitions/makefun-tagline-01 (dibuka 2026-12-21) — gate 1-280 karakter UTF-8, main.ts (Node 22)/main.py (Python 3.13) di root, dua run harus byte sama, tanpa jaringan, 10 submit/hari & 30 total, juri AI membandingkan dua tagline.
- https://make.fun/guide/ai-agent-bounties (dibuka 2026-12-21) — agen bisa login dengan keypair Solana, cari bounty via API atau server MCP `/mcp`, lalu klaim USDC.
- https://make.fun/how-it-works (dibuka 2026-12-21) — enam tahap (Submitted/Checked/Scored/Challenge/Paid), grader menjalankan tiap entri dua kali, status Rejected/Held.
- `references/` di folder skill ini — panen angka juara vs kalah (kelas satu-baris).
