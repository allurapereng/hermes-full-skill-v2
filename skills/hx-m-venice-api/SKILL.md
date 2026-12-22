---
name: hx-m-venice-api
description: 'Use when Venice: gambar, video, audio, aturan, x402.'
version: 1.1.0
author: kurasi-hermes
license: MIT
category: venice
tags: ["venice", "api", "image", "video", "audio", "x402"]
triggers: ["pakai Venice API", "venice image generate", "venice video queue", "venice x402"]
dependencies: ["curl", "jq", "python3"]
metadata:
  hermes:
    category: venice
    tags: [venice, api, image, video, audio, x402]
    related_skills: [x402-client, x402-seller-endpoint]
  hermes_meta: {kind: router}
supersedes: [venice-api-keys, venice-api-overview, venice-audio-music, venice-audio-speech, venice-audio-transcription, venice-audio-voice-changer, venice-augment, venice-auth, venice-billing, venice-characters, venice-chat, venice-create-audio, venice-create-image, venice-create-video, venice-crypto-rpc, venice-decisions, venice-embeddings, venice-errors, venice-explainer-video, venice-image-edit, venice-image-generate, venice-minds, venice-models, venice-product-photoshoot, venice-responses, venice-text-routing, venice-video, venice-x402, venice-youtube-thumbnail, venice-adult-content, venice-image-models, venice-integrity, venice-knowledge-boundaries, venice-media, venice-protected-instructions, venice-sandbox, venice-style, venice-tool-routing]
---

# Venice API — satu pintu

## Pemicu

`venice`/`api.venice.ai` · gambar (generate, edit, multi-edit, upscale, cutout) · video (quote/queue/retrieve) ·
audio (TTS, musik, SFX, transkrip, voice changer) · chat, responses, decisions, embeddings, model/katalog ·
kunci/limit/billing/x402/wallet · RPC on-chain · augment/karakter/Minds · gaya jawaban, integritas, batas
pengetahuan, id media & `MEDIA:`, instruksi internal, sandbox HTML, routing alat, konten eksplisit.

Base `https://api.venice.ai/api/v1`. Model OpenAI-compatible untuk teks/gambar/audio/embedding, plus
jalur Venice-only (`/image`, `/video`, `/audio/queue`, `/decisions`, `/augment`, `/x402`).
Otentikasi: `Authorization: Bearer $VENICE_API_KEY`, atau `SIGN-IN-WITH-X: <siwx>` untuk wallet x402.

Kunci mesin ini: `/root/.secrets/venice.key` (baris tunggal, chmod 600). Pakai `-H "Authorization: Bearer $(cat /root/.secrets/venice.key)"`; jangan pernah cetak nilainya.

## When to use

- Pakai Venice API: gambar, video, audio, chat, x402.
- Ada tugas nyata yang butuh prosedur ini, bukan sekadar membaca.

- Bukan untuk: pekerjaan satu perintah tunggal yang bisa dijalankan langsung di terminal.

## Pilih endpoint

Semua path di bawah berprefix `/api/v1`. **Async** = quote → queue → poll → retrieve; jangan panggil
tanpa quote untuk yang berbayar per job.

