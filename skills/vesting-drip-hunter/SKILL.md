---
name: vesting-drip-hunter
description: "Panen faucet/drip/vesting berulang dari kontrak."
version: 1.2.0
author: Hermes Agent
license: MIT
tags: [web3, faucet, vesting, claim, automation, foundry]
triggers:
  - "kontrak punya drip/tap/faucet/claim/vesting"
  - "cari kontrak yang membayar berulang ke pemanggil"
  - "ulang klaim sesuai cooldown"
dependencies: [python3, foundry-cast, rpc-evm]
metadata:
  hermes:
    tags: [web3, faucet, vesting, claim, automation, foundry]
    requires_toolsets: [terminal]
    related_skills: [contract-target-discovery, contract-mass-triage, onchain-security-toolkit]
---
# Panen yang berulang: drip, faucet, vesting

Kelas ini berbeda dari "tembak sekali". Yang dicari adalah fungsi yang **membayar ke pemanggil,
berulang setelah jeda**. Nilainya kecil per panggilan tapi berlipat, dan sering tanpa penjaga
karena memang dirancang publik.

## When to Use

- Ada kontrak dengan kata `drip`, `tap`, `faucet`, `claim`, `release`, `vesting`, `stream`, `harvest`
  di ABI/bytecode-nya dan saldo token di dalamnya.
- Sudah pernah membayar sekali dan perlu dikunjungi lagi saat cooldown habis.
- Mau menyaring cepat mana kandidat yang benar-benar membayar tanpa membakar gas.

Bukan untuk: menemukan alamat kontrak kandidat dari nol (`contract-target-discovery`), triase massal
banyak kontrak sekaligus (`contract-mass-triage`), atau membedah kontrak untuk bug non-pembayaran
(`onchain-security-toolkit`).

## Procedure

1. **Pastikan fungsi itu ADA**, jangan menebak: ambil selektor PUSH4 dari bytecode lalu terjemahkan.
   ```bash
   python3 /root/.hermes/skills/contract-target-discovery/scripts/pilih_selector.py \
     --berkas daftar.txt --rantai 8453 --keluar SEL.jsonl
   ```
2. **Saring pemegang dana**: buang EOA (`eth_getCode` <= 2 byte), buang kontrak tanpa saldo token.
3. **Uji tanpa biaya**: `eth_call` dengan `--from` wallet kita; yang revert dibuang.
4. **Tembak dan ukur**: kirim tx, lalu bandingkan saldo kita sebelum/sesudah. Bukti sah =
   log `Transfer` penerima kita, atau saldo kita naik. `status 1` saja bukan bukti. **Delta wajib dua bacaan
   yang sepakat** (baseline = MIN dua bacaan, delta = MIN dua bacaan sesudah jeda ~3 dtk): bacaan tunggal tepat
   selepas `cast send` membaca state basi dan pernah melaporkan "BAYAR" padahal saldo tetap.
5. **Catat cooldown**: bila revert berikutnya berbunyi `cooldown|wait|too soon|already claimed`,
   baca angkanya dari pesan/revert data dan hitung waktu kunjungan berikutnya.
6. **Ulang otomatis**: `scripts/drip_ulang.py` mengunjungi lagi kontrak yang pernah membayar
   sesuai jeda, dan berhenti bila 2x berturut revert permanen (mis. `not eligible`).

## Pitfalls

- **`eth_call` tidak pernah revert pada kontrak ber-fallback** - `gasUsed ~ 22.080` + `logs` kosong
  artinya fungsi tidak ada, bukan temuan. Bukti hanya lewat receipt.
- **Saldo kontrak berubah sendiri** pada pool/pair; jangan pakai perubahan saldo kontrak sebagai bukti,
  pakai saldo KITA.
- **Jangan mengulang terlalu cepat**: sebagian kontrak memblokir dan memperpanjang cooldown.
- Fungsi `release()` pada vesting biasanya butuh alamat beneficiary dan hanya membayar beneficiary -
  kalau dompet kita bukan beneficiary, hasilnya nol. Kandidat terbaik: faucet yang mengirim ke `msg.sender`.
- **`claim()` bisa menarik dana MASUK ke kontrak, bukan ke pemanggil.** Tx sukses (`status 1`), saldo kita 0, tapi log `Transfer` menunjukkan penerima = alamat kontrak. Jangan ulangi klaim itu buta: periksa apakah kontraknya ERC20 (share) - bila `balanceOf`/`totalSupply` revert dan `withdraw(uint256)` revert untuk semua nominal sementara `rescue`/`rescueEth` dijaga `OwnableUnauthorizedAccount`, dana terkunci di kas kontrak dan kelas ini hanya berguna kalau kita jadi pemilik/pemegang share.
- **Klaim presale/IDO membayar porsi pembeli terdaftar.** Sepuluh klaim presale bisa tampak "berhasil" semuanya dengan hasil nol; tandai kontrak seperti ini mati untuk wallet acak dan jangan habiskan gas di sana tanpa mendaftar.
- **Farm/vault membayar hanya bila kita punya posisi.** `claimRewards()`/`exit()` pada 13 kontrak sukses dipanggil tapi hasil nol (`No rewards to claim`); `harvest()` pada pool sukses tapi fee-nya ke treasury/strategi, bukan `msg.sender`. Sebelum menembak kelas ini, cek apakah kontrak menyimpan `balanceOf(user)` > 0 - kalau tidak, kelas ini hanya berguna setelah deposit.
- **Fungsi `drip()`/`tap()` hampir tidak ada di lapangan** - dari 178.672 baris signature hanya 1.032 yang cocok dan yang bersaldo nol; seluruh kandidat nyata memakai `claim()`/`claimTokens()`/`faucet()`/`mint()`. Corongnya: 99.699 alamat -> 973 `eth_call` -> 18 lolos -> 16 membalas `0x0`. Jangan menyusun strategi di sekitar kata `drip`; susun di sekitar siapa yang menerima bayaran.
- Faucet sering butuh syarat (holder minimum, satu alamat sekali, jam kerja). Revert yang menyebut
  syarat itu **bukan kegagalan alat** - catat dan lewati.

