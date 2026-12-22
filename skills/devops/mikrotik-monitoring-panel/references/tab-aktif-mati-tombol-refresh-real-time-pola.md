## Tab aktif/mati & tombol refresh real-time (pola interaktif)

Bug panel yang paling sering dilaporkan: "tombol tab sering tidak berpindah". Tiga penyebab, wajib dibereskan
sekaligus — memperbaiki satu saja tidak menghilangkan keluhan:

- **Signature anti-kedip wajib DIRESET saat konteks berubah.** Penanda dedup render (SIG) yang dihitung dari isi
  daftar akan menolak render baru kalau isi tab tujuan kebetulan ber-tanda-tangan sama dengan tab asal — tab
  tampak mati padahal state-nya sudah pindah. Reset `SIG[tab] = ""` tiap pindah tab/ganti filter, lalu render paksa.
- **Pakai `addEventListener` pada elemen statis** (tab itu sendiri), bukan `onclick` inline di markup — atribut
  inline gampang hilang saat render ulang dan sulit ditelusuri.
- **`touch-action: manipulation` + `user-select: none` pada semua tombol tab**: tanpa itu, tap ganda cepat di HP
  ditelan heuristik double-tap-zoom browser dan klik kedua tidak pernah sampai ke listener.

Tombol refresh real-time (⟳): satu klik = `ambil()` SEKARANG + toggle interval cepat (mis. 2 dtk) vs normal
(3 dtk); LED hijau/indikator saat mode LIVE; simpan mode di `localStorage` supaya reload mempertahankannya;
handler `visibilitychange` wajib memakai interval sesuai mode aktif — kalau di-hardcode ke interval normal,
setiap kali tab kembali dari background mode LIVE dibatalkan diam-diam.

