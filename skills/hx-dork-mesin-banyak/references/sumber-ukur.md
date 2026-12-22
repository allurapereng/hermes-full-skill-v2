# Mesin pencarian & indeks — diukur 2026-12-20 dari VPS

Semua angka dari satu putaran `requests.get` paralel 8 dengan UA Chrome biasa, query `x402 facilitator`.

| Mesin | URL pola | Status | Ukuran | Waktu | Catatan |
|---|---|---|---|---|---|
| bing | `https://www.bing.com/search?q=<q>` | 200 | 121 KB | 471 ms | dork `site:`/`intitle:`/`inurl:` jalan |
| marginalia | `https://search.marginalia.nu/search?query=<q>` | 200 | 37 KB | 1202 ms | indeks independen, bagus untuk hal niche |
| searx.be | `https://searx.be/search?q=<q>&format=json` | 200 | 11 KB | 435 ms | agregator 70+ mesin; tidak semua instance hidup |
| hn-algolia | `https://hn.algolia.com/api/v1/search?query=<q>` | 200 | 30 KB | 381 ms | JSON bersih, tanpa kunci |
| npm-search | `https://registry.npmjs.org/-/v1/search?text=<q>&size=20` | 200 | 5 KB | 192 ms | pencarian paket |
| hf-models | `https://huggingface.co/api/models?search=<q>&limit=20` | 200 | 1,7 KB | 137 ms | model/dataset/spaces (ada `/api/spaces?search=`) |
| wayback-cdx | `http://web.archive.org/cdx/search/cdx?url=<domain>&limit=20&output=json` | 200 | 0,3 KB | 374 ms | URL historis; `matchType=domain` untuk se-domain |
| github-repos | `https://api.github.com/search/repositories?q=<q>&per_page=20` | 200 | 19 KB | 471 ms | code search butuh token, 10/menit |
| urlscan | `https://urlscan.io/api/v1/search/?q=domain:<d>` | 200 | 0,1 KB | 687 ms | kosong = belum ada scan |
| ddg-html | `https://html.duckduckgo.com/html/?q=<q>` | 202 | 15 KB | 451 ms | CHALLENGE (body tantangan, bukan hasil) |
| ddg-lite | `https://lite.duckduckgo.com/lite/?q=<q>` | 202 | 15 KB | 457 ms | sama |
| mojeek | `https://www.mojeek.com/search?q=<q>` | 403 | — | — | blokir UA/datacenter |
| reddit | `https://www.reddit.com/search.json?q=<q>` | 403 | — | — | butuh UA/API OAuth |
| otx | `https://otx.alienvault.com/api/v1/...` | 403 | — | — | butuh kunci |
| crt.sh | `https://crt.sh/?q=%25.<domain>&output=json` | 404 | — | — | query persen harus benar; lihat catatan |

## Aturan pakai
- Satu mesin 1 request/detik (Bing 1/2 dtk); paralel hanya LINTAS mesin (maks 5-8).
- `202` bukan sukses (DDG). Wajib periksa isi, bukan kode status.
- Untuk dork `site:`/`intitle:` pakai Bing (satu-satunya yang membalas 200 dengan sintaks penuh pada uji ini).
- Wayback CDX lebih cepat dari crawl; pakai untuk daftar URL lama tanpa limit harian.
- GitHub code search tetap token-limited 10/menit (token `/root/.secrets/gh-allura.key`).