# provenance.md

## Sumber
- GHSA-9966-43cq-4mpr / CVE-2026-142638 — Laravel Blade, atribut bound tak ter-escape pada
  `<x-dynamic-component>` (kelas: unescaped template output, CWE-79). https://api.osv.dev/v1/vulns/GHSA-9966-43cq-4mpr
  SHA-256 respons advisory: `0ef1ae522440bde7011a371845aa8beae0e4bcca0243f754075c775f4759f952`
  (diambil 2026-12-19, publish 2026-12-03, severity MODERATE, CVSS 3.1 AV:N/AC:H/PR:N/UI:R/S:U/C:L/I:L/A:N).
  Lisensi data: GitHub Advisory Database CC-BY-4.0.
- Exploit-DB 52564 — WordPress plugin Supsystic Contact Form 1.7.36, SSTI via Twig (CVE-2026-4257).
  https://www.exploit-db.com/exploits/52564 — lisensi entri Exploit-DB: GPLv2.
- Payload Twig/Jinja dasar: PayloadsAllTheThings (MIT), https://github.com/swisskyrepo/PayloadsAllTheThings

## Yang diubah
- Ditulis ulang sebagai prosedur Bahasa Indonesia dengan urutan fingerprint → eksekusi → eskalasi;
  tidak menyalin teks advisory. Klaim XSS/unescaped pada GHSA dipetakan ke konteks SSTI (Blade `{!! !!}`).
- Payload Twig `_self.env.registerUndefinedFilterCallback` diambil dari pola publik EDB-52564 dan
  disesuaikan jadi satu baris `curl`; payload Jinja2 memakai jalur `cycler` (bukan `config`) agar lolos sandbox.
- Lab bukan Twig asli: `php:8.2-apache` tanpa composer, jadi dipakai mesin mini bergaya Blade dengan
  `eval()` (lihat `references/lab-ssti-lab.md`). Batasan ini ditulis di SKILL.md.
- Ditambah kontrol negatif `mode=rawblade` dan `{ 7*7 }`, tidak ada di sumber.

## Lisensi skill
MIT (kode lab dan teks prosedur milik sendiri). Data pihak ketiga tetap lisensinya masing-masing.
