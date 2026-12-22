# Recon jahat saat API tertutup

Dipakai ketika jalur sandbox/API resmi habis. Sasarannya bukan halaman toko, tapi jejak internal yang ditinggalkan halaman itu sendiri.

## Tangga IP saat WAF menolak

Urutannya: IP sendiri → proxy publik negara target → proxy residensial → proxy operator. Jangan melompat ke kesimpulan "mustahil" sebelum dua tingkat pertama dicoba.

Panen proxy residensial dari daftar publik lebih produktif daripada proxyscrape datacenter: repo seperti `solproxy/sol-free-proxy-list` memuat `residential.txt` ratusan baris. Saring dengan dua gerbang, bukan satu:

1. **HTTPS asli**: `urllib`/`curl` ke `https://api.ipify.org` lewat proxy. Gagal TLS `self-signed certificate in certificate chain` = MITM, buang.
2. **ASN**: klasifikasi IP keluar via `http://ip-api.com/json/<ip>?fields=countryCode,isp,hosting`. `hosting=true` = datacenter (tidak menolong WAF); simpan yang residensial dan negara yang cocok.

Simpan hasil lolos ke berkas JSONL (`proxy`, `ip`, negara, ISP) supaya tidak menguji ulang. Proxy gratis berumur pendek: begitu satu lolos halaman WAF, langsung pakai di percobaan yang sama, jangan disimpan untuk nanti.

Cek dulu apakah proxy operator sudah tersimpan (`/root/.secrets/proxy-utama.txt`, format `host:port:user:pass`). Bila relay `gost` di `127.0.0.1:1081` ada, uji dulu dengan `curl --socks5-hostname 127.0.0.1:1081 https://api.ipify.org`; balasan SOCKS5 `User was rejected` berarti kredensial/rotasi, minta kredensial baru — bukan alasan mengganti target.

## Allowlist CORS = peta host internal

Halaman utama sering memuat daftar origin yang diizinkan (header CORS, konfigurasi `postMessage`, tag manager). Ambil HTML penuh lalu sisir pola `*.<domain>`:

```bash
curl -s "https://target/" -H 'User-Agent: Mozilla/5.0 Chrome/131.0' -o /tmp/home
wc -c /tmp/home
grep -oE ".{50}\*\.[a-z0-9.-]*\.(com|net|io).{50}" /tmp/home
```

Yang dicari: `qa*.`, `dev*.`, `commerce*.`, `staging*`, `rde-*`, `storybook*`, domain kandidat lain (`*.bhn.cards`). Host di allowlist hampir selalu host aplikasi nyata dan lingkungan QA/pre-prod.

## Subdomain pasif

`https://crt.sh/?q=%25.<domain>&output=json` lalu saring prefiks `admin|api|stage|staging|dev|sandbox|partner|portal|b2b|internal|beta|test|uat`. Ambil yang tidak berwildcard, resolusi DNS, probe. Sertifikat sering memuat nama yang tidak ada di DNS (lihat bawah).

## Baca kode halaman, bukan cuma status

- SPA/AEM menjawab 200 untuk semua path dengan HTML shell; status 200 bukan bukti.
- Bundel JS memuat nama vendor dan header yang dipakai. Contoh: klien CIF memakai header `Store`/`storeView` → stack **Magento** → endpoint GraphQL dicari di host commerce, bukan di host konten.
- Bundle `.map` (bila ada) memberi nama modul dan rute internal.

## Arti kode yang sering disalahartikan

| Jawaban | Arti | Tindakan |
|---|---|---|
| 403 XML/`cmsg`/Fastly | WAF, bukan 404 | lewat browser/cookie, jangan ganti path |
| 406 dengan badan kosong | aturan WAF pada `Accept`/header | coba header browser lengkap, lalu browser |
| 596 "Service Not Found" + cert `CN=mashery.com` | gateway Mashery, host tidak cocok cert, rute butuh *service path* + apikey | `curl -k`, cari nama service di aplikasi lama, jangan tebak path acak |
| 000 (timeout TCP) padahal DNS ada | port diblokir dari IP ini (sering Akamai) | pindah ke proxy/egress, bukan ubah SNI |
| NXDOMAIN tapi ada di sertifikat | nama hanya untuk cert/SNI, tanpa A record | lewati, jangan ulang berkali-kali |
| 200 untuk semua path | lander/SPA | periksa ukuran dan isi (lander biasanya <200 B skrip redirect) |

## Berkas bocor yang layak ditebak

`/.env`, `/.git/config`, `/backup.zip`, `/db.sql`, `/phpinfo.php`, `/actuator/env`, `/server-status`, `/telescope`, `/graphql`, `/swagger.json`, `/config.json`, `/.DS_Store`.

Untuk `.env` dan `.git` wajib periksa isi: badan diawali `KEY=` atau `[core]` baru dianggap bocor; HTML SPA panjang berarti fallback.

## Urutan kerja

1. HTML utama → allowlist CORS dan host internal.
2. crt.sh untuk domain yang sama → prefiks admin/qa/dev.
3. Probe path sensitif di host internal saja (bukan host toko).
4. Host yang di-WAF dibuka lewat browser; host yang timeout lewat proxy.
5. Simpan setiap temuan sebagai baris `host, path, kode, tanda` di berkas kerja supaya tidak diuji ulang.
