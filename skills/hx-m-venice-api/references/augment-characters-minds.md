# Augment, karakter, Minds

## `/augment/search`

`{query (1–400 char, lebih = 400), limit 1–20 (default 10), search_provider}`.

| Provider | Retensi | Hasil | `content` |
|---|---|---|---|
| `brave` (default) | zero-retention | ≤10 | snippet |
| `google` | anonim lewat Venice | ≤5 | ringkasan/markdown halaman, dipotong |
| `exa` | zero-retention | sampai `limit` | highlight relevan ≤10.000 char (120.000 ÷ limit bila limit >12) |

`limit` di atas cap provider tak berpengaruh. Hasil tanpa snippet dibuang; tanpa hit tetap `200` + `results: []` (ditagih). `date` bisa string kosong. Pilih `exa` untuk riset/kode atau hasil yang langsung masuk prompt. 60/min.

## `/augment/scrape`

`{url}` → `{url, markdown, …}`. URL X, Reddit, privat/internal ditolak `400`. Untuk pipeline search+read, umpankan `results[*].url` ke sini (60/min).

## `/augment/text-parser`

Multipart `file` (PDF/DOCX/XLSX/PPTX/TXT/MD, ≤25 MB) → teks/markdown; XLSX jadi tabel markdown. Gagal parse/PDF terkunci → `500`/`400`, tak ditagih.

Pola: dokumen → parser → `text` ke chat + pertanyaan; riset → search → scrape → chat; ekstraksi data → tabel markdown + `response_format: json_schema`; review kode → kirim source langsung.

## `/characters` (Preview, Bearer saja)

`GET /characters?search=&categories=&tags=&modelId=&isAdult=&isPro=&isWebEnabled=&sortBy=&sortOrder=&limit=&offset=`
`search` ≤200 (`#Tag` → `%23Tag`), array ≤20 item, `limit` 1–100, `offset` ≥0. `sortBy` yang sekaligus menyaring: `featured`, `highlyRated` (≥2 rating), `highlyRatedAndRecent` (≥1 rating ≥3); yang hanya mengurutkan: `highestRating`, `ratingCount`, `imports`, `mostRecent`. `isAdult` **eksklusif**; akun ber-filter mature tak pernah menerima adult. Tanpa total — lakukan page sampai hasil < `limit`.

Objek: `id` (UUID), `slug` (pakai sebagai `character_slug`), `name`, `description?`, `photoUrl?`, `shareUrl?`, `author`, `tags[]`, `featured`, `adult`, `webEnabled`, `modelId` (saran), `stats{averageRating,imports,ratingCount,ratingSum}`, timestamp.

`GET /characters/{slug}` → `{object:"character", data}`; `404` bila tak ada/tak disetujui/hidden/adult dengan filter mature. `GET /characters/{slug}/reviews?page=&pageSize=` (≤100) → `pagination`, `summary`, `data[]` (`rating` 1–5, `message?`, `locale?`, `isOwner`), header `x-pagination-*`.

Pakai di chat: `venice_parameters.character_slug` (slug tak dikenal `404`; prompt Venice tetap disisipkan kecuali karakter punya system prompt sendiri atau `include_venice_system_prompt:false`). `modelId` karakter bisa Pro-only/offline → tangani `404 "Specified model not found"`, `401 "only available to Pro users"`, `503` lalu ganti model.

## Minds (web, bukan API)

`https://venice.ai/minds` — tiga tab: Mind Market, My Minds, Earnings. `api.venice.ai/api/v1/agents*` = `404`; fetch langsung ke `outerface.venice.ai` = `403 "Programmatic use … forbidden"` → harus browser nyata (`browser_exec`) + sesi login.

Langkah: buka `/minds`, tunggu hidrasi, baca `innerText` (ulangi sekali setelah 3 s bila kosong); bila berisi, kumpulkan kartu lewat `js()` panjang → `daftar.json`; buka `/minds/<slug>`, salin instruksi+model+parameter verbatim; jadikan skill terpisah dengan `When to Use`/`Aturan keras`/`Format output`; jalankan gerbang; catat di `HASIL.md` (slug, jumlah karakter, status).

Bedakan "kosong nyata" (`No Minds match "<kata>"`) dari "belum termuat" (diam). Path `/minds/market` = "Mind not found"; detail di `/minds/<slug>`. Berbayar: catat harga, jangan sebar isinya.
