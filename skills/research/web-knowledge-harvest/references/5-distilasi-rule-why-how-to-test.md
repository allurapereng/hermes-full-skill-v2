## 5. Distilasi: rule + why + how to test

Format aturan yang diterima (tiga baris, tidak lebih):

```
<ATURAN: kalimat imperatif, satu tindakan>
Kenapa: <mekanisme yang membuatnya benar, satu kalimat>
Uji: <perintah yang bisa dijalankan hari ini>
```

Contoh jadi (dari panen 30 Nov, CVE-2026-133649 Apache Struts "HTTP method
restriction declared on an action class is not enforced"):

```
Batasi akses lewat URL-mapping + filter, jangan lewat anotasi method pada action.
Kenapa: Struts 6.9.0 mengabaikan pembatasan method yang dideklarasikan di kelas
  action, jadi endpoint yang "hanya POST" tetap menerima GET.
Uji: jalankan Struts 6.9.0 di lab, kirim GET ke action yang dibatasi POST,
  bandingkan dengan 6.9.1 (harus 405).
```

Kalau baris "Uji" tidak bisa diisi dengan perintah nyata, aturan itu **belum
boleh** masuk skill.

