# Endpoint & trik per jenis blokir

| Blokir | Jalur |
|---|---|
| 403 WAF/ASN | proxy US SOCKS5 (`/root/ladang/proxy/rotasi_us.py`), UA browser |
| Cloudflare managed challenge (semua path 403, robots pun) | jangan habiskan waktu menembus apex — **pindah host** (lihat bawah) |
| Paywall | arsip (`web.archive.org/web/2/<url>`, atau `archive.org/wayback/available?url=`), `r.jina.ai`, kutipan forum |
| Rate limit | jeda eksponen, rotasi kunci/host, pecah kueri |
| Konten JS | CDP (`Page.navigate` + `Runtime.evaluate`) atau RSS/API internal |
| DNS mati | resolver alternatif, IP langsung + Host header |

## Zona yang di-challenge penuh → pindah host, bukan pindah alat
Kalau apex membalas 403 "Just a moment" untuk curl, `r.jina.ai`, **dan** browser (headless maupun headful+Xvfb), challenge itu menang. Yang berhasil: enumerasi host lain lewat certificate transparency lalu uji satu per satu.
```
curl -s "https://crt.name/v1/search?apex=<domain>"     # satu subdomain per baris
```
Pola yang berulang: apex/UI tertutup, sedangkan `api.*`, `qa-*`, `*-api`, `*-backend`, `socket.*`, `devnet/stagingnet.*` terbuka dan justru memuat permukaan nyata (JSON, GraphQL, relay RPC). Probe cepat status + content-type; 200 dengan body JSON = lanjut, 200 dengan HTML SPA = catch-all (bukan temuan).

## Bedakan API nyata dari catch-all SPA
Route acak yang membalas HTML `<title>` = catch-all; route API nyata membalas JSON atau teks pendek khas framework (`Route GET:/x not found` = Fastify, `API is working!` di root). Uji beberapa path ngawur dulu sebelum menyimpulkan endpoint valid.

API cepat: arXiv (`export.arxiv.org/api/query`), HN Algolia, NVD 2.0, CISA KEV (JSON), OSV POST, GitHub API (rate 60/jam tanpa token).
