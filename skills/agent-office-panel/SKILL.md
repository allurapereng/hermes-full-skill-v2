---
name: agent-office-panel
description: "Use when building a multi-division agent office panel."
version: 1.2.0
author: Hermes Agent
license: MIT
category: software-development
tags:
  - panel
  - divisi
  - sub-agent
  - office
  - dashboard
  - observability
triggers:
  - "panel kantor multi-divisi"
  - "tambah divisi panel"
  - "sub-agent paralel panel"
  - "dashboard agen visual"
dependencies:
  - python3
  - curl
  - node
  - pm2
metadata:
  hermes:
    tags:
      - panel
      - divisi
      - sub-agent
      - office
      - dashboard
      - observability
    related_skills:
      - pm2-bot-ecosystem
      - live-web-dashboard
      - agent-office-panel
---

# Agent Office Panel — registry divisi, sub-agent paralel, denah 3D

## When to use

- Operator minta "panel kantor" berisi divisi (GOV/CMD/RND/…), tiap divisi punya job desk dan staf
- Panel kantor sudah ada tapi divisi baru tidak muncul, atau ruangan tampil merah padahal sistem sehat
- Perlu mengubah perilaku panel (tambah divisi, tambah rute, tambah sub-agent) tanpa merusak yang lama

- Bukan untuk: dashboard monitoring bot biasa (`live-web-dashboard`) atau bot proses PM2 semata (`pm2-bot-ecosystem`); ini panel kantor berisi divisi + sub-agent.

## Sumber & pola panel

- **Denah hidup sebagai visualisasi.** Agentorium (MIT) menampilkan tiap agen sebagai karakter 2D:
  punya kerja → ke meja, idle → sofa/kopi; pesan antar agen terbang sebagai amplop. Event dikirim
  lewat HTTP dari SDK kecil; mendukung LangGraph, CrewAI, AutoGen, OpenAI/Claude Agent SDK, atau loop
  Python biasa. Pola yang bisa ditiru: event `status/kerja/selesai` yang ringan, bukan polling log.
- **Observability lokal-first.** agent-dashboard: apa yang jalan, gagal dan kenapa, antrean, plus
  konsol multi-terminal. Pelajarannya: panel kantor harus menjawab "apa yang gagal dan kenapa",
  bukan hanya menghitung proses.
- **Trace berjenjang.** AgentLens membungkus fungsi agen dengan `@traced`; tiap LLM call, tool,
  handoff, retry jadi span; dashboard menampilkan Gantt timeline + call tree. Untuk panel kantor,
  struktur `divisi → sub → span` adalah heading alami; angka agregat harus bisa ditelusuri ke span.

## Pitfall yang memang memakan waktu

- **Log agent 0 byte saat job berjalan** — stdout `Popen` di-buffer sampai proses menutup, jadi `RINGKASAN.json`
  dan log baru terisi di akhir. Itu bukan macet; jangan bunuh job atau menyimpulkan gagal. Kalau butuh progres
  hidup, tulis penanda per agent ke berkas status, jangan mengandalkan ukuran log.
- **`pm2` "not found" padahal `/usr/local/bin/pm2` ada** — symlink menunjuk node yang tidak ada di PATH shell
  non-login. Panggil biner aslinya: `/root/.hermes/tools/node-*/bin/pm2` (atau `bash -lc 'pm2 …'`).
- **Agent dijalankan dengan cwd `/root`** — beberapa tool menulis relatif ke cwd; beri `cwd="/root"` eksplisit
  dan minta setiap agent menulis hasil ke path absolut, supaya keluaran tidak berserak di folder lain.

## Divisi kapabilitas alat (bukan hanya proses)

Divisi kantor tidak harus memantau daemon PM2. Tiga yang berfungsi: **W3C** (kontrak on-chain + foundry/slither +
dompet), **IMG** (studio gambar Wiro Seedream), **BRN** (otak multi-model River AI). Pola fieldnya:

