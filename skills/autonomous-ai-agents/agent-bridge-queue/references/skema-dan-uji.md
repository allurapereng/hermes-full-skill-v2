# Skema & uji jembatan tugas

## Skema tugas (satu berkas = satu tugas)
```json
{"id":"20261217-021740-440d","dari":"telegram|hermes|agen","ke":"hermes|agen",
 "profil":"koordinator","tugas":"teks perintah","dibuat":"ISO-8601"}
```
Hasil:
```json
{"id":"...","status":"selesai|gagal","hasil":"...","oleh":"hermes|agen",
 "dari":"telegram","selesai":"ISO-8601","detik":4.3,"tugas":"..."}
```
`dari` WAJIB disalin dari tugas asli ke hasil; itu yang menentukan apakah notifikasi dikirim.

## Perintah operator (CLI)
```bash
B=/root/hermes3d/bridge_cli.py; P=/root/hermes3d/venv/bin/python
$P $B kirim --ke hermes --profil koordinator "ringkas disk VPS"
$P $B tunggu <id> --detik 600
$P $B status
$P $B lihat <id>
$P $B agen-masuk                     # tugas yang menunggu agen luar
$P $B agen-jawab <id> "jawaban"       # dipakai agen luar setelah bekerja
```

## Perintah HTTP (loopback + kunci berkas 0600)
```bash
K=$(cat /root/hermes3d/bridge.key)
curl -s -X POST http://127.0.0.1:3003/tugas -H "X-Bridge-Key: $K" \
  -H 'Content-Type: application/json' \
  -d '{"ke":"hermes","profil":"koordinator","dari":"agen","tugas":"..."}'
curl -s -H "X-Bridge-Key: $K" http://127.0.0.1:3003/tugas/<id>
curl -s -H "X-Bridge-Key: $K" http://127.0.0.1:3003/status
```
Dari mesin lain: `ssh -L 3003:127.0.0.1:3003 user@host` lalu pakai URL yang sama di lokal.

## Matriks uji yang dipakai sebelum melapor
| Uji | Lulus bila |
|---|---|
| Kunci HTTP | tanpa header 401 · dengan header 200 + `ok:true` |
| Jalur agen | tugas `ke=agen` muncul di `agen/masuk/` lalu `agen-jawab` menghasilkan `hasil/<id>.json` `oleh=agen` |
| Jalur Hermes | prompt satu kata → `hasil/<id>.json` `oleh=hermes`, `detik` < 60 |
| Notifikasi | tugas `dari=telegram` mengirim pesan saat selesai; tugas `dari=agen` tidak memantul |
| Kebersihan antrean | sesudah semua uji: `kerja=0`, `agen_masuk=0`, `gagal=0` |
| Penjaga | hentikan daemon → port hilang → ≤1 siklus hidup lagi |

## Detail yang menentukan
- **Klaim**: `os.rename` dari `inbox/` ke `kerja/`; tidak ada `exists()` + `unlink()` terpisah.
- **Pembersihan**: hapus berkas `kerja/` setelah diserahkan ke folder agen, dan hapus `agen/masuk/<id>.json` setelah
  jawaban masuk. Tanpa itu antrean tampak macet selamanya.
- **Batas waktu**: 1200 detik per tugas; simpan `status=gagal` + alasan, jangan menghentikan worker lain.
- **Bentuk tugas besar**: simpan hasil maks 6.000 karakter + 1.200 karakter pertama untuk notifikasi agar pesan chat
  tidak terpotong di tengah markup.
- **Profil**: validasi terhadap `~/.hermes/profiles` sebelum dipakai; profil salah = galat panjang yang mudah
  disalahartikan sebagai kegagalan tugas.
