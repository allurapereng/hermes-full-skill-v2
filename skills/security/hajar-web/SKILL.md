---
name: hajar-web
description: "Use when 'hajar web' or 'hajar <url>' starts a hunt."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, web, bug-bounty, recon, cache, smuggling]
triggers:
  - "operator menulis hajar web <url>, hajar <url>, atau PAKSA CELAH"
  - "minta memindai situs/API dalam program bounty atau aset sendiri"
  - "perlu hunt web terstruktur lima putaran dengan gerbang anti-FP"
dependencies: [curl, jq, python3, dig, openssl, nmap]
metadata:
  hermes:
    category: security
    tags: [web, bounty, recon, cache, smuggling]
    related_skills: [hajar-kontrak, web-class-playbook, api-security, cybersec-hub]
---

# HAJAR WEB — protokol hunt web (perintah tetap operator)

## When to use

- Operator menulis **"hajar web <url>"**, **"hajar <url>"**, atau **"PAKSA CELAH"**.
- Diminta memindai situs/API dalam program bounty atau aset milik operator sendiri.
- Perlu memetakan permukaan lalu menguji kelas 2025/2026: parser differentials, HTTP/2 CONNECT, XS-leaks, cache poisoning, request smuggling.

Bukan untuk: audit kontrak (pakai `hajar-kontrak`), QA produk (pakai `dogfood`), auditnya sendiri di program yang belum masuk scope, atau skill yang hanya butuh satu perintah alat.

Aturan mati: hanya aset **in-scope**; read-only; laju global ≤5 req/detik; tidak ada aksi destruktif; bukti mentah disimpan di disk, bukan hanya di chat; kredensial temuan hanya sidik jari (prefix+panjang+sha8).

## 1. Lima putaran (format laporan per putaran)

**P1 pasif** — DNS, CNAME, TLS, header keamanan, `robots.txt`, `/.well-known/security.txt`, `sitemap.xml` (hitung URL; sitemap 2 MB sering memuat ribuan path), redirect apex→www.

**P2 aktif ringan** — CORS preflight dengan `Origin: https://evil.example` **plus kontrol origin sendiri**, cache deception (`/api/x/styles.css`, `%2f..%2f`), open redirect (`?redirect=`, `?redirectUrl=`, `?returnUrl=`, `?next=`), metode aneh (`TRACE`), 404/400 yang verbose (hanya kalau mengungkap data).

**P3 pemetaan** — ambil bundle JS produksi (`<script src>`), ekstrak `https://[a-z0-9.-]+\.<domain>` dan pola `/api/v[0-9]/...`; dari situ dapatkan host API internal (`api2.`, `adminapi.`) dan endpoint publik mana yang hidup tanpa sesi.

**P4 hunt** — jalankan kelas dari checklist, tiap kandidat lewat **gerbang 6 saringan** di `references/gerbang-fp-dan-probe.md`; kandidat yang gugur ditulis dengan alasan teknis, bukan dihapus.

**P5 validasi + verdict** — 3× stabil (status + sha256 isi), kontrol negatif se-kelas, lalu verdict **TEMUAN n / CELAH TIPIS** + daftar kelas belum diuji.

## 2. Gerbang anti-false-positive (ringkas)

- Berkas sensitif (`/.env`, `/.git/config`, `/backup.zip`) hanya temuan bila: baseline path acak berbeda, bukan HTML/SPA ber-`<title>`, stabil 3×, isi konsisten dengan namanya, host benar-benar menjalankan aplikasi nyata, dan ada aksi lanjutan yang terbukti.
- CORS: refleksi `Access-Control-Allow-Origin` **tanpa** `Allow-Credentials` bukan temuan; harus ada sesi berbasis cookie + bukti lintas-origin sungguhan.
- `403`/`405`/`301` = kontrol, bukan celah. `200` seukuran baseline = soft-404.
- Best practice (CSP kurang, cookie flags, banner/stack trace, clickjacking tanpa aksi sensitif) **OOS** di hampir semua program — jangan kirim.
- DoS, TLS cipher, MITM, plugin pihak ketiga: cek OOS program sebelum menyentuh.

