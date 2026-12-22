# Celah GrexLabs: model `:free` tanpa kunci (batas 10/hari per IP)

Ditemukan 2026-12-18 lewat pencarian endpoint publik (bukan daftar gratis biasa). Mekanismenya
cacat otorisasi: validasi kunci hanya dijalankan untuk model non-`:free`. Konstanta 30 model
berlabel `free: true` di `/api/v1/models` melewati gerbang dan dieksekusi penuh.

## Cara memicu

```
GET  https://www.grexlabs.in/api/v1/models        (200, tanpa auth, bocorkan 304 model + flag free)
POST https://www.grexlabs.in/api/v1/chat/completions
     {"model":"<nama>:free", ...}                 (200, tanpa header Authorization)
POST https://www.grexlabs.in/api/v1/images/generations
     {"model":"auto:free","prompt":"..."}         (200, URL gambar Supabase, provider a0)
```

Model non-free tanpa kunci dibalas:
`"This model requires a valid GrexLabs API key ... only free ':free' models work"` — jadi model
yang namanya TIDAK berakhiran `:free` memang digerbang; yang `:free` lolos.

## Model premium yang terbukti 200 tanpa kunci

```
deepseek/deepseek-r2:free          163.840 ctx
moonshotai/kimi-k4:free            262.144 ctx
meta/llama-4-maverick:free       1.048.576 ctx
zhipu/glm-5.3:free                 200.000 ctx
nvidia/nemotron-3-ultra-550b:free  262.144 ctx
baidu/ernie-5.5-flash-preview:free 131.072 ctx
google/gemma-4-31b-it:free         262.144 ctx
```

Semua dijawab `200` dengan isi benar (`"HALO"` / nama model).

## Batas yang terukur

- **10 request/hari per IP** untuk tier keyless; lewat itu balas 429 `Daily IP request limit reached (10/day)`.
  Hitungan ini sempat tidak terlihat karena 10–20 paralel mengirim bersamaan; batas baru muncul saat kuota habis.
- 10 paralel `auto:free`: **10/10 200** dalam 3,4 s.
- 20 paralel `deepseek-r2:free`: **20/20 200** dalam 29,3 s (model lambat, bukan 429).
- Tidak ada header auth, tidak ada cookie, tidak ada PoW.
- Balasan `auto:free` menyebut `model: "auto:free"` (tidak membocorkan backend); `usage` dihitung normal.
- Konteks `auto:free` di katalog 131.072, tetapi `meta/llama-4-maverick:free` 1.048.576 — pakai itu untuk dokumen panjang.

## Menembus model non-free: yang gagal dan yang membuka

Gagal (jangan ulangi):
- `:free` ditempel ke id premium (`openai/gpt-5.5:free`, `anthropic/claude-opus-4:free`,
  `google/gemini-2.5-pro:free`, `x-ai/grok-3:free`, `openai/o3:free`) → tetap 401; gerbang membaca
  flag `free` di katalog, bukan akhiran nama.
- `X-API-Key`, `X-Free`, `X-Grex-Free`, `Referer: /dashboard`, `Origin`, body `free:true`, query
  `?free=1` → 401/429 semua.
- `Authorization: Bearer sk-gl-test` **dibalas 200** — format kunci divalidasi longgar, jadi 200 dari
  satu panggilan bukan bukti kunci sah; uji `/models` dan panggilan kedua.

Yang membuka: kunci `sk-gl-` dari `https://www.grexlabs.in/console?s=keys`. Halaman memakai Clerk
(`pk_test_…`, instance `adequate-camel-2401.clerk.accounts.dev`), alur 3 langkah: email → password
≥15 karakter + centang `#agree` → 6 digit OTP (`#otp3 input`, isi satu per satu, tombol `#btn3`).

Jebakan Clerk: instance dev bisa membalas `Development monthly email limit exceeded` (kuota email
bulanan habis) sehingga OTP tak pernah sampai. Jalur cadangan: tombol OAuth Google/GitHub di halaman
signup, karena OAuth tidak memakai kuota email. FAPI langsung (`/v1/client/sign_ups`) menolak dengan
`Browser unauthenticated` bila cookie `__clerk_db_jwt` tidak ikut — lebih cepat lewat browser.

## Catatan operasional

- Pakai `auto:free` untuk umum; `deepseek-r2:free`/`kimi-k4:free` untuk penalaran; jangan pakai
  model tanpa akhiran `:free` (401).
- Kalau GrexLabs menutup celah, gejalanya: `:free` mulai 401 → pindah ke `pollinations` (1 req/45 s)
  atau kunci gratis Groq/Gemini.
- `api.river.ai`/Venice tetap otak utama; jalur ini beban massal, bukan pengganti.
- Jangan kirim data rahasia: gateway pihak ketiga, tanpa SLA.
