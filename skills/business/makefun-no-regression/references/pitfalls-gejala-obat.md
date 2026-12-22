# Pitfalls (gejala → obat)

## Pitfalls (gejala → obat)

- **"Versi baru jelas lebih bagus" tapi skor turun** → kau menambah/mengganti, bukan menulis ulang. Obat: kembali ke entri terbaik, ubah satu elemen yang ada.
- **Sudah di plafon tapi tetap mencoba** → v11 −0,56, v17 −0,82, v18B −0,79 membuktikan halaman yang sudah optimal hanya bisa turun. Obat: kunci final, berhenti memakai kuota di bounty itu, pindah ke bounty lain.
- **Dua kegagalan berturut di KELAS yang sama = kelasnya mati untuk halaman itu.** Jangan menunggu percobaan keempat untuk menyimpulkan. Setelah dua kelas "materi baru terverifikasi" gagal (bar region→hitungan, ekor hitung, kunci peta), hentikan seluruh keluarga itu dan pindahkan energinya ke kanvas baru (`references/arsitektur-pemenang.md`).
- **Ide penambahan ditolak gate dengan SPILLS** → bukan gate-nya yang salah: halaman sudah penuh (timeline mengisi sampai footer). Obat: jangan potong elemen lain, simpan materi untuk kanvas baru; dan pastikan `bbox` diff kembali `None` setelah revert (bukti halaman pulih byte-identik).
- **Metrik visual masuk rentang juara tapi skor jatuh** → metrik bukan penentu (Hukum 4). Obat: bandingkan isi informasi, bukan warna.
- **Banyak ide, satu entri** → satu variabel per entri. Dua perubahan = kau tidak tahu mana yang menaikkan.
- **Kuota habis untuk variasi** → itulah kenapa prediksi ditulis sebelum render; entri yang diprediksi turun tidak boleh memakai kuota.
- **Entri `failed` padahal gate bentuk lulus** → gate transkrip, bukan karya (Hukum 6). Obat: cek `check --transcripts` SEBELUM submit; bundle hanya sesi ber-`cwd` repo; kalau masih gagal `thinking_reproduces`, jangan kirim — kuota hangus tanpa skor.
- **Lupa baseline** → tanpa tangga skor, kau membandingkan dengan perasaan. Berhenti dan kumpulkan dulu.