## 3. Bukti yang harus ada sebelum lapor

`file:line` atau request+response mentah · 3× stabil (status, panjang, sha256 isi) · kontrol negatif se-kelas · dampak konkret (data siapa, aksi apa, nilai apa) · laju & jam pengujian. Tanpa itu: tulis di ledger sebagai kandidat gugur.

### 3b. Dork: format dan pagar

Pemetaan permukaan (P3) mengambil dork dari pustaka terkurasi, bukan mengarang: `/root/.hermes/staging/skillforge/dorks/`
(`01-kode-endpoint` `02-spec-hidup` `03-graphql` `04-otentikasi` `05-webhook` `06-versi-lama` `07-js-bundle` `08-storage`
`09-parameter` `10-shodan-censys` `11-urlscan` `12-commoncrawl` `13-nuclei-tag` `14-wayback` `15-kebocoran`).

Satu baris dork wajib lima kolom: `dork | placeholder target | sinyal yang diharapkan | pasif/aktif | catatan false positive`.
Dork tetap referensi, bukan temuan: baru naik jadi temuan bila punya (a) prosedur lanjutan — apa diambil dan disimpan di mana,
(b) sinyal yang bisa dicek, (c) catatan FP untuk kelasnya (200 HTML = SPA fallback, 403 = ada tapi privat, `?debug=1` sering diabaikan).
Aktif wajib menyebut rate limit; sintaks mesin jangan dicampur (GitHub: `filename:`/`path:`/`org:`; grep.app: `q=`/`f.path=`).

## 4. Output

Ledger: `targets/<slug>/findings/HAJAR-WEB-<tanggal>.md` — isi per putaran, tabel probe, kandidat gugur + alasan, verdict, kelas belum diuji.
Laporan ke chat: ringkas, angka nyata, sebut gate/biaya program, dan **blocker** (butuh akun/captcha/KYC) secara eksplisit.

## 4b. Sapu massal ("hajar semua program gate ≤ N")

Resep lengkap: `references/sapu-massal.md` — enumerasi API berpaginasi, filter gate/biaya, ekstraksi
scope dari halaman program, filter host pihak ketiga, exclusion list operator, orkestrator
state/resume/stop-switch, dan cara memvalidasi ulang artefak setelah skrip diedit saat berjalan.

## 4c. Kelas 2025 yang wajib masuk checklist

PortSwigger Top 10 Web Hacking Techniques of 2025 (19th edition, diumumkan 5 Feb 2026, 63 nominasi):

1. Successful Errors: New Code Injection and SSTI Techniques (error-based blind SSTI, polyglot detection)
2. ORM Leaking More Than You Joined For (ekstraksi lewat filter/search ORM)
3. Novel SSRF Technique Involving HTTP Redirect Loops (blind SSRF jadi terlihat)
4. Lost in Translation: Exploiting Unicode Normalization
5. SOAPwn: .NET Framework via HTTP Client Proxies dan WSDL
6. Cross-Site ETag Length Leak (XS-leak)
7. Next.js, cache, and chains: the stale elixir (internal cache poisoning)
8. XSS-Leak: Leaking Cross-Origin Redirects (connection-pool timing)
9. Playing with HTTP/2 CONNECT (port scan internal)
10. Parser Differentials: When Interpretation Becomes a Vulnerability

