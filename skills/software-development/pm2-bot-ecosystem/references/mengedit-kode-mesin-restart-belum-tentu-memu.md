## Mengedit kode mesin: `restart` belum tentu memuat ulang prosesnya

Status `online` di `pm2 list` tidak membuktikan mesin menjalankan kode BARU. Python memuat modul sekali
saat proses lahir; `pm2 restart` yang gagal/tidak berlaku meninggalkan proses lama yang tetap sehat —
`uptime` di `pm2 describe` masih menghitung dari start pertama. Gejalanya: berkas sudah ditambal, log
masih mencetak perilaku lama (mis. `gas 0.000000` padahal saldo ada).

**Bukti muat ulang = baris start baru di log**, bukan status PM2:

```bash
ps -eo pid,etime,args | grep '[f]l_auto.py'        # umur proses: jam, bukan detik → kode lama
kill <PID>                                          # PM2 autorestart me-rexec skrip → proses baru
sleep 6; tail -3 /root/<dir>/<mesin>.log            # wajib memuat baris "=== <mesin> mulai ==="
```

Jangan menilai dari `pm2 restart` yang mengembalikan sukses: satu panggilan bisa ditolak penjaga lifecycle
(lihat bagian penjaga di atas) sementara proses lama tetap jalan.

