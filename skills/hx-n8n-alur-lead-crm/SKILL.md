---
name: hx-n8n-alur-lead-crm
description: 'Use when bangun alur lead scraping ke CRM di n8n.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: automation
tags: [n8n, automation, lead, crm, webhook, docker]
triggers: [templat n8n lead ke CRM, n8n execute lokal, impor JSON workflow, webhook trigger n8n]
dependencies: [docker, python3, curl, sqlite3]
metadata:
  hermes:
    category: automation
    sumber_utama: https://n8n.io/workflows
    mode: M4
    tags: [n8n, automation, lead, crm, webhook, docker]
    related_skills: [hx-dork-mesin-banyak]
---

# Template n8n → alur lead → CRM, dijalankan lokal

Templat n8n di situs publik tidak bisa langsung "run": semua node sumber (Apify, Google Sheets, OpenAI)
butuh kredensial. Trik yang dipakai di sini: **unduh JSON templat, potong jadi rantai minimal
(ambil → pecah → normalisasi → kirim), lalu ganti ujung-ujungnya dengan stub lokal**. Hasilnya alur
yang benar-benar dieksekusi `n8n execute`, bukan tangkapan layar.

Sifat: lokal (docker + dua server stub 127.0.0.1), tanpa kunci API. Rate limit: 1 eksekusi per batch,
`batchSize 2` di node kirim supaya CRM tidak dibanjiri.

## When to use

- Butuh alur lead scraping → CRM dan ingin menguji logika mapping/dedup sebelum menyentuh kredensial asli.
- Punya templat n8n (link `/workflows/<id>-<slug>`) dan perlu tahu bentuk JSON + node-nya.
- Perlu membuktikan ke klien bahwa alur berhenti aman saat sumber kosong (fail-closed), bukan menulis baris palsu.

Bukan untuk: menjalankan node komunitas berat (LangChain agent) atau orkestrasi produksi.

## Prasyarat

- Docker 24+ dan image `docker.n8n.io/n8nio/n8n` (unduh sekali: `docker pull docker.n8n.io/n8nio/n8n:latest`).
- Port bebas: 8841 (sumber), 8842 (CRM), folder lab `~/.hermes/labs/n8n-lead-crm`.
- `curl`, `python3` untuk stub dan pemeriksaan.

## Prosedur

1. Ambil templat target dan periksa node-nya sebelum percaya (id dari URL):
```bash
curl -s "https://api.n8n.io/api/templates/workflows/10640" -H 'User-Agent: Mozilla/5.0' \
 | python3 -c "import json,sys;w=json.load(sys.stdin)['workflow']['workflow'];print(len(w['nodes']));print([n['type'] for n in w['nodes']])"
```
JSON runnable ada di `.workflow.workflow`; `.nodes` di tingkat atas hanya katalog node.
2. Siapkan lab: dua stub (sumber & CRM) — lihat `references/lab-lead-crm.md`, jalankan di latar:
```bash
mkdir -p ~/.hermes/labs/n8n-lead-crm && cd ~/.hermes/labs/n8n-lead-crm
python3 mock_source.py 8841 & python3 crm.py 8842 &
curl -s "http://127.0.0.1:8841/places?q=cimahi" ; curl -s http://127.0.0.1:8842/leads
```
3. Tulis `wf.json` rantai minimal: Manual Trigger → HTTP GET sumber → Code (pecah `items`) → Set
(nama/telepon/kota/sumber) → HTTP POST CRM (`batching.batchSize 2`).
4. **Ekspresi wajib berawalan `=`** di JSON impor; tanpa itu n8n memasukkan string mentah `{{ ... }}`:
```json
"url": "=http://127.0.0.1:8841/places?q={{ $env.LEAD_Q || 'cimahi' }}"
```
5. Impor lalu jalankan per id (di n8n ≥2 `--file` sudah tidak didukung):
```bash
docker run --rm --network host -v "$PWD":/data -w /data -e N8N_USER_FOLDER=/data/.nf \
  docker.n8n.io/n8nio/n8n:latest import:workflow --input=/data/wf.json
docker run --rm --network host -v "$PWD":/data -w /data -e N8N_USER_FOLDER=/data/.nf \
  -e N8N_BLOCK_ENV_ACCESS_IN_NODE=false -e LEAD_Q=cimahi \
  docker.n8n.io/n8nio/n8n:latest execute --id <ID>
```
6. Verifikasi hasil di sisi penerima, bukan di log n8n: `curl -s http://127.0.0.1:8842/leads`.
7. Bersihkan: matikan stub (`kill %1 %2`), pertahankan `crm.sqlite` sebagai bukti.

