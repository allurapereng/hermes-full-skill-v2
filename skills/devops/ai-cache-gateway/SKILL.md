---
name: ai-cache-gateway
description: 'Use when panggilan AI berulang perlu cache lokal.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [devops, cache, gateway, venice, river]
triggers:
  - ai-gateway
  - x-cache-bust
  - hits_near
  - gateway.qa
dependencies:
  - python>=3.10
  - fastapi
  - uvicorn
metadata:
  hermes:
    category: devops
---

# AI Cache Gateway — Venice + River, hit = 0 credit

Gateway FastAPI lokal di `127.0.0.1:8787` (unit `ai-gateway`) yang menyimpan jawaban chat dan media
ke cache: panggilan identik tidak lagi memakai credit upstream. Kode produksi:
`/root/.hermes/gateway/gateway.py`; salinan uji: `/root/.hermes/gateway.qa`.

## When to use

- Agent mengulang prompt/konteks sama dan tagihan AI naik.
- Butuh cache chat (JSON/SSE) dan media (gambar/audio/video) di VPS, port lokal saja.
- Ingin mengubah gateway (kunci cache, eviction, rute) dan wajib menguji tanpa membakar credit.
- `/stats` perlu dibaca untuk memeriksa hit/miss, `hits_near`, atau pemakaian media.

Bukan untuk: caching di sisi provider (prompt caching OpenAI/Venice — berbeda lapisan), proxy
umum tanpa cache, atau membypass rate limit. Bukan juga tempat menyimpan API key; kunci ada di
`.env` 600 dan `/root/.secrets/gateway.token`.

## Langkah kerja

1. Pastikan gateway hidup: `systemctl status ai-gateway` dan `curl /stats` dengan token.
2. Ubah kode hanya di salinan `gateway.qa`; jalankan mock 9911/9912 dan gateway 8788.
3. Jalankan `tests/run_tests.py`; target 35/35 PASS tanpa credit.
4. Baru deploy ke produksi, lalu uji miss→hit dengan satu prompt dan satu media.
5. Catat perubahan perilaku di laporan (hit rate, `hits_near`, ukuran `cache.db`).

## Cache near-hit (k2) — untuk prompt yang hanya beda tanggal

`gateway.py` menyimpan **dua** kunci per entri: `k` (exact, canonical) dan `k2` (sekunder).
`canonical2()` membuang tanggal/jam/uuid/epoch dari isi pesan lalu hash ulang; layak hanya bila
tanpa `tools`/`tool_choice`/`response_format`, `temperature` <= 0.5, dan <= 4 pesan.
Alur lookup: exact `k` → `lookup2(k2)` → baru miss. Alasan: system prompt Hermes memuat tanggal
sehingga tiap hari kunci exact berubah dan hit_rate tertahan di 2,7%.
Bukti: system "Tanggal hari ini 2026-12-20" → miss, lalu "2026-12-21" (pesan sama) → `x-gateway: hit`.
Counter terlihat di `/stats`: `hits_near`.

## Harness QA: supaya 35/35

`tests/run_tests.py` membaca env sendiri, bukan `.env.qa` otomatis:

```bash
cd /root/.hermes/gateway.qa
qa_token=$(grep '^GATEWAY_TOKEN' .env.qa | cut -d= -f2)
QA_TOKEN=$qa_token QA_DB=$(grep '^GATEWAY_DB' .env.qa | cut -d= -f2) \
QA_MEDIA=$(grep '^GATEWAY_MEDIA_DIR' .env.qa | cut -d= -f2) QA_UP_KEYCHECK=$qa_token \
venv/bin/python tests/run_tests.py
```

Dua mock wajib hidup: port 9911 (`MOCK_LABEL=venice`) dan **9912** (`MOCK_LABEL=river`); tanpa 9912
tes river `Connection refused`. `QA_MEDIA` harus `GATEWAY_MEDIA_DIR` (bukan nama variabel lain),
kalau salah T34 path-traversal gagal palsu.

## Quick Reference

```bash
systemctl status ai-gateway
curl -s localhost:8787/stats -H "Authorization: Bearer $(cat /root/.secrets/gateway.token)" | jq .media
# paksa hasil baru (tidak disimpan): header x-cache-bust: 1
# buat ulang lalu timpa cache: header x-cache-mode: refresh
curl -X POST localhost:8787/purge -H "Authorization: Bearer $(cat /root/.secrets/gateway.token)"
```

## Arsitektur

- `gateway.py` FastAPI di 127.0.0.1:8787, unit `ai-gateway`, kunci di `.env` 600.
- Rute: `/v1/*` (default Venice), `/river/v1/*`, atau prefix model `river/deepseek-ai/X`.
- Cache chat: SQLite `cache.db`, kunci SHA-256 kanonik (provider + payload tanpa stream/user;
  `venice_parameters`, `tools`, `response_format` ikut).
- Cache media: `media_cache.py`, file biner + TTL 30 hari; queue video dipetakan lewat `queue_id`.
- Eviction berbasis ukuran: plafon total `GATEWAY_MEDIA_MB`, kuota per jenis (IMAGE/AUDIO/VIDEO),
  reserve disk; entri hit>=2 dilindungi.
