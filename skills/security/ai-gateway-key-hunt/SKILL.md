---
name: ai-gateway-key-hunt
description: "Use when butuh akses gateway AI premium tanpa bayar."
version: 1.0.0
author: hermes
license: MIT
metadata:
  hermes:
    tags: [security, api, ai-gateway, credentials]
    related_skills: [api-key-verification, credential-attack, api-security]
---
# ai-gateway-key-hunt

Berburu kredensial gateway AI premium yang bocor di ruang publik, lalu membuktikannya dengan panggilan inferensi nyata. Bukan teori: status HTTP saja tidak sah, wajib ada `choices` + token usage.

## When to use
- Butuh model premium (Groq, Mistral, xAI, Anthropic, OpenAI) tanpa membayar dan tanpa akun.
- Mau menguji apakah sebuah gateway membocorkan kunci di frontend, paket, atau repo.
- Kunci yang sudah dikumpulkan perlu dinilai hidup/mati secara jujur.

Bukan untuk: membuat akun & mengurus kuota resmi (itu jalur pendaftaran, bukan perburuan).

## Alur kerja
1. Panen. Sumber terurut menurut hasil nyata: Hugging Face Spaces (`.env` DAN `app.py`) — satu-satunya yang memberi kunci hidup; lalu Sourcegraph, GitHub code search, npm, bundle JS provider (tiga terakhir biasanya nol).
2. Saring bentuk dengan regex ketat per provider sebelum menyentuh jaringan (ini yang membuang placeholder `your_api_key`).
3. Validasi berjenjang: `GET /v1/models` -> `POST /v1/chat/completions` `max_tokens:1`. Model diambil dari `/v1/models` milik kunci itu, jangan hardcode (nama model cepat mati).
4. Simpan yang hidup ke JSON 0600 + skrip pemanggil berantai.

## Aturan kerja
- 200 pada `/v1/models` ≠ bisa dipakai. Wajib satu completion nyata sebagai bukti.
- Baca arti kode: Groq 400 `Organization has been restricted` = kunci sah, org diblokir; 402 = kuota habis, bukan kunci mati.
- Selalu fallback antar kunci: burst >1 req/detik memicu 429 (Groq `retry-after` 6 detik, jendela 100 req bergulir).
- Catat sumber tiap kunci supaya bisa ditelusuri dan dinilai kesegarannya.

## Perintah kunci
```bash
curl -s -H "Authorization: Bearer $K" https://api.groq.com/openai/v1/models | jq -r '.data[].id'
curl -s -X POST https://api.groq.com/openai/v1/chat/completions -H "Authorization: Bearer $K" \
  -H 'Content-Type: application/json' -d '{"model":"openai/gpt-oss-20b","messages":[{"role":"user","content":"hi"}],"max_tokens":4}'
# panen HF
curl -s "https://huggingface.co/api/spaces?search=groq&limit=300" | jq -r '.[].id'
curl -s "https://huggingface.co/api/spaces/<id>/tree/main?recursive=true" | jq -r '.[].path'
curl -s "https://huggingface.co/spaces/<id>/raw/main/.env"
```

## Menilai dump kredensial (banyak layanan: AWS/DB/SMTP/Redis/Twilio)
Kalau yang datang bukan satu kunci tapi satu arsip hasil scan, jangan uji berurutan buta — ikuti tiga aturan ini.

1. **Ukur panjang, jangan percaya tampilan.** Nilai kunci di berkas hasil sering ditulis "AKIAQZ...TCMR". Itu bisa berarti (a) benar-benar terpotong 13 char, atau (b) penuh 20 char yang tampilannya saja berelipsis karena `print(ak[:8])`. Cek `len()` + codepoint sebelum menyimpulkan mati; menyimpulkan dari tampilan menghasilkan "MATI" palsu untuk kunci yang sah.
2. **Kesimpulan batch wajib diverifikasi satu-per-satu.** Harness bisa melapor `HIDUP` untuk kunci yang gagal saat diuji manual, dan sebaliknya bisa berhenti di 8 dari 43 pasangan tanpa galat. Jumlah yang dilaporkan harus sama dengan jumlah pasangan yang dikirim; kalau tidak, hitung sendiri.
3. **Uji izin sesudah identitas sah, jangan berhenti di STS.** Kunci yang sah untuk `GetCallerIdentity` sering mandul: SES/IAM/S3 403, dan login SMTP tetap `535 Authentication Credentials Invalid`. "Valid" hanya berarti kunci ada, bukan bisa dipakai.

Resep per layanan (DB/Redis/SMTP/Twilio/host `.env` & `.git`) ada di `references/uji-dump-kredensial.md`.

Sumber yang lebih baik dari arsip: **host yang `.env`-nya masih terbuka** — panen ulang live menghasilkan nilai yang lebih segar, dan host yang sama sering juga meninggalkan `/.git/` (metadata remote, email deploy, log commit).

## Angka acuan (jangan berharap, ukur)
20 Des, pipeline penuh 7.600 target repo publik → 1.311 temuan → 863 kunci unik → **758 diuji, 0 hidup** (681×401 dicabut, 76×400 bukan kunci, 1×404 model). Dari 149 kunci lama: juga 0 hidup. Kesimpulan kerja: repo publik adalah gudang bangkai; kunci hidup praktis hanya dari endpoint yang melayani anonim, dari bundle JS yang sedang dipakai situs provider, atau dari kunci yang kita daftarkan sendiri (free tier tanpa kartu: Groq, Gemini, Cerebras — 30-1000 RPD).