### Bentuk standar kontrak vesting (2026-12-21)

- **OpenZeppelin `VestingWallet` v5.x**: `constructor(address beneficiary, uint64 startTimestamp, uint64 durationSeconds)`
  memakai `Ownable(beneficiary)`. `release()` **tanpa argumen** mengirim seluruh aset native yang
  `releasable()` ke **beneficiary** (owner), bukan ke `msg.sender`. Untuk ERC20 pakai `release(address token)`.
  Ada juga `releasable()`, `vestedAmount(uint64)`, `start()`, `duration()`, `end()`, `released()`.
  Konsekuensi: memanggil `release()` dari wallet lain hanya membayar beneficiary - dan siapa pun bisa
  memicunya, jadi tidak ada gunanya kecuali kita beneficiary (atau sudah memegang `owner`).
- **Faucet ERC20 publik** (pola umum, mis. kontrak audit Code4rena/`ERC20Faucet`): simpan `mapping(address => uint256) lastClaim`,
  `amount` tetap per klaim, cek `block.timestamp >= lastClaim[msg.sender] + cooldown`, lalu `transfer(msg.sender, amount)`.
  Yang penting dibaca: `amount` dan `cooldown` dari storage/konstanta, bukan ditebak dari revert.
- Untuk faucet yang membatasi `msg.sender` via `tx.origin`/`isContract`, `eth_call --from` EOA bisa lolos
  padahal tx nyata revert - uji satu tx kecil dulu.

## Kelas saudara (otomatis)

- `mint_jual.py` + `mint_pindai.py` - token dengan `mint` publik: cetak, jual ke pool WETH.
  Gerbang: pool WETH likuiditas >= 1e16, hasil quote jual >= 200x gas. Jalankan lewat PM2 `mint-ulang`.
- `proxy_rebut.py` - proxy yang admin/owner-nya hilang: `upgradeTo(impl sama)` lalu `changeAdmin(ke kita)`.
- `fire_queue.py` - penembak antrean generik ber-gerbang; dipakai kelas hadiah (`SEL-REWARD`) dan AC.

- **Isi argumen secara kontekstual, jangan seragam.** Urutan makna hampir selalu `(token, penerima, jumlah)`: alamat pertama = token yang dipegang, alamat kedua = wallet kita, `uint` = besar; `address[]` perlu encoding ABI benar (offset, panjang, isi) - bukan string tempel. Argumen yang salah memberi revert menyesatkan seperti `NotPool`.
- **Catat alasan gugur per baris** (`NotOwner`, `NotPool`, `FunctionNotImplemented`, `only next guardian`): daftar kosong tanpa alasan tidak bisa diperbaiki; alasan bernama langsung menunjuk perbaikan berikutnya.
- **Jangan kunci antrean pada kegagalan transien.** `timeout`/RPC kosong bukan alasan menandai baris selesai; hanya revert yang jelas atau tx terkirim yang boleh mengunci.
- **Pagar nilai sebelum tembak**: kontrak harus memegang >= $0,05 (USDC+WETH). Kontrak berdebu hanya membakar fee.

## Verifikasi
- Hitung: jumlah kontrak diperiksa, jumlah tx, jumlah yang benar-benar membayar, total nilai masuk.
- Satu kontrak cukup diuji 3 varian argumen (`token`, `wallet`, `besar`); lebih dari itu jarang berubah.
- Ledger wajib memuat alasan gugur, bukan hanya hasil; laporan menyebut jumlah gugur ber-`NotOwner`/`NotPool` agar jelas mana yang tertutup penjaga dan mana yang perlu argumen lain.
- Periksa penerima di log receipt (`Transfer` topic ke-2/who), bukan hanya status tx: klaim yang menarik ke kas kontrak terlihat "berhasil" tapi bukan uang kita.
- Periksa ulang satu hasil dengan `cast receipt <tx>`: harus ada log `Transfer` ke wallet kita.
- Kontrol negatif: panggil fungsi yang tidak ada -> harus `gasUsed ~ 22.080` + `logs` kosong; kalau alat melaporkan temuan, alatnya salah.

## Skrip

- `scripts/drip_ulang.py` - pengulang berbasis cooldown. Input `SEL-HASIL.jsonl` + daftar kandidat,
  tulis `DRIP-ULANG.jsonl`, kirim notifikasi bila membayar.
- Alat tembak umum: `/root/ladang-dana/tembak_sel.py` (`--sel SEL.jsonl --maks N`).
- Pemindai pool/pair untuk surplus (kelas saudara): `/root/ladang-dana/skim_buru.py`.

## Sumber diperiksa

- `https://raw.githubusercontent.com/OpenZeppelin/openzeppelin-contracts/v5.6.1/contracts/finance/VestingWallet.sol` - `release()`/`release(address)` mengirim ke beneficiary (owner), `releasable()`, `vestedAmount`, konstruktor (dibuka 2026-12-21).
- `https://github.com/code-423n4/2025-11-sukukfi/blob/main/src/ERC20Faucet.sol` - pola faucet ERC20 dengan `lastClaim`/cooldown per alamat (hasil pencarian 2026-12-21; tidak dibuka).
- `https://github.com/OpenZeppelin/openzeppelin-contracts/blob/master/contracts/finance/VestingWallet.sol` - versi master, komentar perilaku beneficiary (hasil pencarian 2026-12-21; tidak dibuka).
