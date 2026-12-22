---
name: here-now
description: "Use when publishing a site or storing files on here.now."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: productivity
tags: [hosting, static-site, publish, agent-files, here-now]
triggers:
  - "publish this to the web"
  - "deploy to here.now"
  - "store this file in a Drive"
dependencies: [curl, jq, file]
---

# here.now — publish sites and private Drives

here.now adalah hosting instan untuk agen: satu folder jadi URL hidup di `{slug}.here.now`.
Tidak ada akun untuk situs anonim (kedaluwarsa 24 jam); API key memberi situs permanen,
batas lebih tinggi, dan Workspaces (`{label}.{workspace}.here.now`). Ada dua prinsip:
**Sites** (file statis publik) dan **Drives** (berkas privat di folder cloud).

## When to use

- User minta "publish ini jadi link" untuk HTML/folder/dokumen dan tidak ada hosting lain.
- Menyimpan berkas kerja privat agen di Drive supaya bisa diambil sesi berikutnya.
- Memperbarui situs anonim yang sudah ada (butuh `claimToken`).
- Menerbitkan beberapa situs dalam satu Workspace tim.

Bukan untuk: aplikasi dinamis dengan backend/database (pakai VPS), atau berbagi folder ke
banyak orang dengan izin baca/tulis. Jangan publish repo/folder yang memuat `.env`,
`~/.herenow/credentials`, atau `.herenow/state.json` — sekalipun layanan memblokir `.git`
dan `.env`, salin dulu hanya file yang boleh publik.

## Langkah kerja

1. Tentukan mode: **Site** (direktori dengan `index.html`) atau **Drive** (repo berkas privat).
2. Publish dengan skrip: `publish.sh` menerima file/dir, `--slug`, `--client hermes`.
   Skrip mencetak JSON; ambil `url`, `claimToken`, `upload.uploads[]`.
3. Verifikasi hasil: `curl -sI <url>` harus 200 dan `curl -s <url> | head` harus memuat
   konten yang baru ditulis (bukan halaman lama / cache). Ulang sekali untuk memastikan stabil.
4. Anonim itu 24 jam. Kalau situs perlu hidup, minta email user, kirim kode sekali pakai,
   verifikasi, lalu simpan API key (jangan di chat) ke `~/.herenow/credentials` mode 600.
5. Situs anonim di-update dengan `--claim-token` dari `.herenow/state.json`; tanpa itu create
   baru dengan slug lain.
6. Drive: pakai `scripts/drive.sh` untuk unggah/daftar/ambil berkas privat.
7. Laporkan URL + status (anonim/permanen) + waktu kedaluwarsa.

## Contoh

```bash
PUBLISH="${HERMES_SKILL_DIR}/scripts/publish.sh"
bash "$PUBLISH" ./site --slug laporan-q4 --client hermes

# cek langsung isinya
curl -sS -o /dev/null -w '%{http_code}\n' https://laporan-q4.here.now/
curl -sS https://laporan-q4.here.now/ | head -5

# minta kode login (API key) — kirim kode ke user, jangan disimpan di log
curl -sS https://here.now/api/auth/agent/request-code \
  -H 'content-type: application/json' -d '{"email":"user@example.com"}'

# simpan key setelah verifikasi
mkdir -p ~/.herenow && printf '%s' "$KEY" > ~/.herenow/credentials && chmod 600 ~/.herenow/credentials
```

## Edge case

- **401/403**: key tidak ada/salah. Akun ditentukan oleh email — email baru = akun kosong baru,
  bukan menempel ke akun lama. Pindah email: `POST /api/v1/me/email-change` lalu confirm kode.
- **Situs anonim hilang** setelah 24 jam: publish ulang, lalu klaim dengan key.
- **Upload gagal di tengah**: panggil publish ulang (idempoten per slug); jangan menempel URL
  upload lama.
- **`spaMode` aktif**: `404.html` tidak dipakai; rute ditangani SPA.
- **Ukuran besar**: pecah per file; jangan publish video mentah ke situs anonim.
- **Custom domain**: butuh API key + DNS; jangan ubah DNS tanpa konfirmasi user.

## Guardrail

- Jangan pernah men-commit `~/.herenow/credentials`, `.herenow/state.json`, atau `.env`.
- Jangan kirim `--api-key` di baris perintah interaktif (tercatat di shell history); pakai file.
- Jangan menimpa slug milik orang lain atau menebak slug yang sudah terpakai.
- Jangan minta user menjalankan perintah penyimpanan key — lakukan sendiri setelah key diterima.

## Kriteria selesai

- [ ] URL merespons 200 dan isinya sudah dicek, bukan hanya "script sukses".
- [ ] Status situs jelas (anonim + kedaluwarsa, atau permanen dengan key tersimpan 600).
- [ ] Tidak ada kredensial/berkas rahasia yang ikut terunggah.
- [ ] URL dan status dilaporkan ke user.

## Sumber

- https://here.now/docs — publish API (`POST /api/v1/publish`), upload PUT, anonim 24 jam, API key, Workspaces, Stripe Projects.
- https://here.now/llms-full.txt — aturan `.git`/`.env` tidak pernah disajikan, `404.html`, `spaMode`, email-change flow.
- https://github.com/heredotnow/skill — skill resmi dan opsi instalasi.

## Referensi

- `references/create-a-site.md`, `references/publish-sh-options.md`, `references/use-a-drive.md`, `references/what-to-tell-the-user.md`
- `scripts/publish.sh`, `scripts/drive.sh`