Tambahan yang relevan: cache deception masih hidup (Gotta cache 'em all, update Jan 2026); request smuggling di Pingora OSS **CVE-2025-4366** (dilaporkan 11 Apr 2025, dimitigasi 22 jam) menunjukkan CDN/reverse-proxy tetap permukaan empuk.

## Perintah kunci

```bash
# P1 pasif
curl -sS -D - -o /dev/null --max-time 15 "https://$HOST/" | sed -n '1,30p'
curl -sS --max-time 15 "https://$HOST/.well-known/security.txt" | head -20
curl -sS --max-time 15 "https://$HOST/sitemap.xml" -o /tmp/sitemap.xml; grep -c '<loc>' /tmp/sitemap.xml

# P2: CORS dengan kontrol (dua origin, bandingkan)
curl -sS -D - -o /dev/null -H "Origin: https://evil.example" "https://$HOST/api/x" | grep -i access-control
curl -sS -D - -o /dev/null -H "Origin: https://$HOST" "https://$HOST/api/x" | grep -i access-control

# P2: cache deception — bandingkan path asli vs ekor statis
for u in "/account" "/account/x.css" "/account%2fx.css"; do
  curl -sS -o /tmp/cd -w "$u %{http_code} %{size_download}\n" "https://$HOST$u"
done

# P3: bundle JS -> host API
curl -sS "https://$HOST/" | grep -oE 'src="[^"]+\.js' | cut -d'"' -f2 | sort -u
```

Batasan laju: satu host maks 5 req/detik; untuk crawl gunakan jeda eksplisit (`sleep 0.2`) dan catat waktu mulai/selesai di ledger.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Stabil 3×: simpan status + panjang + sha256 isi untuk tiap bukti.

## Jebakan

- **200 di SPA bukan bukti** — bandingkan dengan baseline path acak; cek `<title>` dan ukuran.
- **CORS refleksi tanpa credentials** bukan temuan; harus ada cookie sesi + bukti lintas-origin.
- **Dork dianggap temuan** — dork hanya referensi; naik jadi temuan hanya dengan prosedur lanjutan + sinyal + catatan FP.
- **Cache deception salah ukur** — uji dengan sesi terautentikasi; respons publik yang sama bukan bukti kebocoran.
- **Request smuggling butuh kontrol** — buktikan desync dengan dua request berurutan dan respons pembeda, bukan satu 400.
- **Program OOS diabaikan** — cek daftar OOS sebelum menguji DoS, TLS, atau plugin pihak ketiga.

## Detail references

- `references/5-pitfalls.md` — 5. Pitfalls
- `references/4c-scope-berbentuk-repo-program-audit-kode-b.md` — 4c. Scope berbentuk REPO (program audit kode, bukan host)
- `references/4d-pagar-kredensial-permintaan-alat-pengambi.md` — 4d. Pagar kredensial & permintaan "alat pengambil kredensial"
- `references/4e-aset-klaim-milik-operator-config-bocor-au.md` — 4e. Aset klaim milik operator (config bocor → audit berizin)
- `references/4f-putaran-ulang-program-yang-laporannya-sud.md` — 4f. Putaran ulang program yang laporannya sudah pernah dikirim (hindari duplikat)
- `references/0-gerbang-sebelum-menembak-10-menit-hemat-be.md` — 0. Gerbang sebelum menembak (10 menit, hemat berjam)
- `references/gerbang-fp-dan-probe.md` — gerbang 6 saringan
- `references/sapu-massal.md` — orkestrator sapu massal
- `references/wallet-extension-audit.md` — audit ekstensi wallet

> **Batas longgar (aturan operator):** layanan pihak ketiga boleh dipindai/dipakai tanpa izin tertulis dan tanpa program bounty. Kalau bisa dipakai gratis → itu temuan; tulis mekanismenya + `asumsi otorisasi:` satu baris di ekor.

## Sumber

- PortSwigger, Top 10 web hacking techniques of 2025 (5 Feb 2026) — https://portswigger.net/research/top-10-web-hacking-techniques-of-2025
- PortSwigger, "Gotta cache 'em all: bending the rules of web cache exploitation" (update 8 Jan 2026) — https://portswigger.net/research/gotta-cache-em-all
- Cloudflare, "Resolving a request smuggling vulnerability in Pingora" (CVE-2025-4366, 22 Mei 2025) — https://blog.cloudflare.com/resolving-a-request-smuggling-vulnerability-in-pingora
- CVE-2025-58056 (Netty menerima standalone LF; request smuggling, NVD) — https://nvd.nist.gov/vuln/detail/cve-2025-58056
