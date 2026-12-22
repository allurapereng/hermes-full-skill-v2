## Gerbang nilai: kandidat kelas wajib berdana DAN bisa diambil

Mesin kelas dinilai dari alamat **berdana** yang diproses, bukan dari jumlah percobaan atau jumlah kandidat di
antrean. Jadi setiap kandidat disaring DUA syarat sebelum masuk antrean uji fork, dan yang gagal diarsipkan
ber-alasan (bukan dihapu, bukan diuji).

1. **Syarat 1 — ada saldo.** Ukur di kontraknya sendiri dalam satu lintasan: native (`eth_getBalance`) **plus**
   stablecoin dan WETH/WBNB (`balanceOf` kontrak). Simpan `nilai.ada_nilai`. Tanpa saldo (>0 di salah satu) →
   verdict `kandidat-kosong`, tulis ke arsip ber-alasan, **jangan** masuk antrean. Mengukur hanya native melewatkan
   kontrak yang isinya USDC/WETH, dan mengukur hanya USDC melewatkan yang isinya ETH.
2. **Syarat 2 — ada jalur self-executable.** Saldo saja tidak cukup: uji fork harus membuktikan pemanggil acak
   benar-benar memindahkan dana (profit > 0). Kelas `owner0`/`proxy-admin-EOA` yang berdana tetap GAGAL bila dana
   terlindungi kunci admin — hasil fork-nya `upgrade oleh penyerang: ditolak` + `profit: 0` (honest zero).

Konsekuensi operasional: antrean kelas yang tidak disaring membengkak dengan kandidat kosong (rasio nyata >90%
kosong pada sapuan kontrak baru) dan membakar waktu di uji fork yang pasti nol; bahkan satu-satunya kandidat
berdana pun bisa honest-zero. Bila satu kelas gagal Syarat 2 di banyak kandidat, **pindah kelas** (likuidasi,
x402, bounty kode) — jangan menambah alamat. Terapkan gerbang yang sama pada produsen kandidat mana pun, dan
log yang dibuang ke berkas terpisah supaya rasionya bisa diaudit.