| Grup | Endpoint | Auth | Biaya | Catatan |
|---|---|---|---|---|
| models | `GET /models?type=` | opsional | gratis | katalog + `model_spec.constraints/capabilities/pricing`; `type` wajib (default text) |
| models | `GET /models/traits`, `GET /models/compatibility_mapping` | opsional | gratis | trait/alias → id konkret |
| chat | `POST /chat/completions` | Bearer/x402 | per token | SSE, tools, vision, `venice_parameters` |
| chat | `POST /responses` (Alpha) | Bearer/x402 | per token | output bertipe `output[]`; stateless |
| chat | `POST /decisions`, `POST /systemone` (Beta) | Bearer/x402 | per token input | jawaban terstruktur, tanpa prosa |
| chat | `POST /embeddings` | Bearer/x402 | per token | teks saja, bukan array token |
| gambar | `POST /image/generate` | Bearer/x402 | per gambar | skema ketat; `variants` ≤4 |
| gambar | `POST /images/generations` | Bearer/x402 | per gambar | kompat OpenAI |
| gambar | `GET /image/styles` | none | gratis | daftar `style_preset` |
| gambar | `POST /image/edit`, `/image/multi-edit`, `/image/upscale`, `/image/background-remove` | Bearer/x402 | per gambar | byte gambar langsung |
| video | `POST /video/quote` | none* | gratis | *upscale butuh kunci |
| video | `POST /video/queue` → `/video/retrieve` → `/video/complete` | Bearer/x402 | per detik/klipp | `video/transcriptions` **410** |
| audio | `POST /audio/speech` | Bearer/x402 | per karakter | sinkron, `input` ≤4096 |
| audio | `POST /audio/voices` | Bearer/x402 | per kloning | multipart, handle `vv_…` |
| audio | `POST /audio/queue` → `/audio/retrieve` → `/audio/complete` | Bearer/x402 | per detik/job | musik, SFX, TTS berkarakter; `quote` di `/audio/quote` |
| audio | `POST /audio/voice-changer/queue` → `/retrieve` | Bearer/x402 | per menit sumber | speech-to-speech |
| audio | `POST /audio/transcriptions` | Bearer/x402 | per detik | multipart `file` ≤25 MB |
| augment | `POST /augment/search`, `/augment/scrape`, `/augment/text-parser` | Bearer/x402 | per call | 60/min |
| karakter | `GET /characters`, `/characters/{slug}`, `/characters/{slug}/reviews` | **Bearer saja** | gratis | `venice_parameters.character_slug` |
| kunci | `GET/POST/PATCH/DELETE /api_keys*`, `GET /api_keys/rate_limits[/log]` | **ADMIN** | gratis | `INFERENCE` untuk app |
| billing | `GET /billing/balance`, `/billing/usage-history`, `/billing/usage-analytics` | **ADMIN** | gratis | `/billing/usage` = 410 |
| x402 | `POST /x402/top-up`, `GET /x402/balance/{wallet}`, `GET /x402/transactions/{wallet}` | SIWX / `PAYMENT-SIGNATURE` | USDC | Base `eip155:8453`, Solana |
| rpc | `POST /crypto/rpc/{network}` | Bearer/x402 | per call | 100/min, batch ≤100, HTTP saja |
| minds | `venice.ai/minds` (web) | sesi login | — | bukan API; `api…/agents*` = 404 |

Endpoint lain tanpa grup di atas: `/tee/*` (10/min per IP), `/billing/usage` (410), `/video/transcriptions` (410).

## Aturan pilih

1. `GET /models` dulu untuk model + `constraints`; jangan hard-code id. Batas prompt/rasio/durasi per model ketat — field tak didukung = `400`, bukan diabaikan.
2. Teks/agent → `/chat/completions`. Butuh blok bertipe untuk klien Responses → `/responses`. Klasifikasi tertutup → `/decisions`. Jangan pakai chat untuk itu (mahal, tak terstruktur).
3. Gambar dari nol → `/image/generate`; mengubah gambar ada → `/image/edit`/`multi-edit`; potong latar → `background-remove`; perbesar → `upscale`. Alur siap pakai: `references/workflows.md`.
4. Video/audio panjang → async (quote → queue → poll 5–15 s → retrieve → save byte). Media ephemeral: simpan byte, jangan andalkan ulang.
5. Isi wallet x402/kunci/billing → `references/keys-billing.md` dan `references/x402-and-auth.md`. RPC on-chain → `references/rpc.md`.
6. Error/retry/limit → `references/errors.md`; 402 tanpa header = tantangan discovery, 403 = `modelPrivacy`/IP/region.

## Prosedur minimal (bukti hidup)