- Upstream bisa ditimpa `GATEWAY_UP_VENICE`/`GATEWAY_UP_RIVER` — dipakai harness uji, default tetap
  API asli.

## Uji tanpa credit (WAJIB sebelum ubah kode)

Kerjakan di salinan `gateway.qa`, jangan produksi:

```bash
cp -r /root/.hermes/gateway /root/.hermes/gateway.qa   # DB/media/port terpisah
mkdir -p qa/tests && cp /root/.hermes/skills/devops/ai-cache-gateway/scripts/{mock_upstream,run_tests,unit_eviction}.py qa/tests/
# mock: 9911 venice, 9912 river; gateway QA: 8788, env .env.qa
venv/bin/uvicorn tests.mock_upstream:app --port 9911 &   # MOCK_LABEL=venice
venv/bin/uvicorn gateway:app --port 8788 --env-file .env.qa &
QA_TOKEN=... QA_DB=... QA_MEDIA=... venv/bin/python tests/run_tests.py   # T1–T35
```

Harness siap pakai: `scripts/mock_upstream.py`, `scripts/run_tests.py`, `scripts/unit_eviction.py`;
prosedur & cakupan di `references/qa-harness.md`. `QA_DB`/`QA_MEDIA` harus menunjuk salinan QA, dan
`venv/bin/pip install python-dotenv` sekali sebelum memakai `--env-file`. Semua tes wajib PASS
sebelum deploy; setelah deploy ulangi smoke asli miss→hit.

## Pitfalls

- **Hit_rate 2,7% itu wajar**: prompt Hermes hampir selalu unik (konteks tumbuh). Jangan kejar
  hit_rate dengan melonggarkan kunci exact; pakai `k2` (buang tanggal) atau perbaiki di sisi
  kompresi konteks.
- Jangan masukkan `tools`, `response_format`, atau `temperature > 0.5` ke `k2` — jawaban jadi
  salah/basi. `canonical2` sudah menjaga itu; kalau diubah, ulangi harness 35/35.
- **`x-cache-bust: 1` tidak menyimpan** hasil; `x-cache-mode: refresh` menimpa entri. Jangan pakai
  refresh untuk debugging berulang — itu membakar credit.
- **SSE dan JSON berbagi kunci** yang sama? Kunci tidak memuat `stream`; pastikan perubahan stream
  tidak mengubah bentuk respons yang tersimpan (lihat `gateway.py` sebelum mengubah).
- **Port QA bentrok**: produksi 8787, QA 8788, mock 9911/9912. Cek `ss -ltnp` sebelum menjalankan.
- **Mock lupa dijalankan**: tes gagal `Connection refused` terlihat seperti bug gateway; hidupkan
  kedua mock dulu.
- `references/pitfalls.md` untuk daftar lengkap.

## Verifikasi

```bash
# 1) suite penuh di salinan QA (mock, tanpa credit)
# 2) smoke asli setelah deploy: miss lalu hit
for i in 1 2; do curl -s localhost:8787/v1/chat/completions -H "Authorization: Bearer $(cat /root/.secrets/gateway.token)" -H 'Content-Type: application/json' -d '{"model":"venice-uncensored-1-2","messages":[{"role":"user","content":"sebut 3 warna"}],"temperature":0}' -D - -o /dev/null | grep -i x-gateway; done
```

- Dua panggilan berurutan: pertama `x-gateway: miss`, kedua `x-gateway: hit`.
- Gambar: dua panggilan identik harus `cmp` sama dan panggilan kedua `x-gateway: hit`.
- `curl -s localhost:8787/stats ... | jq .hits` naik setelah hit; `hits_near` hanya naik untuk kasus k2.
- Kasus salah: payload tanpa token harus 401, bukan 200.

## Kriteria selesai

- [ ] Harness 35/35 PASS di salinan QA sebelum deploy; tidak ada credit terpakai.
- [ ] Smoke produksi menunjukkan miss lalu hit untuk satu prompt.
- [ ] Perubahan kode disertai alasan yang dapat diuji (bukan "supaya lebih cepat").
- [ ] Kunci/rahasia tidak tercetak di log atau laporan.

## Sumber

- https://docs.venice.ai/api-reference/endpoint/chat/completions.md — API chat Venice (OpenAI-compatible, `stream=true`, `venice_parameters`).
- https://developers.openai.com/api/docs/guides/prompt-caching — konsep prefix cache upstream (pembanding, bukan mekanisme gateway ini).
- https://github.com/Dynatrace/feature-management-sdk-proxy/blob/main/docs/cache.md — pola proxy-cache (tidak dipakai langsung).
- `/root/.hermes/gateway/gateway.py` — sumber kebenaran: `canonical2()` (baris ~98), `lookup2()` (~126), `hits_near` (~136), `x-cache-bust`/`x-cache-mode` (~264–265).

## Referensi

- `references/qa-harness.md` — prosedur T1–T35 dan cakupan.
- `references/pitfalls.md` — jebakan operasional.
