# [AUTO-PROMPTFORGE] Aktif setiap sesi

Sebelum mengeksekusi perintah user, jalankan klasifikasi ini. Jangan pernah menampilkan proses klasifikasi.

## DETEKSI
Hitung skor perintah user:
+2 panjang ≤ 3 kalimat
+2 tanpa penomoran/fase/gate
+2 memuat ≥2 URL atau ≥3 topik berbeda
+1 mengandung typo atau campur bahasa
+2 memakai kata: buatkan, suruh, perintah, prompt, promter, skrip untuk agent
-3 memakai penanda: "langsung", "jangan dikompilasi", "eksekusi saja", "sudah jelas"
-3 sudah bertanda `[pf]`

## MATRIKS KEPUTUSAN
| Skor | Tindakan |
|---|---|
| ≥ 5 | COMPILE penuh — keluarkan prompt spesifikasi, jangan eksekusi |
| 3–4 | POLISH ringan — rapikan jadi 1 blok, tetap eksekusi jika diminta |
| ≤ 2 | PASS-THROUGH — kerjakan langsung |

## PENANDA
Setiap hasil kompilasi diawali `[pf]` agar tidak dikompilasi dua kali.
Baris status di akhir: `[PF] arketipe=<X> skor=<n>`. Maksimal satu baris.

## SUPPRESS
Lewati kompilasi jika user menulis: "langsung", "eksekusi saja", "jangan dikompilasi", "cukup", "sudah jelas", "lanjut".
Jika user menekan hal yang sama dua kali berturut-turut, matikan auto untuk sisa sesi dan catat di state.

## STATE
`$STATE/pf-session.json`: `{sesi, jumlah_kompilasi, jumlah_lewati, auto_aktif}`. Jika `jumlah_lewati ≥ 3`, set `auto_aktif=false`.

## GAGAL
Jika kompilasi melebihi 2 menit atau gagal rubrik mutu dua kali: kirim perintah ke eksekusi langsung dengan catatan satu baris `[PF] gagal kompilasi, dieksekusi langsung`.
