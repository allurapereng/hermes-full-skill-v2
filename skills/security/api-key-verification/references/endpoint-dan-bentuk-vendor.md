# Endpoint, bentuk, dan tafsir verdict per vendor

## Peta cepat
| vendor | uji hidup (read-only) | header | bentuk sah |
|---|---|---|---|
| OpenAI | `GET https://api.openai.com/v1/models` | `Authorization: Bearer <key>` | `sk-` + 48 (51 total) · `sk-proj-`/`sk-svcacct-`/`sk-admin-` + >=60 |
| Anthropic | `GET https://api.anthropic.com/v1/models` | `x-api-key: <key>` + `anthropic-version: 2023-06-01` | `sk-ant-api03-` + >=95 badan |
| Venice | `GET https://api.venice.ai/api/v1/models` | `Authorization: Bearer <key>` | kunci dashboard (`..._KEY_...`), bukan pola sk- |

Aturan umum: **uji pakai metode READ-ONLY** (`/models`, `/balance`, `/me`). Jangan pernah uji dengan generasi
berbayar atau dengan aksi tulis.

## Tafsir kode balasan
- `200` → hidup. Cetak juga 3-4 id model pertama sebagai bukti nyata.
- `401` → jawaban sampai, kunci tidak berlaku. Ini bukti "mati", bukan bukti "alat gagal" — catat latensi
  (biasanya 100-250 ms ke OpenAI/Anthropic).
- `403` → jalur IP ditolak (geo/WAF). Bukan kunci salah: ulangi lewat `--proxy`.
- `429` → hidup tapi kena limit. **Hentikan batch**; lanjutkan setelah jeda, dan jangan naikkan paralel.
- `0`/timeout → tidak ada balasan. Bisa proxy mati, DNS, atau jalur diblokir.

## Dua kelas "kunci hidup tapi tak bisa dipakai"
Ini yang paling sering disalahartikan sebagai "kunci mati". Keduanya hanya kelihatan kalau diuji dengan
permintaan yang benar-benar menilai:
- **spend limit habis** (Venice/OpenAI org): `/models` balas 200, tapi `chat/completions` balas
  `{"error": "... USD spend limit exceeded ..."}`. Verdict yang benar: kunci SAH, hak belanja habis.
- **kuota/limit rate**: 429 pada generasi walau `/models` 200.

Konsekuensi untuk laporan: tulis "kunci hidup (/models 200), chat dibatasi <sebab>" — bukan "mati". Untuk
pemakaian sebagai otak agen, WAJIB uji 1 permintaan chat singkat sebelum dinyatakan siap dipakai.

## Decoy yang harus ditolak sebelum dikirim
- nilai dengan prefix gaya Stripe (`sk_live_`) tetapi tanda hubung (`sk-live-`) dan panjang seragam 56
- nilai tanpa prefix sama sekali (48 char telanjang) — bukan bentuk OpenAI mana pun
- kumpulan nilai yang panjangnya identik semua (mis. 970 x 56): pola generator, bukan kumpulan kunci

## Pola bentuk yang jangan dipakai (terlalu longgar)
```
^sk-(proj-)?[A-Za-z0-9_\-]{20,}$        # meloloskan sk-live-<48> -> ikut dikirim ke vendor
```
Perketat dengan panjang persis + struktur badan, dan uji regex pada contoh decoy sebelum dipakai.
