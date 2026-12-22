# Distilasi: dari item panen menjadi baris skill

## 1. Template (tiga baris, tidak lebih)

```
<ATURAN — imperatif, satu tindakan, bisa dilanggar/dipatuhi>
Kenapa: <mekanisme, satu kalimat; sebut angka/versi bila ada>
Uji: <perintah yang dijalankan hari ini>
```

Kalau "Uji" tidak bisa diisi, aturan **tidak masuk skill**. Ia masuk daftar
tunggu (`promote.py` menaruhnya di bagian PERLU UJI).

## 2. Contoh 1 — CVE di mailing list (Struts)

Item: `CVE-2026-133649 · Apache Struts: HTTP method restriction declared on an
action class is not enforced` (oss-sec, 30 Nov 2026, Struts 6.9.0).

```
Batasi akses endpoint lewat URL-mapping + filter, jangan lewat anotasi method di class action.
Kenapa: Struts 6.9.0 mengabaikan pembatasan method yang dideklarasikan pada class action,
  jadi endpoint yang dimaksudkan "hanya POST" tetap menerima GET (authorization salah).
Uji: jalankan Struts 6.9.0 di lab, kirim GET ke action ber-anotasi POST, harus 405;
  ulangi di 6.9.1 sebagai kontrol positif.
```

Yang membuat ini sah: versi terdampak, versi patch, dan hasil yang diharapkan
semuanya tertulis.

## 3. Contoh 2 — advisory GitHub (paket)

Item: `GHSA-… · <paket> <rentang versi> <dampak>`.

```
Kunci versi paket ke >= <versi patch> di lockfile; jangan mengandalkan rentang ^.
Kenapa: rentang ^ masih mengizinkan versi terdampak bila lockfile tidak di-commit
  (instalasi bersih menarik versi rentan lagi).
Uji: `npm ls <paket>` / `pip show <paket>` di proyek; harus >= versi patch.
```

## 4. Contoh 3 — paper arXiv (tanpa artefak)

Item: paper cs.CR tanpa repo PoC.

```
(Jangan jadi aturan.) Catat sebagai hipotesis di daftar tunggu.
```

Alasannya: paper tanpa artefak tidak bisa diuji; menjadi aturan berarti memakai
klaim yang tidak diverifikasi untuk menilai pekerjaan nyata. Kalau penulis punya
repo, jalankan dan baru naikkan.

## 5. Kesalahan yang sering terjadi

| Kesalahan | Akibat | Perbaikan |
|---|---|---|
| Satu CVE = satu skill baru | 20 skill berisi satu baris | tulis **kelas** aturan, CVE jadi contoh |
| Aturan menyebut merek: "pakai alat X" | aturan mati saat alat berubah | sebut **sifat** yang dicari (mis. "cocokkan versi patch") |
| "Uji: cek dokumentasi" | tidak ada uji | ganti dengan perintah yang keluar 0/1 |
| Panen tanpa dedup | item lama menenggelamkan yang baru | state hash |
| Menyalin ringkasan media | kehilangan angka & konteks | simpan kutipan apa adanya + URL |

## 6. Alur berkas

```
harvest.py --out baru.jsonl          # kandidat + hash + waktu
promote.py --masuk baru.jsonl --keluar usul.md
  → bagian SIAP: sudah ada cara uji
  → bagian PERLU UJI: belum
  → bagian DIBUANG: tanpa URL / duplikat
```

`promote.py` **tidak menulis** ke SKILL.md. Ia mencetak perintah `skill_manage
patch` yang tinggal dijalankan setelah uji benar-benar lulus — itu pemisahan yang
disengaja: mesin tidak boleh menulis aturan yang belum dijalankan manusia.
