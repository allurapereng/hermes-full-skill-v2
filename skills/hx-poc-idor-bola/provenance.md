# Provenance

- Sumber acuan kelas bug (dokumen publik OWASP, lisensi CC BY-SA 4.0):
  - `https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/` —
    **API1:2023 Broken Object Level Authorization**. Simpanan: `sources/owasp-api1-bola.html`
    (sha256 16: `838060e500f06168`). Inti yang diambil: otorisasi harus diperiksa **per objek**
    terhadap `sub` token, bukan per endpoint; penyerang mengganti pengenal objek.
  - `https://owasp.org/www-project-web-security-testing-guide/latest/4-Web_Application_Security_Testing/05-Authorization_Testing/04-Testing_for_Insecure_Direct_Object_References`
    — **WSTG-IDOR**, prosedur uji: kumpulkan pengenal, tukar dengan milik akun lain, bandingkan
    status dan isi, uji juga metode tulis. Simpanan: `sources/owasp-wstg-idor.html`
    (sha256 16: `b46ad0540cea3a80`).
- Sumber lab: `sources/lab-server.js` (sha256 16: `e5ae98d9ec3fd88b`), ditulis untuk skill ini;
  log bukti asli `sources/bukti-lab.log` (sha256 16: `08d372f64ae5a696`).
- Lisensi skill: Apache-2.0 (OWASP CC BY-SA 4.0 sebagai acuan, bukan salinan teks panjang).
- Diubah dan mengapa: kedua dokumen OWASP berupa prosa/metodologi, tanpa satu perintah pun yang bisa
  dijalankan. Versi ini menambah (a) lab Node 3 user dengan token statis dan middleware yang hanya
  memeriksa keberadaan token, (b) urutan bukti read → write → baca-ulang sebagai korban, sehingga
  `200` tidak bisa diklaim tanpa persistensi, (c) tiga kontrol negatif wajib (401 tanpa token,
  404 id ngawur, 401 token palsu) yang membedakan IDOR dari API terbuka, (d) jebakan terukur:
  `200` + body `{}`, `200` PUT yang tidak tersimpan, `viewer` berbeda dari `id`, dan `404` pada
  tenant lain yang menandakan filter benar.
- Batasan: hanya BOLA pada pengenal objek di path/query/body. Bukan BFLA (fungsi/peran), bukan
  mass assignment, bukan `kid`/JWT.
