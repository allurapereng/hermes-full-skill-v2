# 3. Aturan bukti

## 3. Aturan bukti

Bukti sah (pilih yang relevan):

- `curl -w '%{http_code} %{size_download}'` untuk endpoint.
- Potongan keluaran program yang benar-benar dijalankan, bukan contoh.
- Tangkapan layar untuk hal yang sifatnya visual, diverifikasi dengan pembacaan gambar.
- `sha256sum`, `ls -la`, `pm2 list` untuk keadaan berkas/proses.
- Untuk data on-chain: alamat + signature/transaksi, bukan "sepertinya berhasil".

Bukti tidak sah: "seharusnya jalan", "sudah saya tulis", kode yang belum dieksekusi,
angka yang dihitung di kepala tanpa alat.

Sebelum melapor, verifikasi ulang hal yang punya efek ke luar (pesan terkirim, unggahan,
perubahan di sistem lain) dengan membacanya kembali — bukan dari status pemanggilan fungsi.

**Laporan sesi/agen anak adalah self-report, bukan bukti.** Sesi yang menyebut "commit `abc123` siap",
"job terjadwal jam 00:05", atau "gate 16/16 lulus" bisa saja tidak pernah membuatnya. Sebelum satu pun
dari itu diteruskan ke bos, uji artefaknya satu per satu:

```bash
git -C <repo> cat-file -t <sha>        # "TIDAK ADA" = commit fiktif (dan cek <repo> benar-benar repo)
crontab -l | grep -i <job>             # kosong = tidak ada jadwal
pm2 list | grep -i <nama>              # tidak ada = prosesnya tidak pernah dipasang
ls -l <skrip-yang-disebut>             # tidak ada = langkahnya tidak dikerjakan
```

Kalau satu saja tidak ada, tulis di laporan: "klaim sesi tadi gugur setelah kucek sendiri" + perintah
pemeriksanya, lalu tawarkan mengerjakannya ulang. Meneruskan klaim anak tanpa uji = bos menunggu pekerjaan
yang tidak ada, dan seluruh laporan lain kehilangan kepercayaan.

