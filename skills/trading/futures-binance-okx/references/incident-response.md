# SKILL: incident-response

| Insiden | Deteksi | Aksi otomatis | Aksi manusia |
|---|---|---|---|
| Bot mati saat posisi terbuka | heartbeat hilang | — | cek SL di bursa, hidupkan, rekonsiliasi |
| State lokal ≠ bursa | reconcile mismatch | FLATTEN lalu SYNC | audit log order |
| Order gagal terpasang | ACK tidak diterima | tutup posisi market, catat | perbaiki presisi/parameter |
| SL tidak aktif | audit 5s setelah entry | pasang ulang, bila gagal tutup | cek tipe order |
| Bursa down/maintenance | error berulang | pause entry, pertahankan SL | pantau announcement |
| Rate limit | header/error | backoff + kurangi frekuensi | audit jumlah order |
| Slippage abnormal | slippage > 2 × asumsi | pause 1 jam | audit kedalaman buku |
| Data hilang | 3 sumber > 10 menit | mode konservatif | cek jalur data |
| Equity gap turun | loop risk | stop harian | reviu penyebab |
| Funding melawan ekstrem | cek funding | tutup atau hedge | reviu pemilihan arah |
| ADL terpicu | notifikasi | catat kehilangan | turunkan size/geser bursa |