## Kriteria bukti

- `"status": "success"` **dan** `"lastNodeExecuted": "Kirim ke CRM"`.
- Baris CRM bertambah persis sebanyak item sumber (2 untuk `q=cimahi`), field terisi (bukan `{{ $json.x }}`).
- Run ulang tidak menambah baris (unique phone → 200 `duplikat`).
- Sumber kosong → eksekusi error "sumber kosong", jumlah baris tidak berubah.

## Jebakan

- `--file` dihapus di n8n 2.x: impor dulu, `execute --id`.
- Sejak n8n 2.0 status workflow jadi publish/unpublish (`publish:workflow`/`unpublish:workflow`), bukan toggle active/inactive; Server CLI (akses DB) bisa melakukannya walau n8n mati. ID ada di `sqlite3 .nf/.n8n/database.sqlite "select id from workflow_entity"`.
- `$env` ditolak default (`ExpressionError: access to env vars denied`) → jalankan dengan `-e N8N_BLOCK_ENV_ACCESS_IN_NODE=false`.
- `N8N_USER_FOLDER=/x` tetap membuat subfolder `/x/.n8n`; jangan bingung mencari database.
- Tanpa `--network host`, `127.0.0.1` di dalam kontainer bukan host.
- Node Set dengan nilai tanpa `=` menyimpan literal; gejalanya kolom CRM berisi `{{ $json.name }}`.
- `splitOut` gagal senyap (0 item) bila bentuk respons `{items:[...]}`; pakai Code node yang memvalidasi dan melempar error.

## Verifikasi

1. Positif: `LEAD_Q=cimahi` → success, CRM `count` naik 0 → 2, nama/kota benar.
2. Kontrol negatif: `LEAD_Q=tidakada` → error "sumber kosong", CRM `count` tetap 2.
3. Idempoten: ulangi langkah 1 → success, `count` tetap 2 (log CRM `POST 200`, bukan `201`).
4. Jalankan dua kali berturut-turut; kalau hasil berbeda, cek dulu stub masih hidup (`ss -ltn | grep 884`).

Keluaran asli: `verification.md`.

## Rujukan

- https://n8n.io/workflows (katalog; templat dipakai: `/workflows/10640-scrape-google-maps-business-leads-with-apify-gpt-4-email-extraction/`)
- https://api.n8n.io/api/templates/workflows/10640 (JSON runnable; fetch terpisah dari URL verbatim di atas)
- https://docs.n8n.io/hosting/configuration/environment-variables/ (variabel env, termasuk blokir `$env`)
- Lab & stub: `references/lab-lead-crm.md` · pencarian templat: `references/dorks.md`

## Sumber diperiksa

- `https://docs.n8n.io/deploy/host-n8n/configure-n8n/use-the-command-line` — Server CLI pakai akses database langsung dan banyak perintah jalan walau n8n mati; n8n CLI lewat API key; sejak n8n 2.0 toggle active/inactive diganti `publish:workflow`/`unpublish:workflow` (dibuka 2026-12-21).
- `https://docs.n8n.io/integrations/core-nodes/n8n-nodes-base.webhook` — Webhook adalah trigger node dan bisa membalas data hasil workflow; node version 2.3 default, v2 punya breaking change pada `Response Code` di Options (dibuka 2026-12-21).
