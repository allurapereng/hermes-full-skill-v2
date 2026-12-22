# Ganti OTAK UTAMA (prosedur + bukti)

## Ganti OTAK UTAMA (prosedur + bukti)
1. Cadangkan konfigurasi: `cp ~/.hermes/config.yaml ~/.hermes/config.yaml.bak-<tag>-$(date +%Y%m%d-%H%M)`.
2. Ubah lewat `hermes config set` (JANGAN menyunting `config.yaml` langsung — ditolak dan berisiko):
   `model.default` (id model) · `model.base_url` · `model.api_key`. Kunci yang diset begini disimpan ke `.env`
   sebagai `${HERMES_MODEL_API_KEY}` dan config hanya menyimpan referensinya — itu memang bentuk yang benar.
3. **Bukti wajib: jalankan sesi baru** `hermes -z "Balas tepat satu kata: <penanda>" --yolo` dan kutip jawabannya.
   "Config sudah diset" BUKAN bukti otak sudah pindah — model terbaca saat sesi dibuat.
4. Sesi/obrolan yang SUDAH berjalan masih memakai model lama sampai sesi (atau gateway) dimuat ulang. Katakan itu
   apa adanya; jangan membunuh gateway di tengah balasan operator hanya demi efek instan.
5. Provider yang hidup tapi dibatasi (mis. `USD spend limit exceeded`) tetap boleh masuk daftar panel sebagai
   `aktif: true` + catatan status — panel punya uji sebelum ganti, jadi keputusan tetap di tangan operator.

### Pengawas otomatis (agar kerja tak pernah mati karena provider limit)
Pola yang dipakai: daemon loop yang (a) mengirim 1 permintaan chat mini ke provider utama tiap ~10 menit,
(b) bila gagal DAN otak sedang di provider itu → panggil `hermes config set` untuk memindahkan otak ke provider
cadangan yang sudah terbukti, lalu kirim SATU notifikasi Telegram, (c) bila provider utama hidup lagi → kirim
tawaran, jangan ganti sendiri, (d) simpan state + sediakan saklar berhenti berbasis berkas (`<proj>/<NAMA>-STOP`).
Resep lengkap (kode, state, pesan notifikasi): `references/ganti-otak-dan-pengawas.md`.