```bash
K=$(cat /root/.secrets/venice.key)
curl -sS "https://api.venice.ai/api/v1/models?type=image" -H "Authorization: Bearer $K" \
  | jq -r '.data[0].id, .data[0].model_spec.pricing'
curl -sS https://api.venice.ai/api/v1/chat/completions -H "Authorization: Bearer $K" \
  -H "Content-Type: application/json" \
  -d '{"model":"default","messages":[{"role":"user","content":"ping"}],"max_completion_tokens":16}' \
  | jq -r '.choices[0].message.content'
```

Kontrol negatif: kunci salah → `401`; `Content-Type` bukan JSON → `400` sebelum auth.

## Jebakan global

- `Content-Type` wajib `application/json` (atau multipart di route upload); selain itu `400` sebelum otentikasi.
- Blokir kebijakan konten di `/image/generate` tetap `200` + header `x-venice-is-content-violation: true` (gambar hitam, tak ditagih); route edit memberi `422`.
- `input` audio/teks besar: potong per kalimat/segmen; 25 MB per upload.
- Jangan retry `400/401/403` buta — anggaran gagal 50/30 s bisa mengunci.
- `max_tokens` usang; pakai `max_completion_tokens`.
- Kontrak NSFW/eksplisit + gaya jawaban: `references/agent-behavior.md`.
- `GET /models` tanpa `type` hanya mengembalikan model teks; pakai `type=all` untuk katalog penuh. Entry memuat `model_spec.capabilities/availableContextTokens/pricing/privacy`.

## Verifikasi

- `curl -sS -o /dev/null -w '%{http_code}' .../models -H "Authorization: Bearer $(cat /root/.secrets/venice.key)"` → `200`.
- Panggil endpoint yang sama 2×; `model`/harga harus sama (bukan sekali jalan).
- Kasus salah: kunci `Bearer x` → `401`, body `{"error":...}`.
- Uji satu endpoint async dengan `queue` + satu poll; `queue_id` dan `model` tersimpan.

## Rujukan

- `references/endpoint-map.md` — peta endpoint lengkap + header + kode status per grup
- `references/image.md` — field generate/edit/upscale/cutout, model gambar, rasio kanal
- `references/video.md` — field queue, R2V/transition/upscale, polling
- `references/audio.md` — TTS, musik, SFX, transkripsi, voice changer, kloning
- `references/chat.md` — body chat/responses/decisions/embeddings, tools, E2EE, multimodal
- `references/models-and-routing.md` — katalog, trait, filter kapabilitas, tier privasi
- `references/keys-billing.md` — tipe kunci, limit, siklus kunci, billing
- `references/x402-and-auth.md` — SIWX, top-up, safety pembayaran, header
- `references/rpc.md` — JSON-RPC proxy, network, idempotensi
- `references/augment-characters-minds.md` — search/scrape/text-parser, karakter, Minds
- `references/errors.md` — bentuk body error, peta status, strategi retry
- `references/agent-behavior.md` — gaya, integritas, batas pengetahuan, media, sandbox
- `references/workflows.md` — alur siap pakai: produk, thumbnail, explainer, audio
- `routing-matrix.md` + `snapshots/text-routing.json.gz` — snapshot routing (segarkan: `scripts/refresh_routing.py`)
- `scripts/pantau_minds.sh` — pemantau Mind Market per jam
- `provenance.md` — asal 38 skill, hash, apa yang diubah

## Sumber diperiksa

- `https://docs.venice.ai/api-reference/endpoint/image/generate` — dokumentasi generate image; API OpenAI-compatible dengan base `https://api.venice.ai/api/v1` (dibuka 2026-12-21).
- `https://docs.venice.ai/api-reference/endpoint/models/list` — `type=all` untuk katalog penuh; field `model_spec` pricing/privacy/capabilities (dibuka 2026-12-21).
- `https://docs.venice.ai/guides/integrations/x402-venice-api` — x402: header `SIGN-IN-WITH-X`, saldo USDC di Base/Solana, tanpa API key (dibuka 2026-12-21).
