---
name: evidence-hygiene
description: "Use when capturing or redacting bug-bounty PoC evidence."
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
tags: [bug-bounty, evidence, redaction, har, screenshot]
triggers:
  - "redact this HAR file"
  - "hide PII in PoC screenshot"
  - "sanitize evidence before submitting"
dependencies: [python3, sha256sum]
---

# Evidence Hygiene — bukti bersih, bisa dipertanggungjawabkan

Bukti PoC dikirim ke triager pihak ketiga dan (setelah fix) bisa jadi publik. Yang bocor bukan
cuma cookie: nama, email, nomor telepon, token CSRF, ID sesi, metadata screenshot. Skill ini
mengatur **apa yang masuk bukti, bagaimana meredaksinya, dan bagaimana membuktikan keasliannya**.

## When to use

- Akan mengirim screenshot, HAR, transcript curl, atau log sebagai bukti bug bounty.
- Perlu meredaksi cookie/Authorization/PII tanpa menghapus bagian yang membuktikan bug.
- Perlu memaketkan bukti dengan hash dan urutan pengambilan yang bisa diverifikasi.

Bukan untuk: menulis narasi laporan (`report-writing`), atau memilih kelas kerentanan
(`triage-validation`).

## Tiga kelas data sensitif

1. **Kredensial hidup** — cookie sesi, `Authorization: Bearer`, API key, CSRF token, header `Set-Cookie`.
2. **PII** — nama, email, nomor telepon, alamat, ID pelanggan, plat nomor, koordinat.
3. **Bukti pihak ketiga** — data akun/organisasi lain (jangan pernah diambil; kalau tak sengaja
   terlihat, jangan disimpan).

## Langkah kerja

1. **Tangkap dulu, redaksi belakangan** — screenshot sebelum menutup DevTools; simpan salinan mentah
   di folder privat (`chmod 700`) yang tidak ikut terkirim.
2. **Redaksi berdasarkan nilai, bukan sintaks**: ganti nilai token/cookie dengan `[REDACTED]`,
   jangan hanya mengandalkan regex nama header (token bisa muncul di body/URL).
3. **Screenshot**: pakai black bar **solid** (bukan blur/pixelate yang bisa direkonstruksi), tutup
   PII, sisakan URL bar, judul, dan bagian yang membuktikan bug. Ambil di resolusi asli.
4. **HAR**: hapus `Cookie`, `Set-Cookie`, `Authorization`, `X-*` token, query param sensitif; juga
   `postData` yang memuat kredensial. Setelah itu cari sisa token dengan grep.
5. **Manifest**: catat nama file, `sha256sum`, waktu (UTC), aktor, target/scope, dan apa yang
   diredaksi. Simpan manifest di samping bukti.
6. **Verifikasi ulang**: buka tiap file hasil redaksi; `grep -ri` token asli → harus nihil.
   Jalankan perintah kunci 2×; hasil harus stabil.
7. **Kirim hanya paket bersih**; simpan mentah di penyimpanan terpisah, hapus setelah perkara tutup.

## Contoh

```bash
# HAR: buang header & body yang membawa kredensial
jq 'del(.log.entries[].request.headers[] | select(.name|test("^(Cookie|Authorization|X-CSRF|X-Api-Key)$";"i")))
    | del(.log.entries[].response.headers[] | select(.name|test("^(Set-Cookie|Authorization)$";"i")))
    | del(.log.entries[].request.postData)' raw.har > clean.har

# bukti masih memuat token? harus tidak ada output
grep -Eio 'eyJ[a-zA-Z0-9._-]{20,}|Bearer [A-Za-z0-9._-]{10,}|session=[A-Za-z0-9]{10,}' clean.har

# manifest + sidik jari
sha256sum clean.har shot-redacted.png >> MANIFEST.txt
printf 'ts=%s actor=%s scope=%s\n' "$(date -u +%FT%TZ)" "$USER" "app.example.com/api" >> MANIFEST.txt

# cek hasil (bukan exit code): baris panjang harus sesuai yang diharapkan
curl -sS -o /dev/null -w '%{http_code}\n' https://target.example/api/v1/me
```

## Edge case

- **Blur/pixelate**: bisa dipulihkan; selalu black bar solid, dan crop bila perlu.
- **Screenshot menunjukkan baris tabel orang lain**: crop ke baris sendiri; jangan kirim utuh.
- **Token muncul di URL path**: redaksi path, simpan struktur yang membuktikan IDOR (mis. `/users/[REDACTED]/invoices/42`).
- **HAR terlalu besar**: potong entri yang tidak relevan, bukan header bukti.
- **Metadata gambar**: buang EXIF lokasi sebelum kirim (`exiftool -all= file.png`).
- **Shell exit 0 tapi kosong**: periksa isi berkas (baris, ukuran), bukan status perintah.
- **Bukti dari subagent**: beri aturan redaksi yang sama; subagent tidak boleh menerima kredensial mentah.

## Guardrail

- Jangan pernah mengunggah kredensial asli atau data pengguna lain ke laporan/chat.
- Jangan mengandalkan redaksi visual yang bisa dibalik.
- Jangan mengubah bukti agar terdengar lebih dramatis — bukti harus merepresentasikan request nyata.
- Jangan menyimpan bukti mentah di folder yang ikut tersinkron ke cloud publik.

## Kriteria selesai

- [ ] Tidak ada token/cookie/PII asli di paket yang dikirim (grep bersih).
- [ ] Screenshot tetap membuktikan bug; black bar solid; EXIF dibersihkan.
- [ ] Manifest memuat sha256, waktu, aktor, scope, daftar redaksi.
- [ ] Bukti mentah tersimpan terpisah dan aksesnya terbatas.

## Sumber

- https://owasp.github.io/APTS/standard/appendix/Evidence_Package_Manifest.html — manifest paket bukti (sidik jari, aktor, rantai serah).
- https://getblackbar.com/blog/redacting-screenshots-for-a-bug-bounty-report — mengapa bukti bounty butuh redaksi lebih keras dari bukti internal.
- https://harscope.com/sanitize-har-file/ — apa yang bocor di HAR: cookie, Bearer, API key, CSRF token.

## Referensi

- `references/1-three-categories-of-sensitive-data.md`, `references/2-cookie-redaction-protocol.md`, `references/3-pii-black-bar-protocol.md`
- `references/4-har-file-sanitization.md`, `references/7-screenshot-capture-order-discipline.md`, `references/redaksi-nilai-dan-cek-decoy.md`
- `references/10-pre-submission-policy-compliance-sweep.md`, `references/11-verify-the-result-not-the-shell-exit-code.md`
- `scripts/host_scope_check.py`
