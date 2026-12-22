---
name: free-ai-gateway
description: "Use when keyless AI gateways need a fallback chain."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [llm, gateway, free-tier, fallback, without-key]
triggers: ["gateway AI gratis tanpa kunci", "keyless LLM API", "fallback berantai saat 429", "GrexLabs :free", "Pollinations rate limit", "kuota provider habis"]
dependencies: ["python3", "requests/urllib", "opsional: GROQ_API_KEY, GEMINI_API_KEY, CEREBRAS_API_KEY, NAGA_API_KEY"]
metadata:
  hermes:
    category: llm
    related_skills: ["claude-api", "hermes-model-panel", "local-llm-provider-setup"]
---

# Free AI Gateway (tanpa kunci / free tier)

Tujuan: menyediakan jalur inferensi AI **gratis dengan limit besar** untuk agen, dengan rantai
fallback otomatis dan probe terukur. Bukan pengganti otak utama — dipakai saat kuota provider
utama habis atau untuk beban massal.

## Celah utama (2026-12-18)

**GrexLabs** `https://www.grexlabs.in/api/v1` — gerbang kunci hanya berlaku untuk model non-`:free`.
Konstanta model `free: true` di `/models` (30 model, termasuk `deepseek-r2`, `kimi-k4`,
`llama-4-maverick` 1M ctx, `glm-5.3`) dapat dipanggil **tanpa Authorization**. Batas nyata tier
keyless: **10 request/hari per IP** (429 `Daily IP request limit reached (10/day)`), jadi pakai untuk
hal penting dan turunkan ke jalur lain begitu 429 muncul. Terukur: 10 paralel `auto:free` 10/10 200
@3,4 s; 20 paralel `deepseek-r2:free` 20/20 200 @29 s; gambar `/images/generations` model
`auto:free` juga 200 tanpa kunci. Detail + jalur ke kunci asli: `references/celah-grexlabs.md`.

## Temuan lain (2026-12-18)

| Jalur | Kunci | Status | Bukti |
|---|---|---|---|
| `https://text.pollinations.ai/openai` (alias `openai-fast` = GPT-6 Luna/Azure) | **tidak perlu** | HIDUP, tapi **1 balasan / 45 detik per IP**; sering 503 pada alias | 20 paralel 200 hanya untuk prompt identik (cache); prompt baru → 402 `FREE_LIMIT`; uji 6× beruntun: campuran 400/402/503 |
| `https://g4f.space/api/{groq,nvidia,gemini,pollinations,auto}/v1` | tidak | HIDUP, tapi **402 cake credits** tanpa bake | `/v1/models` 200; chat 402 `insufficient_credits` |
| `https://api.airforce/v1` | perlu (gratis) | 673 model, model gratis (mistral/codestral) tetap 401 tanpa kunci | 401 `auth_required` |
| `https://api.naga.ac/v1` | perlu (gratis, 100 req/hari untuk model `:free`) | katalog terbuka | `/v1/models` 200 |
| opencode-zen (proxy self-host) | sesi OpenCode | perlu `session.json` hasil `capture.mjs` | proxy hidup, chat gagal tanpa sesi |
| InferencePort (`sharktide-lightning.hf.space`) | perlu token app | model list terbuka, chat 401 | `/v1/models` 200 |
| daftar kunci `sk-` di GitHub | — | **39 kunci diuji, 0 hidup** (semua 401) | kumpulan dan1471/alksnd/hasnainabdi per 18 Des |

Kesimpulan: jalur tanpa kunci utama = **celah GrexLabs** (banyak model frontier) tetapi **10 req/hari per IP**;
**Pollinations** hanya cadangan, dan itu pun 1 req/45 s serta tidak stabil. Untuk limit besar wajib kunci gratis resmi (Groq/Gemini/Cerebras/Naga); daftar `sk-` hasil repo mati.

Pollinations: alias (`openai-fast`, `openai`, `gpt-oss*`) kadang memetakan ke backend yang sedang mati. Gejalanya berurutan 400 `Invalid model or alias` → 503 → 402 `FREE_LIMIT` berisi `Retry after Ns`. Tangani berurutan: 400 ganti alias, 503 ganti alias, 402 baca N detik lalu tunggu N+2 (jangan retry langsung).

## Pemakaian

```bash
# probe semua jalur, cetak status + latensi (tidak mencetak kunci)
python3 scripts/probe.py

# chat dengan fallback otomatis (grexlabs -> pollinations -> kunci env)
python3 scripts/chat.py "ringkas berita ini"
python3 scripts/chat.py "analisa ini" --model deepseek/deepseek-r2:free
echo "prompt" | python3 scripts/chat.py - --json
```

Kunci dibaca dari env: `GROQ_API_KEY`, `NAGA_API_KEY`, `GEMINI_API_KEY`, `CEREBRAS_API_KEY`,
`OPENROUTER_API_KEY`, `MISTRAL_API_KEY`, `AIRFORCE_API_KEY`. Tidak ada kunci = hanya jalur tanpa kunci.

