## Menembak claim/drip (fungsi tanpa argumen)

Kelas paling murah untuk dicoba: `withdraw()`, `withdraw(address)` , `sweep(address)`, `rescue(address)`,
`rescueTokens(address)`, `recoverERC20(address)`, `withdrawERC20(address)`, `claim(address)`, `collect(address)`,
`emergencyWithdraw()`, `drip()`, `tap()`, `harvest()`, `poke()`, `redeem(uint256)`, `exit()`.

- Ambil selector dari 4byte.directory (`?text_signature=claim()`) atau `cast sig "claim(address)"` — jangan mengarang hex.
- **Urutkan kandidat berdasarkan NILAI SALDO, bukan flag apa pun.** Flag `prioritas`/`menarik` biasanya menandai kontrak berkode kecil bersaldo nyaris nol; mengurutkannya lebih dulu membuat ratusan percobaan habis tanpa satu pun berisi dana.
- Batasi percobaan per kontrak (2 selektor paling mungkin), lalu lanjut. Menghabiskan 10 selektor di satu kontrak ber-fallback membakar gas tanpa informasi.
- **Gerbang sebelum kirim (gagal satu = lewati TANPA tx):**
  1. Kontrak memegang nilai ≥ $0,05 (USDC + WETH/WBNB setara lewat `balanceOf` kontrak) — di bawah itu transaksi hanya membakar fee.
  2. **Baca dulu SIAPA YANG DIBAYAR:** `owner()`, `beneficiary()`, `recipient()`, atau topik `Transfer` pada tx sejenis. Penerima EOA asing = pintu terbuka tapi dana bukan milik pemanggil (`withdraw()` pada kontrak berisi 5,33 ETH tetap kosong bagi kita). `eth_call` lolos saja tidak cukup.
  3. Gas cukup di rantai itu; kalau tidak, simpan calldata sebagai antrean saja.
- Ciri pintu **self-service** (butuh posisi/pemilik, bukan gratis): `sync()` hanya menyelaraskan reserve, `skim()` nol selama saldo = reserve, `unpause()` mengubah status, `withdraw*()` membayar `owner()`. Menembak ketiganya beruntun tanpa cek penerima = 15–25 tx kosong.
- Hitung kemajuan per KONTRAK yang diproses, bukan per percobaan; kalau penghitung menambah di dalam loop selektor, `maks` habis di satu alamat.
- **Daftar selektor generik punya hit-rate hampir nol** pada kontrak yang isinya pool/router/vault aktif: 173 percobaan dengan 10 selektor tebakan = 0 dana pindah. Batas ini bukan alasan berhenti, tapi alasan mengganti cara (lihat di bawah).

