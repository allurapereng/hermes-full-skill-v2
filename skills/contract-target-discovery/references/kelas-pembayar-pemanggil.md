# Kelas yang MEMBAYAR PEMANGGIL (bukan pintu berisi)

Di jalur tanpa modal, yang selama ini gagal adalah kelas "pintu berisi": kontrak memegang dana, fungsi
terbuka, tapi yang dibayar adalah `owner()`/posisi pemilik. Kelas yang benar-benar membayar pemanggil
punya bentuk lain — bayarannya DIKODE untuk `msg.sender` sebagai insentif. Ini yang perlu dikejar.

## Bentuk kelasnya

| kelas | siapa yang dibayar | syarat (bukan izin) |
|---|---|---|
| bonus likuidasi (Aave/Compound/Morpho & fork-nya) | pemanggil `liquidationCall`/`liquidate`/`absorb` | posisi orang lain punya HF<1 |
| keeper tip (`harvest`, `poke`, oracle push) | pemanggil, sebagian dari fee | pekerjaan dibayar saat memanggil |
| bounty on-chain | pencatat/penyelesai | bukti aksi yang sudah tercatat |

Kuncinya membedakan **gerbang IZIN** dari **gerbang SYARAT**. Gerbang izin (`onlyRole`, `Ownable`, key
ber-`msg.sender`) = tertutup untuk kita. Gerbang syarat (HF<1, sudah waktunya, belum diklaim) = kita
memang bisa memenuhinya.

## Cara mengujinya (murah, tanpa gas)

1. `eth_call` fungsi target dari **alamat mati** (`0x…dEaD`) DAN dari wallet kita.
   - Revert IDENTIK untuk keduanya = tidak ada gerbang izin; yang tersisa hanya syarat. Contoh nyata:
     `HealthFactorNotBelowThreshold` (`0x930bb771`) dari alamat acak maupun wallet sendiri.
   - Revert berbeda / `AccessControlUnauthorizedAccount` = tertutup, jangan lanjut.
2. Ukur bayarannya di fork (anvil), bukan dari dokumentasi: majukan waktu/geser harga supaya syarat
   terpenuhi, jalankan panggilan sebagai wallet kita, lalu hitung delta saldo dalam satuan aslinya dan
   konversi dengan oracle kontrak itu sendiri.
3. Kontrol negatif se-kelas wajib: satu panggilan saat syarat TIDAK terpenuhi harus revert dengan alasan
   syarat, bukan sukses.

Hasil ukur contoh (Aave V3 Pool Base `0xA238Dd80C259a72e81d7e4664a9801593F98d1c5`,
`liquidationCall(address,address,address,uint256,bool)` selektor `0x00a718a9`): bayar 1.000 USDC → terima
0,02357140 cbBTC = bonus kotor **+$58,17 (5,82% notional)**; net **+$57,66** setelah fee flash loan 0,05%
+ gas (~418.106 gas). Modal: lebih baik **nol** lewat flash loan (Balancer V2 Vault fee 0,
`0xBA12222222228d8Ba445958a75a0704d566BF2C8`) daripada memakai tabungan sendiri.

## Realitas yang harus diucapkan sebelum menjanjikan untung

- **Frekuensi rendah.** Pindai peminjam dulu (HF semua posisi); saat diukur, dari 241 peminjam Base tidak ada
  satu pun HF<1 dan yang terendah 1,02518. Likuidasi hanya ~2/hari per 300.000 blok.
- **Bot MEV menang di blok yang sama.** Wallet biasa tanpa keunggulan latensi hampir tidak pernah dapat slot;
  mesin ini bersifat OPPORTUNISTIS (menunggu pasar), bukan sumber penghasilan harian. Katakan itu apa adanya.
- Sistemnya tetap layak dibangun karena biaya diamnya nol: pemindai HF hanya baca, eksekutor baru bergerak
  saat syarat muncul, dan pagar laba (net > 3–5x gas) tetap dipasang.

## Yang TERBUKTI BUKAN jalur gratis

- `claimTips`/`withdrawTips`/`claimBounty` (147 alamat Base diperiksa, 38 pasangan selektor nyata, 0 hidup
  dari wallet acak): membayar pihak yang ber-entitlement, revert `Nothing to claim` / `No tips to withdraw` /
  `Only owner can withdraw!`. Punya nilai hanya bila kita lebih dulu jadi pemberi jasa ber-entitlement.
- `harvest()` pada pool sering mengirim fee ke treasury/strategi, bukan ke `msg.sender`.
- `claimFees()` bisa sukses tapi fee protokol sudah diklaim pihak lain (dan versi ber-argumen pool tidak bisa
  ditebak lokal — lihat pitfall di SKILL.md).