```
pm2=[]                        sering kosong — divisi ini alat, bukan proses
pantau=["<berkas kunci>"]     mis. setelan.json, data dompet, ai3.py, folder pustaka gambar
tautan=[("LABEL", "/panel")]  satu-dua tombol ke panel terkait (boleh kosong)
output="<satu baris: apa yang dihasilkan divisi ini>"
```

Kode divisi baru tetap WAJIB masuk `KODE_SAH`, lalu hitung `len(divisi)` dari `/api/kantor` setelah restart —
angka itu yang dilaporkan ke operator, bukan status PM2.

## Sub-agent paralel (bukan hiasan)

- Satu divisi 3–5 sub bernama pekerjaan spesifik; total ≥40 sub. Status per sub: `antre → kerja → selesai|gagal`.
- Eksekusi lewat `ThreadPoolExecutor(max_workers=8)`; satu sub gagal tidak menghentikan yang lain.
- Sub hanya menjalankan pekerjaan yang bisa dibuktikan (hitung berkas, cek proses PM2, cek endpoint lokal,
  hitung baris state JSON, ringkas berkas terakhir). **Kalau data tidak ada, tulis `tidak ada data`** — jangan
  mengarang angka supaya progres terlihat bergerak.
- Bukti yang dilaporkan: `total`, `selesai_n`, `gagal_n`, `detik`, `detik_serial`. Angka nyata dari uji 39 sub:
  0,51 dtk paralel vs 2,804 dtk serial (≈5,5×).
- Respons GET berbentuk `{ok, job:{...}}` — membaca `d['sub']` di level atas mengembalikan kosong dan membuat
  polling tampak "tidak ada yang jalan" padahal job sudah selesai.

## Perintah

```bash
# hitung divisi dari API (bukan dari grep)
curl -s http://127.0.0.1:8116/api/kantor | python3 -c "import json,sys;d=json.load(sys.stdin);print(len(d['divisi']),[x['kode'] for x in d['divisi']])"

# uji paralel lintas divisi
curl -s -X POST http://127.0.0.1:8116/api/kantor/jalan -H 'content-type: application/json' \
  -d '{"perintah":"uji","divisi":["ANL","CMD","RND","INT","LOG","SEC"],"sub_per_divisi":3}'

# rute per divisi
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/kantor/trd
```

## Rujukan lanjutan

- `references/pitfalls-gejala-sebab-obat.md`
- `references/kantor-hermes3d-agent-profil-hermes-bukan-di.md`
- `references/peta-3d-punya-daftar-ruangan-sendiri-bukan-t.md`
- `references/profil-sebagai-pekerja-nyata-bukan-agent-hia.md`
- `references/peta-otak-per-peran-model-per-sub-agent.md`
- `references/aturan-tampilan-yang-diminta-operator.md`
- `references/prosedur-menambah-divisi-urutan-wajib.md`
- `references/arsitektur-yang-sudah-terbukti.md`

## Sumber

- `https://github.com/bilkamal/agentorium` — visualisasi 2D office via event HTTP; agen jadi karakter; dukungan LangGraph/CrewAI/AutoGen (dibuka 2026-12-21).
- `https://github.com/brunokktro/agent-dashboard` — observability lokal-first: apa yang jalan/gagal/kenapa, antrean, konsol multi-terminal (dibuka 2026-12-21).
- `https://github.com/RitikPatill/agent-lens` — `@traced` span untuk LLM call/tool/handoff/retry; Gantt timeline + call tree (dibuka 2026-12-21).

## Verifikasi

- `curl -s http://127.0.0.1:8116/api/kantor | python3 -c "..."` menghitung `len(d['divisi'])` sebelum dan sesudah tambah divisi.
- Uji paralel lintas divisi dan bandingkan `detik` vs `detik_serial`; pastikan respons berbentuk `{ok, job:{...}}`.
- Kontrol negatif: sub yang datanya tidak ada harus melaporkan `tidak ada data`, bukan angka karangan.
