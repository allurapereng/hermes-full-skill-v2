# Sumber: perintah persis dan status terukur

Diukur dari VPS ini 2026-11-30. Kolom "hasil" = keluaran nyata `harvest.py --uji`.

## 1. arXiv (paper keamanan)

```bash
curl -sL -A "<UA browser>" \
 'https://export.arxiv.org/api/query?search_query=cat:cs.CR&sortBy=submittedDate&sortOrder=descending&max_results=15'
```
Hasil: **15 item, 0,13 dtk**, terbaru 2026-11-27T18:12Z.
Catatan: `http://` membalas **301** → wajib `-L`. Kategori lain yang berguna:
`cs.CR` (keamanan), `cs.LG` (ML), `quant-ph` (kriptografi kuantum).

## 2. CISA KEV

```bash
curl -sL -A "<UA>" 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json'
```
1,9 MB · 40 item terbaru dipakai · 0,3 dtk. Field penting: `cveID`,
`vendorProject`, `product`, `dateAdded`, `knownRansomwareCampaignUse`.

## 3. GitHub Advisories

```bash
curl -sL -A "<UA>" -H 'Accept: application/vnd.github+json' \
 'https://api.github.com/advisories?per_page=30'
```
Hasil hari ini: **200, 30 item** tanpa token. Dulu (2026-11-06) endpoint ini
membalas 403 rate-limit. Artinya: kesehatan sumber berubah-ubah — catat, jangan
menyimpulkan permanen. Tanpa token batasnya 60 permintaan/jam per IP.

## 4. Mailing list & blog (RSS/Atom)

| URL | Hasil |
|---|---|
| `https://seclists.org/rss/oss-sec.rss` | 15 item, terbaru hari ini |
| `https://seclists.org/rss/fulldisclosure.rss` | 15 item, terbaru 19 Nov |
| `https://www.cisa.gov/cybersecurity-advisories/all.xml` | 30 item (UA browser wajib) |
| `https://googleprojectzero.blogspot.com/feeds/posts/default` | 10 item, **302** → `-L` |
| `https://blog.trailofbits.com/feed/` | 20 item, **301** → `-L` |

## 5. Exploit-DB (DataTables JSON)

```bash
curl -sL -A "<UA>" -H 'X-Requested-With: XMLHttpRequest' \
 'https://www.exploit-db.com/search?draw=1&start=0&length=25&order%5B0%5D%5Bcolumn%5D=0&order%5B0%5D%5Bdir%5D=desc'
```

- Sukses: `{"draw":1,"recordsTotal":49450,...}` (2,6 KB untuk `length=5`,
  12,9 KB untuk 25, 26,1 KB untuk 50).
- Tanpa header `X-Requested-With`: balasan **HTML 187 KB** (bukan JSON).
- `urllib` (HTTP/1.1) membalas **500** pada URL yang sama yang curl dapat 200 —
  karena itu `harvest.py` memakai curl untuk sumber ini.
- Setelah ~6 permintaan cepat: `{"message":"Server Error"}` (33 byte).
  Jeda 4–5 detik menyembuhkan untuk beberapa permintaan; burst berikutnya
  membatasi lagi selama beberapa menit. Jangan ganti UA/IP — itu menutupi sebab.

## 6. OSV.dev (lookup, bukan feed)

```bash
curl -s -X POST -H 'Content-Type: application/json' \
 -d '{"package":{"name":"lodash","ecosystem":"npm"}}' https://api.osv.dev/v1/query
```
Hasil: 10 vuln untuk `lodash:npm` (GHSA-29mw-wpgm-hmr9, GHSA-35jh-r3h4-6jhm, …).
OSV tidak punya "feed terbaru global"; pakai untuk **memeriksa** paket yang kita
punya, bukan untuk menemukan berita.

## 7. Yang mati / berubah (catat, jangan diulang tiap hari)

| Sumber | Status 2026-11-30 |
|---|---|
| `rekt.news/rss/` | 500 (400 byte halaman error) |
| `l2beat.com/blog/rss.xml` | 404 |
| `feeds.reuters.com/reuters/worldNews` | DNS mati |
| `raw.githubusercontent.com/DeFiHackLabs/DeFiHackLabs/main/README.md` | 404 (path berubah) |
| `raw.githubusercontent.com/sindresorhus/awesome/main/readme.md` | 200 (78 KB) — raw masih hidup untuk path yang benar |
| `github.com/advisories` | 200 HTML 223 KB — dibaca manusia, bukan diparse |

## 8. Aturan operasional

1. Selalu `-L` (curl) dan UA browser.
2. Satu cookie jar per proses (`http.cookiejar`) untuk situs ber-CSRF.
3. Jeda minimal 4 detik antar permintaan ke Exploit-DB; batas per-IP nyata.
4. Simpan `fetched_at` + URL final, bukan URL feed.
5. Kalau satu sumber gagal 3 hari berturut-turut, ganti — jangan biarkan
   kesehatan laporan turun karena satu sumber mati.
