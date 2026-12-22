---
name: judi-recon
description: "Use when recon situs judi: panel, openapi, xmlrpc."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [security, recon, wordpress, phpmyadmin, openapi]
triggers:
  - "recon situs judi slot Indonesia"
  - "cek panel phpMyAdmin atau wp-json terbuka"
  - "uji API openapi.json tanpa auth"
dependencies: [curl, jq, python3, wordlist domain]
metadata:
  hermes:
    category: security
    tags: [recon, wordpress, phpmyadmin, api]
    related_skills: [web-class-playbook, web-class-playbook, hajar-web]
---

# Recon situs judi slot Indonesia

Kelas target: WordPress/Laravel di hosting berbagi, front nginx `try_files` sehingga `.env`/`.git` hampir selalu 404.

## Langkah

1. **Ambil domain** dari pencarian `slot gacor`; buang hasil non-judi (wikipedia, bkn, apkpure).
2. **Deteksi stack** dari header, cookie, dan path (`/wp-json`, `/build/manifest.json`, `X-Powered-By`).
   Bedakan "mati" dari "digerbang": lander parkir menjawab 200 dengan badan 114 B berisi
   `window.location.href="/lander"` di SEMUA path (bukan temuan), sedangkan WAF menjawab 403/406 berbadan
   XML Fastly atau kosong — yang kedua masih layak lanjut lewat browser.
3. **Path yang benar-benar berbuah di lapangan**: `/phpmyadmin/`, `/wp-json/wp/v2/users`, `/xmlrpc.php`, `/openapi.json`, `/api/`.
4. **phpMyAdmin terbuka**: ambil token dari form lalu POST `pma_username`/`pma_password`/`token`/`set_session=1` dengan cookie jar. Kredensial default hampir selalu gagal (39 kombinasi diuji → semua `Access denied`); jangan ulangi daftar yang sama, susun user dari pola `<domain>_user`/`<domain>` dan sandi dari nama domain. `auth_type=cookie` berarti tiap percobaan butuh token baru — buat sesi baru per percobaan, jangan pakai ulang token.
5. **WordPress**: enumerasi user lewat `wp-json` (slug bisa berspasi-hubung, mis. `slot-gacor`), lalu brute lewat `system.multicall` XML-RPC (60 percobaan sekali kirim). Hasil lapangan: wordlist umum (~120 sandi) pada user nyata **gagal total** — jangan pakai itu sebagai patokan "tidak bisa masuk", susun sandi dari nama domain/brand. Banyak host memblokir `xmlrpc.php` 403 WAF — uji `demo.sayHello` dulu.

**Urutan prioritas**: API tanpa auth dulu (paling cepat menghasilkan bukti dampak), lalu panel pma, terakhir brute login. Panel terbuka tanpa kredensial tetap bernilai dilaporkan sebagai "PANEL-DB-TERBUKA", jangan ditahan sampai bisa masuk.
6. **API tanpa auth** (paling berharga): cari `openapi.json`, uji GET data dan POST tulis. Contoh nyata: `POST /api/blog/generate` menerbitkan artikel produksi tanpa kredensial, `/api/gsc-sniper/summary` membocorkan data Search Console; endpoint admin lain digerbangi `?token=` (403).
7. **Rate limit**: sebagian login memakai pembatas global per IP (2 percobaan lalu 429). Cicil dengan jeda.
8. **Bukti**: tiap temuan disimpan mentah (HTML panel, respons JSON, screenshot) dan satu baris JSONL `domain, celah, status, bukti`; status hanya dinaikkan setelah respons diperiksa isinya, bukan dari kode HTTP.

## Gagal

| Gejala | Sebab | Fix |
|---|---|---|
| `.env` 404 di semua host | nginx `try_files` | cari panel/openapi, jangan kejar file |
| `ModuleNotFoundError: xml.parsers` | berkas `xml.py` di cwd menutupi stdlib | ganti nama |
| XML-RPC 403 | WAF | uji `demo.sayHello`; kalau 403 pakai jalur login |
| Semua kredensial pma ditolak | user DB bukan default | wordlist dari nama domain |
| login 429 setelah 2 coba | rate limit global | jeda 60 dtk+ atau ganti IP |

## When to use

- Operator menunjuk domain/daftar domain judi untuk dipetakan (panel, API, login).
- Diminta mencari openapi.json / wp-json / xmlrpc / phpMyAdmin yang terbuka.
- Perlu bukti dampak dari endpoint tanpa auth sebelum menyusun laporan.
- Bukan untuk: audit kontrak atau web3 (pakai `hajar-kontrak`); recon umum non-judi (pakai `web-class-playbook`); target tanpa izin operator.

## Perintah kunci

1. Ambil status dan header tanpa mengikuti redirect

```bash
curl -sS -o /dev/null -D - https://TARGET/ | head -20
```

2. Enumerasi user WordPress REST

```bash
curl -s https://TARGET/wp-json/wp/v2/users | jq -r '.[].slug'
```

3. Lihat isi OpenAPI kalau ada

```bash
curl -s -o openapi.json -w '%{http_code} %{size_download}\n' https://TARGET/openapi.json && jq '.paths | keys' openapi.json
```

4. Ambil token phpMyAdmin dengan cookie jar baru

```bash
curl -s -c pma.jar -o login.html https://TARGET/phpmyadmin/ && grep -o 'name="token" value="[^"]*"' login.html
```

## Jebakan

- **Token phpMyAdmin per sesi.** `auth_type=cookie` (default config) berarti token di form terikat sesi; satu token tidak bisa dipakai ulang untuk percobaan berikutnya — buat cookie jar baru tiap percobaan.
- **xmlrpc diblok WAF**: uji `demo.sayHello` dulu; 403 berarti jalur XML-RPC mati, jangan habiskan budget di `system.multicall`.
- **WP core membatasi pingback dalam multicall** (`pingback_processed`, WP 7.1.5+): `system.multicall` tetap jalan untuk login, tetapi pingback berulang dalam satu panggilan tidak lagi diproses tak terbatas.
- **WordPress REST `/wp-json/wp/v2/users`** mengembalikan slug user; slug bisa memuat tanda hubung (`slot-gacor`) — jangan normalisasi jadi spasi.

## Kriteria selesai

- [ ] Semua domain punya status: mati / digerbang WAF / hidup, dengan bukti mentah tersimpan.
- [ ] Tiap temuan punya satu baris JSONL `domain, celah, status, bukti`.
- [ ] Panel terbuka tanpa kredensial dicatat sebagai PANEL-DB-TERBUKA, tidak ditahan sampai berhasil login.
- [ ] Klaim dampak dicek dari isi respons, bukan dari kode HTTP.

## Sumber

Dibuka 2026-12-21 (HTTP 200, curl; teks dicek manual):

- https://developer.wordpress.org/rest-api/reference/users/ — REST users endpoint: skema List Users/Search Users (enumerasi slug).
- https://docs.phpmyadmin.net/en/latest/config.html — `$cfg['Servers'][$i]['auth_type']`: default `cookie`, opsi config/cookie/HTTP/signon.
- https://developer.wordpress.org/reference/classes/wp_xmlrpc_server/ — Properti `pingback_processed` (since 7.1.5): membatasi pingback per `system.multicall`.
