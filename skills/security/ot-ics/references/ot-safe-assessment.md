# Checklist penilaian OT aman

1. Ruang lingkup izin dan kontak darurat.
2. Apakah probing aktif / operasi tulis diizinkan (default: tidak).
3. Jendela pemeliharaan dan rencana rollback.
4. Traffic mirror lebih dulu daripada pemindaian port.
5. Bila menemukan high-risk: hentikan perluasan, lapor segera.
6. Laporan memisahkan: dapat dieksploitasi jarak jauh vs butuh akses fisik.

Port protokol umum (untuk identifikasi, bukan manual eksploitasi):
Modbus/TCP 502, S7comm 102, EtherNet/IP 44818, DNP3 20000.