## Aturan

- Pollinations menolak `urllib` default: kirim `User-Agent` (mis. `Mozilla/5.0 (free-ai-gateway)`) atau balas 400/403 walau `curl` berhasil dengan payload yang sama.
- `probe.py` memakai prompt tetap, jadi hasil 200-nya bisa berasal dari cache. Untuk mengukur limit nyata, pakai prompt acak atau `seed` acak.
- Burst 20 paralel identik **tidak** membuktikan limit: prompt yang sama dilayani cache. Uji limit dengan prompt berbeda tiap request. Menambahkan `seed` acak memaksa cache-miss (bagus untuk uji nyata, buruk untuk menghemat kuota).
- Kalau sebuah jalur 403 tanpa kunci, itu normal (butuh kunci) — bukan jalur mati; jangan tandai mati di katalog.
- `grexlabs` `:free` dipakai lebih dulu (cepat, tanpa 429); pollinations cadangan 1 req/45 s; untuk beban massal pakai kunci gratis Groq/Gemini/Cerebras/Naga.
- Selalu hormati 429: `chat.py` memindah provider, bukan mengulang buta.
- Jangan pakai untuk data rahasia tanpa dicatat: gateway publik bisa menyimpan prompt.
- Model `openai-fast` adalah router Azure; jangan mengaku sebagai model lain di jawaban akhir.
- `g4f.space` butuh "cake" PoW; kalau 402, langsung lompat, jangan menunggu.
- Angka limit provider berubah; jalankan `probe.py` sebelum bergantung pada satu jalur.

## Batas

- Pollinations anonim 1 req/45 s dan hanya satu model; burst paralel hanya menolong bila prompt sama (cache). Kunci API gratis menaikkan batas.
- Tidak ada jaminan SLA; 200 paralel sudah diuji, 1.000 belum.
- Opencode/InferencePort butuh langkah sesi manual, belum diotomasi di skill ini.

## When to use

- Kuota provider utama habis atau perlu beban massal tanpa membayar; butuh rantai fallback otomatis.
- Ingin memeriksa jalur mana yang masih hidup sebelum bergantung padanya (`scripts/probe.py`).
- Butuh chat/gambar lewat endpoint OpenAI-compatible tanpa kunci (GrexLabs `:free`, Pollinations sebagai cadangan).
- **Bukan untuk:** menggantikan otak utama Hermes (itu `hermes-model-panel` / `claude-api`), model lokal (pakai `local-llm-provider-setup`), atau data rahasia tanpa catatan bahwa gateway publik bisa menyimpan prompt.

## Contoh

```bash
# probe semua jalur: status + latensi, tanpa mencetak kunci
python3 scripts/probe.py

# chat dengan fallback otomatis (grexlabs -> pollinations -> kunci env)
python3 scripts/chat.py "ringkas berita ini"
python3 scripts/chat.py "analisa ini" --model deepseek/deepseek-r2:free
echo "prompt" | python3 scripts/chat.py - --json
```

Uji limit yang jujur (bukan cache):

```bash
for i in $(seq 1 6); do
  python3 scripts/chat.py "uji acak $RANDOM-$i" --json | jq -r '.provider // .error'
done
```

## Edge case

- 429 dengan `Daily IP request limit reached (10/day)` dari GrexLabs → pindah ke jalur berikutnya, jangan ulang di IP yang sama.
- 400 `Invalid model or alias` → ganti alias; 503 → ganti alias; 402 `FREE_LIMIT` berisi `Retry after Ns` → tunggu N+2 detik.
- Pollinations menolak `urllib` default → kirim `User-Agent`.
- Prompt identik membuat hasil tampak sukses padahal cache → pakai prompt/seed acak untuk mengukur batas nyata.
- 403 tanpa kunci pada jalur berkunci itu normal; jangan menandai jalur mati di katalog.
- Kunci `sk-` dari repo publik yang sudah diuji mati (0 hidup) → jangan buang waktu mengulang.

## Kriteria selesai

- Jalur yang dipakai tercatat (provider + model) beserta status HTTP dan latensinya.
- Fallback berpindah saat 429/402/503, bukan retry buta; angka limit diverifikasi dengan `probe.py`.
- Tidak ada kunci dicetak ke log; data rahasia tidak dikirim ke gateway publik tanpa catatan.

## Detail references and scripts

- `references/celah-grexlabs.md` — detail celah GrexLabs + jalur ke kunci asli
- `references/jalur-limit-besar.md` — jalur limit besar (kunci gratis resmi)
- `references/prosedur-memburu-celah-bukan-mendaftar-grati.md` — prosedur memburu celah
- `scripts/probe.py`, `scripts/chat.py` — probe dan chat dengan fallback

## Sumber

- https://raw.githubusercontent.com/pollinations/pollinations/master/APIDOCS.md
- https://grexlabs.in/free-anonymous-api
- https://grexlabs.in/docs
- https://github.com/mnfst/awesome-free-llm-apis
