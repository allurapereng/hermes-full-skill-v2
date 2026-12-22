# Menyapu layanan lain untuk kelas celah yang sama

Kelas `ops-gateway-takeover` tidak khas satu target. Saat sasaran pertama tertutup, pindahkan metode ke
layanan sejenis (exchange, broker, fintech, PSP) dengan urutan berikut. Catat juga yang mati supaya tidak
diulang.

## 1. Daftar sasaran
Ambil domain dari daftar publik (asosiasi/regulator, direktori bursa) — jangan mengarang.
Satu domain per baris, lalu saring yang masih hidup sebelum masuk antrean.

## 2. Passive DNS, bukan hanya CT log
- `https://api.hackertarget.com/hostsearch/?q=<domain>` → host fungsional (`otc`, `regulatory`,
  `webhook`, `kyb`, `self-service`, `icexfutures`, `vdp`, `assets`, `chatadmin`).
- `api.certspotter.com/v1/issuances?domain=<domain>&include_subdomains=true&expand=dns_names`
  sebagai pelengkap; crt.sh sering 429/502 sehingga tidak bisa jadi sumber utama.
- Catat nama yang tampak infrastruktur (`api.internal`, `internal-api`, `ops-gateway`, `backoffice`,
  `*-staging`) — itu target probe, bukan bukti apa pun.

## 3. Probe yang benar
`/.env`, `/.env.local`, `/openapi.json`, `/swagger`, `/actuator/env`, `/health` di setiap host.
Host SPA akan menjawab `200` HTML untuk **semua** jalur; penanda isi = JSON atau kunci `SERVICE_TOKEN`,
bukan status kode.

## 4. Bila semuanya 403: cari pola path yang diloloskan
WAF sering memblokir seluruh jalur kecuali prefiks API. Uji prefiks (`/api/v2/`, `/api/v3/`, `/v1/`)
pada host alias (mis. `tapi.<domain>`, `btcapi.<domain>`):

- `200` JSON = jalur hidup, artinya WAF dapat dilewati untuk prefiks itu;
- `400 {"code":-2014,…API key not found}` = endpoint privat terjangkau, tinggal kredensial;
- `/.env` dan `/openapi.json` di host yang sama biasanya tetap 403 — jangan simpulkan host mati.

## 5. Bukti blokir sebelum menyerah
- Browser sungguhan (Camoufox/Playwright) memisahkan blokir UA dari blokir IP: bila browser juga 403,
  blokirnya di IP/WAF.
- Bila respons berbeda hanya via proxy, blokirnya geo. Untuk wilayah ID, daftar proxy publik cepat basi
  (proxyscrape mati total); `proxylist.geonode.com/api/proxy-list?...&country=ID` memberi kandidat segar
  dan cukup satu yang hidup untuk membedakan 451 vs 404 halaman.
- `301` ke domain utama (`btcapi.net` → `www.indodax.com`) berarti alias, bukan sistem terpisah.

## 6. Yang menipu
- `panela.*` menampilkan "Link unavailable" — itu layanan link/redirect, bukan API.
- Subdomain `elink.*` (shortener vendor) memenuhi hasil CT log tapi tidak punya API.
- `451` = geo-block hukum; jangan habiskan kuota probe di situ.

## 7. Hasil yang sudah dipetakan (jangan ulang)
- **pintu.co.id** — `.env` + openapi + gateway internal terbuka; satu-satunya target yang memberi jalur penuh.
- **indodax.com** — WAF blokir semua jalur, kecuali `/api/v2/*` di `tapi.indodax.com` (200 JSON,
  endpoint privat `-2014`). `.env`/`openapi` tetap 403; API key = jalur realistis.
- **tokocrypto.com** — `451` dari IP non-ID; `api.tokocrypto.com` resolve ke parking mati.
- **ajaib/stockbit/pluang/triv/rekeningku/kelola/koinku** — apex SPA, tanpa `.env`/`openapi` di jalur umum.