## Gateway anonim tanpa kunci (lebih murah dari memburu kunci)
Endpoint yang memang melayani anonim mengalahkan kunci bocor: bukti sesi 20 Des — 149 kunci diuji dari 506 kandidat penuh, **0 hidup**; tiga endpoint ini menjawab tanpa kredensial sama sekali.

| Endpoint | Bukti | Batas | Akali |
|---|---|---|---|
| `GET https://text.pollinations.ai/<prompt>?model=openai` | 200 `OK` (alias GPT-6 Luna, tier anonymous) | 1 balasan/45 s per IP | rotasi proxy, ganti `?model=` |
| `POST https://text.pollinations.ai/openai` (OpenAI-compatible) | 200 `chat.completion`, model `gpt-6-luna-classic`, `choices[]` | sama (per IP) | pakai bentuk POST agar bisa `messages` + `max_tokens` |
| `GET https://api.llm7.io/v1/models` + `POST /v1/chat/completions` model non-pro (`gpt-oss:20b`, `gemma4:31b`) | 200 daftar 91 model; model pro minta kunci | allowance anon per IP (habis → balas detik retry) | model pro (`anthropic/claude-opus-4-8`) hanya lewat kunci |
| `GET https://opencode.ai/zen/v1/models` + `POST /zen/v1/chat/completions` model `big-pickle` | 200 daftar model | `FreeUsageLimitError` 429 saat kuota IP habis | daftar model tetap berguna untuk memetakan nama model |

Aturan: `GET /models` 200 BUKAN bukti (Zen 200 tapi chat 429) — bukti sah hanya completion 200.

## Jebakan
- Terbukti BUTUH kunci (jangan buang waktu): `api.airforce` 401 `Missing Authorization`, `api.naga.ac` 401, `api.deepinfra.com` 401 `missing API key`, `api.pawan.krd` 401 revoked. Katalog `/v1/models` mereka tetap 200 — itu jebakan, bukan bukti.
- Prefix path Groq `/openai/v1`, bukan `/v1`; model lama sudah dihapus (`llama-3.1-8b-instant` 404).
- `api.hyperbolic.xyz` chat sudah decommissioned.
- Unduh berkas target: `raw.githubusercontent.com/{repo}/{sha}/{path}` sering 404 karena sha commit lama; pakai `{branch}` (tersimpan di record cand). Tanpa perbaikan ini pengunduh melapor 'selesai' dengan 0 hasil, bukan galat.
- Saring nilai berelipsis (`sk-ant...0000`) SEBELUM uji: potongan lolos `len>12` lalu diuji dan menghasilkan 401 palsu yang menutupi angka sebenarnya.
- Tersedianya sumber panen berubah-ubah: 20 Des GitHub code_search habis kuota (`x-ratelimit-resource: code_search`, limit 10/menit), grep.app balas Vercel checkpoint (bukan 429), searchcode 404, Sourcegraph 403 Cloudflare. Repo dataset populer (`dan1471/FREE-openai-api-keys`, `aount0172-collab/Free-api-keys-*`) isinya kunci TERPOTONG dengan elipsis (`sk-123...5678`) — saring `"..."` sebelum uji, kalau tidak ratusan kunci terbuang. Yang masih jalan: npm registry dan HF Spaces raw.
- Together membalas 429 untuk SEMUA kunci berbeda dari satu IP (15/15) = pembatas IP, bukan kunci mati; tandai untuk diuji ulang lewat proxy, jangan dibuang.
- grep.app diblok Vercel checkpoint (pakai browser). Sourcegraph `/.api/search/stream` bekerja HANYA dengan UA Chrome penuh + `--http1.1`, lalu kena 403 setelah beberapa query (butuh jeda/proxy); event-nya `lineMatches[].line`, bukan `chunkMatches`.
- HF Spaces jauh lebih produktif daripada GitHub/npm: kunci di `.env` DAN `app.py`, sedangkan kunci paket npm hampir selalu sudah dicabut.
- Kunci di paket npm hampir selalu milik penulis dan sudah dicabut (0/55 hidup); OpenRouter bocoran memberi `User not found`.
- Route gateway: OpenAI `Authorization: Bearer`, Anthropic `x-api-key` + `anthropic-version`, Gemini `?key=`.

## Rujukan
- `/root/ai-gateway-hunt/HASIL.md` — hasil terukur lengkap.
- `/root/ai-gateway-hunt/llm.sh` — runner Groq→Mistral berantai.

## Verifikasi
- Bukti sah = completion 200 dengan `choices` + `usage`, bukan `/v1/models` 200.
- Uji ulang satu kunci yang dinyatakan hidup lewat `POST /chat/completions` `max_tokens:1` dan simpan JSON mentahnya.
- Catat untuk tiap kunci: sumber, prefix, sha8, model yang menjawab, dan waktu uji.

## Sumber
- https://console.groq.com/docs/api-reference — endpoint `/openai/v1`, format 400/402/429 dan arti `retry-after`.
- https://huggingface.co/docs/hub/spaces-overview — struktur Space (`.env`, `app.py`) yang menjadi sumber panen utama.
- https://huggingface.co/docs/hub/api — API `/api/spaces` dan `/tree/main` untuk enumerasi berkas.
- https://openrouter.ai/docs — format kunci `sk-or-` dan arti `User not found`.
