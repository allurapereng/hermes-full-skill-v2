## UX yang dipakai

**Tema TERANG (putih) — aturan operator yang mengalahkan selera desain lain:** latar putih kebiruan
(`#f5f7fb`), kartu putih, border tipis + bayangan halus, aksen biru/ungu; **teks status hidup HIJAU
(#14532d) dan mati MERAH (#7f1d1d)**, pil `✓ ONLINE`/`✕ OFFLINE` atau `AKTIF`/`MATI` dengan latar mint
vs merah-muda. Jangan beralih ke tema gelap hanya karena situs lain gelap — operator pernah menegur tepat
soal ini ("tampilan tetap kamu pakai putih"). Angka monospace, cincin CPU (`conic-gradient` via CSS var
`--p`), segmen tab AKTIF/MATI dengan badge jumlah, modal setelan dari bawah di ponsel dan tengah di desktop.

### Jebakan tema terang (ringkas; detail di `references/tema-terang-dan-grafik.md`)
- **Tata kelas yang benar-benar di-set JS**: `status ok/off` (bukan `.on`), `tirai buka`, `rfr jalan`, `pil on/off/non`, `dhidup/dmati` — grep `className`/`classList` sebelum menulis CSS.
- **Grafik trafik**: sumbu ganda (RX kiri, TX kanan) + label Mbps + legenda "skala kiri unduh, kanan unggah"; gambar unggah dulu, unduh di atasnya.
- **Mobile 390**: tombol akses jadi ikon saja, sembunyikan maskot mini; tombol ber-`style` inline ditimpa `!important`.
- **Maskot gelap** butuh panggung radiasi terang di belakangnya.

