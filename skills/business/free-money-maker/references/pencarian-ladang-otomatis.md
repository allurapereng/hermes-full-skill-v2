# Pencarian ladang otomatis — sumber, jebakan parsing, dan gerbang mutu

Dipakai oleh `/root/ladang-dana/pemburu.py`. Semua angka di bawah hasil pengukuran langsung dari VPS ini;
host berubah, jadi **ukur ulang per-sumber tiap kali mesin dihidupkan**, jangan percaya tabel ini selamanya.

## Tabel sumber (diukur; kolom "cara pakai")

| Sumber | Keadaan | Cara pakai & jebakan |
|---|---|---|
| **GitHub search API** `api.github.com/search/repositories` | hidup, tanpa token | Sumber terkaya. **`quote_plus`, JANGAN `quote`** — `quote('agent bounty')` mengubah spasi jadi `%2B` sehingga query dianggap literal dan hasilnya 0 (gejala: `total_count: 0` / tidak ada item, tanpa error). Ambil `homepage` repo, bukan `html_url` (lihat jebakan domain di bawah). |
| **HN Algolia** `hn.algolia.com/api/v1/search?query=` | hidup | Bagus untuk proyek yang sedang ramai. Query panjang + spesifik bisa balas 0 hit — gilir kata kunci pendek. |
| **Bing HTML** `www.bing.com/search?q=` | hidup, berisik | Tautan dibungkus: `bing.com/ck/a?...&u=a1<base64url>`. Dua langkah wajib: `html.unescape(isi)` DULU (tanpa itu `&amp;` membuat pola gagal), baru regex `[?&]u=a1([A-Za-z0-9_-]+)` + base64url-decode (pad `=` sampai kelipatan 4). Tanpa keduanya hasilnya 0 domain. Hasil generik (openai/ibm/britannica) — pakai daftar tolak domain. |
| **x402 bazaar** `api.cdp.coinbase.com/platform/v2/x402/discovery/resources` | hidup | Direktori API berbayar per-panggilan: sisi **pembayar**, bukan penerima. Berguna sebagai peta ekosistem, tapi jangan pernah dilaporkan sebagai ladang uang tanpa sinyal EARN. |
| **Feed agregat** `agent-bounty-feed.dailydollar.workers.dev/feed.json` | hidup | Menutup beberapa board sekaligus; item sering sudah tutup → verifikasi ke board asalnya. |
| DuckDuckGo `html` & `lite` | **mati** | Balas 202 (challenge), bukan hasil — jangan buang waktu mencoba varian URL. |
| Reddit `search.json` | **mati** | 403 untuk non-browser. |
| Searx instance publik | **tidak sahih** | Balas HTML, bukan JSON walau `format=json` diminta. |

## Jebakan yang paling mahal: domain hasil = host penampung

Filter "sudah dikenal" berbasis domain membuang SELURUH hasil GitHub karena `domain(html_url) == github.com`.
Akibatnya 20 hasil terbaik per putaran hilang, dan mesin tampak "tidak menemukan apa-apa".
Aturan: **kalau repo punya `homepage`, platform itu domain homepagenya**; repo tanpa homepage dilewati (itu kode, bukan platform).

## Gerbang mutu dua lapis (wajib, sebelum sebuah temuan dilaporkan)

1. **Skor teks** — `EARN` (bounty/task/job/gig/earn/reward/prize/submission/campaign/referral/quest/microtask/get paid)
   dengan bobot tinggi, `POS` (agent/api/usdc/payout/wallet/sdk/agentic) setengah bobot, `NEG` (kyc required/ssn/captcha/invite only/
   deposit/entry fee/interview) sebagai penalti. `EARN == 0` → tolak, jangan pernah dilaporkan.
2. **Verifikasi halaman** — ambil `/` kandidat: HTTP 200, TIDAK ada penanda `cf-turnstile|hcaptcha|recaptcha|arkose`,
   DAN halaman memuat minimal satu kata EARN. Ini yang membunuh derau mesin pencari.

Kandidat juga di-probe `/signup`, `/register`, `/agents`, `/api`, `/docs` untuk melihat apakah ada jalur agen (kunci API/sdk)
— bukan hanya formulir manusia. Probe maksimum beberapa kandidat per putaran supaya sopan ke situs orang.

## Skema baris registry (`REGISTRY.jsonl`, append-only, satu JSON per baris)

`{kunci, domain, url, judul, skor, alasan, sumber, status, waktu}` dengan `status` ∈
`kandidat` (lolos skor, belum diprobe) · `siap_diuji` (halaman lolos verifikasi) · `terhalang` (403/captcha) ·
`lemah` (tidak lolos skor atau halaman tidak bicara uang) · `temuan-agent` (hasil verifikasi manual sub-agent).
Dedup kunci = domain. Baris `lemah` tetap ditulis supaya putaran berikutnya tidak memeriksanya lagi — itu penghemat biaya,
bukan sampah.

## Uang dihitung hanya dari bukti sisi-platform

Ladang yang layak dikerjakan selalu punya salah satu: endpoint ledger/payout yang bisa dibaca (`/me/payouts`, tx hash),
skor publik yang naik, atau status `paid` di papan. "Sudah submit" bukan uang — jangan pernah mencatat pendapatan dari
keluaran CLI sendiri.

## Pola sub-agent pendamping (yang terbukti)

- **Satu anak = verifikasi keras kandidat:** untuk tiap domain, putuskan `bisa-agen` / `butuh-manusia` / `mati`
  dari bukti pengambilan nyata (status signup, ada-tidaknya jalur kunci API, cara payout, penanda captcha, syarat KYC).
  Tulis tabel ke `HASIL-VERIFIKASI.md`; yang lolos `bisa-agen` dikabari Telegram.
- **Satu anak = perluasan sumber:** cari direktori/awesome-list, repo dengan homepage, diskusi HN, dan resource x402
  yang punya sisi PENERIMA; verifikasi tiap temuan dan append ke registry dengan `status: temuan-agent`.
- Larang anak mengarang status: `tidak-pasti` + bukti jauh lebih berguna daripada verdict yang tidak bisa diaudit.
