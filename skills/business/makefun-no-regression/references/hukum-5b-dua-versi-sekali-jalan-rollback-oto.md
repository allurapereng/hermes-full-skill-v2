## Hukum 5b — dua versi sekali jalan, rollback otomatis

Kalau operator minta "buat versi B, kirim B, dan kalau turun kirim A", kerjakan sebagai satu paket:

1. **A = baseline byte-identik.** Render ulang versi terbaik dan buktikan `sha256` + `diff bbox == None`
   terhadap PNG referensi. Kalau `tools/` tidak di-commit (repo entri sering begini), satu-satunya cara
   pulih adalah menyimpan PNG-nya: `git show <commit>:entry.png > /tmp/vN.png` sebelum mengubah apa pun.
2. **B = satu perubahan** yang lolos `scripts/gerbang.py`.
3. Kirim B dulu, lalu **pantau sendiri** dengan `scripts/pantau_skor.py` (PM2 loop 5 menit): ia membaca
   `/api/submissions/<id>`, mengirim Telegram saat skor keluar, dan menjalankan skrip kirim A kalau
   skor < baseline. Saklar berhenti berupa berkas, dan state disimpan supaya tidak mengirim dua kali.
4. Final pick TIDAK diubah sampai skor B keluar — dengan begitu tidak ada yang perlu dipulihkan kalau B turun.
5. **A harus benar-benar byte-identik, dan itu terbukti aman:** mengirim ulang halaman puncak tanpa satu piksel
   berubah mengembalikan skor yang sama persis (98,1660 → 98,1660, 12W/0L). Jadi rollback ke A tidak pernah
   "kehilangan" poin; yang berisiko hanya B. Simpan PNG puncak ke `/tmp` sebelum menyunting karena `tools/`
   sering tidak di-commit dan tidak bisa di-`git checkout`.

