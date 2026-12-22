## Kartu PING real-time (mutu jalur, di paling atas panel)

Trafik besar ≠ jalur sehat, jadi taruh mutu link di baris pertama panel. **Ping dijalankan DARI ROUTER**,
bukan dari VPS: yang mau dilihat operator adalah mutu yang dialami pelanggan (pelanggan → router → ISP → internet).

```
/interface/print                      # nama antarmuka PERSIS dulu (sering berakhiran spasi)
/ping =address=1.1.1.1 =count=3       # lewat API: ~2,2 dtk untuk 3 paket
# baris terakhir memuat: time, min-rtt, avg-rtt, max-rtt, packet-loss, ttl, sent, received
```

- Dua target: `1.1.1.1` (Cloudflare) + `8.8.8.8` (Google) · 3 paket per target tiap **5 dtk** · riwayat **60 titik**.
- Ambang warna: **≤30 ms hijau · ≤80 ms kuning · >80 ms atau RTO merah**; `packet-loss ≥50%` = buruk.
- Titik status di kepala kartu memakai target **TERBURUK**, bukan rata-rata keduanya.
- Sparkline = `canvas` 260×34 yang digambar ulang tiap 3 dtk dari riwayat (murah) — jangan menggambar ulang seluruh halaman.
- Simpan tiap sampel ke `data/ping-log-YYYY-MM-DD.csv` (waktu, host, avg/min/max, loss, status): inilah bukti
  saat operator menuduh "internet lambat".
- Format durasi RouterOS (`10ms`, `850us`, `1s200ms`) diparse dengan penjumlah satuan, JANGAN `float()`.
- Endpoint JSON: `{sumber, jeda_detik, paket, targets:[{nama,host,rtt,min,avg,max,loss,ttl,status,riwayat[]}]}`.

