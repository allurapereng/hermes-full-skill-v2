---
name: har-derived-api-client
description: "Use when membangun API client dari capture HAR."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [har, api, reverse, playwright, client, replay]
triggers:
  - situs tidak punya API publik tapi halaman memuat JSON
  - mau bikin CLI/client untuk sebuah website
  - rekam XHR jadi HAR lalu turunkan endpoint+client
  - replay request yang tadi berhasil di browser
dependencies: [python3, playwright, requests]
metadata:
  hermes:
    category: web-development
    tags: [har, api, reverse, playwright]
    related_skills: [reverse-api-engineer, browser-testing-with-devtools, page-agent]
---

# HAR-derived API client

Rekam XHR/fetch situs ke `.har`, turunkan endpoint, replay tanpa browser, lalu jadikan client.
Intinya: **satu capture, banyak replay** — bukan mengulang `browser_navigate` untuk kueri yang sama.

## When to use

- "Buat client untuk situs X" padahal tidak ada API publik — turunkan dari lalu lintas browser.
- Halaman jelas memuat JSON (autocomplete, feed, checkout, pencarian) dan ingin endpoint-nya sekali jadi.
- Sudah menangkap sesi lewat browser (lokal atau cloud/CDP) dan tidak mau menyewa browser lagi.
- **Bukan untuk:** situs yang halaman-nya server-rendered tanpa XHR (tidak ada yang diturunkan);
  scraping HTML biasa; menembus autentikasi — skill ini memakai sesi yang **sudah sah** Anda punya.

## Langkah kerja

1. **Pilih capturer yang cocok** — salah pilih = HAR kosong:
   - browser lokal yang dijalankan Hermes → `scripts/har_capture.py`
   - browser cloud/CDP yang sudah hidup (`/browser connect`, `BROWSER_CDP_URL`) → `scripts/har_capture_cdp.py`
2. **Rekam** dengan aksi yang benar-benar memicu XHR:
   ```bash
   python3 scripts/har_capture.py "https://en.wikipedia.org/wiki/Main_Page" /tmp/wiki.har \
     --action "fill:input[name=search]:dune messiah" --action "sleep:3" --wait 2
   ```
3. **Turunkan** endpoint (hanya XHR/JSON):
   ```bash
   python3 scripts/har_to_client.py /tmp/wiki.har --host wikipedia.org --max-body 200
   ```
   Keluaran memuat query param, header penting, contoh body, dan "Replay hints" (UA browser, cookie/auth).
4. **Replay** dengan `requests`/`httpx`, menyertakan UA browser dari hints. Cocokkan hasil dengan tampilan
   browser (judul yang sama muncul).
5. **Jadikan client** (opsional): bungkus endpoint ke fungsi/CLI, atau pakai `harspec` untuk OpenAPI +
   client TypeScript/Python bertipe dari HAR yang sama.
6. **Bersihkan**: hapus `.har` (berisi token hidup) setelah client berfungsi.

## Contoh

```bash
# jalur alternatif: HAR -> OpenAPI + client bertipe, tanpa dependensi
pip install harspec
harspec /tmp/wiki.har        # menulis harspec-out/{openapi.yaml,client.py,client.ts,examples.sh,AUTH.md}
```

```python
import requests
r = requests.get("https://en.wikipedia.org/w/rest.php/v1/search/title",
                 params={"q": "dune messiah", "limit": 5},
                 headers={"User-Agent": BROWSER_UA})
print(r.status_code, r.json()["pages"][0]["title"])
```

## Edge case

- **Default UA di-403**: pakai UA browser dari replay hints; ini penyebab #1 client gagal padahal browser sukses.
- **Aksi gagal = tidak ada HAR**: `--action` yang error membatalkan sebelum HAR ditulis. Perbaiki selector
  (`--headed` untuk melihat), jangan mendebug HAR yang tidak ada.
- **XHR debounce/typeahead**: beri `--action "sleep:3"` setelah `fill`; mengetik saja belum memicu request.
- **Situs server-rendered**: tidak ada XHR → `har_to_client.py` mencetak "No API-looking entries".
- **Endpoint berubah**: situs privat API berubah tanpa pemberitahuan — ulangi capture→derive, jangan tambal URL.
- **Token kedaluwarsa**: client hanya sekuat kredensial; simpan refresh token, capture ulang bila refresh gagal.
- **HAR besar**: `record_har_content="embed"` menyimpan body; pakai `--max-body` untuk keluaran, dan sadar
  ukuran berkas untuk halaman media-berat.
- **UA `HeadlessChrome`**: sebagian situs menolak; ganti ke UA Chrome desktop sebelum menyimpulkan endpoint berubah.

## Guardrail

- `.har` berisi sesi hidup (cookie, bearer, kadang password): jangan commit, jangan bagikan, hapus setelah selesai.
- Hanya rekam layanan yang Anda diizinkan pakai; hormati ToS.
- `har_capture_cdp.py` tidak menutup browser yang bukan miliknya — jangan tambahkan `close`.
- Jangan mengklaim endpoint "stabil" tanpa replay sukses 2× dengan kode status sama.
- Jangan menyimpan kredensial hasil capture ke dalam client yang di-commit.

## Kriteria selesai

- Satu endpoint hasil derive berhasil di-replay via `requests` (status + bentuk JSON sama dengan browser).
- Replay dijalankan 2× dengan hasil sama; kasus negatif (tanpa UA/tanpa cookie) memberi status berbeda.
- `.har` sudah dihapus dari tempat kerja; tidak ada token di berkas client.
- Laporan menyebut: perintah capture, perintah derive, endpoint yang dipakai, dan bukti keluaran.

## Detail references

- `references/how-to-run.md` — tabel jalur capture (lokal vs CDP) dan opsi.
- `references/procedure.md` — prosedur lengkap capture → derive → replay.
- `references/pitfalls.md` — jebakan nyata (UA 403, HAR kosong, token kedaluwarsa).
- `references/session-tokens-that-outlive-the-capture.md` — menyimpan sesi yang lebih lama dari HAR.
- `references/ar-derived-api-client.md` — catatan asal skill.

## Sumber

- `https://pypi.org/project/harspec/` — HAR → OpenAPI 3.0.3 + `client.py`/`client.ts`, redaksi rahasia di
  keluaran, peringatan bahwa HAR asli tetap sensitif (dibuka 2026-12-21).
- `https://github.com/louisabraham/har2requests` — contoh pendekatan HAR → request Python (dibuka 2026-12-21).
- `https://github.com/s1m0n38/har2py` — pendekatan lain HAR → skrip Python (dibuka 2026-12-21).
