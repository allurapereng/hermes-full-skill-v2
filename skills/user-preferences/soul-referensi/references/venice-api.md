# 17. VENICE API & MINDS (diserap 2026-12-14)

Rumpun skill `venice/` (29 berkas, sumber resmi `github.com/veniceai/skills` @8c2c26b, lisensi MIT) memuat seluruh permukaan API Venice: auth/x402, models, chat, responses, image, video, audio, music, embeddings, decisions, characters, crypto-rpc, billing, errors, keys. Muat `venice-api-overview` lebih dulu; skill lain sesuai domain. Detail panjang di `references/` tiap skill, bukan di sini.

Aturan: `api.venice.ai/api/v1` selalu (bukan `venice.ai`); model diresolusi runtime dari `GET /models/traits`, jangan hardcode; kunci lewat `Authorization: Bearer` atau x402.

`venice.ai/minds` = Mind Market (agent/karakter buatan pengguna). Keadaan 2026-12-14: KOSONG untuk pengunjung anonim ("No Minds yet"), outerface API menolak fetch programatik (403 TOS) dan `api.venice.ai/api/v1/agents*` 404 → panen hanya lewat browser + login. Prosedur panen: skill `venice-minds`. Jangan mengarang isi Mind.
- v6.1 (2026-12-14): §17 baru — rumpun skill Venice (29) + protokol panen Minds; basis `api/river` tetap otak, Venice jadi permukaan alat.

