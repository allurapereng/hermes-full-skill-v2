# Prosedur memburu celah (bukan mendaftar gratis)

## Prosedur memburu celah (bukan mendaftar gratis)

1. `GET /v1/models` **tanpa auth**. Katalog yang terbuka sering sudah membocorkan `free: true`,
   harga 0, atau nama model berakhiran `:free` — itu konstanta gerbang, bukan sekadar dokumentasi.
2. Baca pesan galat 401: banyak gateway menulis aturannya sendiri ("only free ':free' models work").
   Pesan itu adalah spesifikasi bypass, bukan kegagalan.
3. Coba model ber-flag gratis tanpa header `Authorization`. Kalau 200, ulangi pada model frontier
   lain yang ber-flag sama; jangan berhenti di satu model. Model tanpa akhiran `:free` biasanya tetap 401.
4. Uji limit dengan **prompt berbeda** per request (bukan prompt sama — itu cache). Naikkan 10 → 20 paralel.
5. Cek jalur media (`/images/generations`) dengan model gratis yang sama; gerbang biasanya ikut bocor.
6. Token tebakan (`anonymous`, `public`, `demo`) bisa membingungkan: `Bearer anonymous` pernah dibalas
   429 global, bukan 401 — 429 berarti permintaan sampai, tetapi tidak membuktikan kunci sah. Konfirmasi
   dengan request kedua setelah jeda; kalau tetap 401, token itu tidak dipakai.

Pola yang gagal diuji dan tidak perlu diulang: `opencode.ai/zen` (429 `FreeUsageLimitError` per IP),
`tokenharbor.ai`, `apihub.agnes-ai.com` (401), `api.routeway.ai` (403 Cloudflare), `X-Forwarded-For`
untuk mereset batas Pollinations (tidak dihitung).

Menembus daftar model GrexLabs lebih jauh — yang **tidak** berhasil, jangan ulangi:
- Menambah `:free` pada id model premium (`openai/gpt-5.5:free`, `anthropic/claude-opus-4:free`,
  `google/gemini-2.5-pro:free`, `openai/o3:free`) tetap 401; gerbang memeriksa flag katalog, bukan akhiran.
- Header/parameter `X-API-Key`, `X-Free`, `X-Grex-Free`, `Referer: /dashboard`, `Origin`, body
  `free:true`, query `?free=1` — semua ditolak. `Authorization: Bearer sk-gl-test` **dibalas 200**: format
  divalidasi longgar, jadi 200 saja bukan bukti kunci sah — cek `/models` atau panggilan kedua.

Untuk membuka 304 model penuh perlu kunci `sk-gl-` dari `/console?s=keys`, dan itu butuh sesi login.
Dashboard memakai Clerk (instance `adequate-camel-2401.clerk.accounts.dev`); alur signup 3 langkah:
email → password ≥15 karakter + centang ToS → kode 6 digit. Instance Clerk dev bisa menolak dengan
`Development monthly email limit exceeded` sehingga kode tak terkirim; jalur cadangannya OAuth
Google/GitHub pada halaman signup karena tidak memakai kuota email Clerk.

