# Skim surplus — uang nganggur di pool

Pool V2/Solidly menyimpan `reserve` internal. Bila saldo token riil di pool LEBIH BESAR dari reserve
(donasi, refund, transfer tak sengaja), selisihnya boleh diambil siapa pun lewat `skim(to)`.
Ini kelas paling murah: satu panggilan, tanpa argumen rumit, dan hasilnya langsung ke wallet kita.

## Selektor & factory yang BENAR (terverifikasi)

| DEX | Factory | getPool/getPair | Panggilan |
|---|---|---|---|
| Sushi V2 | `0x71524B4f93c58fcbF659783284E38825f0622859` | `getPair(address,address)` `0xe6a43905` | saldo vs reserve |
| BaseSwap V2 | `0xFDa619b6d20975be80A10332cD39b9a4b0FAa8BB` | `getPair(address,address)` `0xe6a43905` | idem |
| Aerodrome volatile | `0x420DD381b31aEf6683db6B902084cB0FFECe40Da` | `getPool(address,address,bool)` `0x79bc57d5` arg ke-3 `0` | idem |
| Aerodrome stable | sama | sama, arg ke-3 `1` | idem |

`skim(address)` = `0xbc25cf77`. `getReserves()` = `0x0902f1ac` (kembalikan `r0`,`r1`,`ts` 32 byte masing-masing).
`token0()` = `0x0dfe1681` untuk menentukan reserve mana milik token mana.

Jangan hafal alamat factory: ambil dari router resminya (`defaultFactory()`), karena alamat yang beredar di
artikel sering tidak berkode. Verifikasi tiap selektor dengan `cast sig "<tanda tangan>"`.

## Procedure

1. Token list lebar (`TOKEN-<chain>.txt` dari Uniswap token list + CoinGecko `include_platform`).
2. Enumerasi pair paralel (14 worker) dari keempat factory untuk pasangan token↔WETH dan token↔USDC.
3. Untuk tiap pair: baca `token0`, `getReserves`, lalu `balanceOf(pair)` kedua token.
4. `surplus = balance − reserve`; simpan hanya surplus > 0 dengan nilai USD > ambang (USDC 6 desimal,
   WETH × harga WETH).
5. Uji `eth_call skim(wallet)` — revert = lewati pair itu.
6. Kirim tx, lalu bukti: ada log `Transfer` bertujuan wallet kita, atau saldo kita naik.
7. Ulangi berkala; surplus terbentuk lagi dari aktivitas pemakai.

## Pagar

- Ambang USD kecil (0,05) sudah cukup — biaya tx ~0,0002 USD di Base.
- Gas floor 0,0008 ETH; berhenti dulu bila di bawah itu.
- Satu tx per pair per putaran; jangan menembak pair yang sama berulang dalam satu menit.
- `min-liq`/`min-usd` terlalu tinggi membuat hasil selalu kosong; surplus nyata biasanya bernilai sen sampai dolar.

## Alat siap pakai

Implementasi lengkap (enumerasi factory → surplus → `eth_call skim` → kirim + verifikasi delta): `/root/onchain-hunt/skim_buru.py`, dijalankan sebagai loop service (`loop_skim.sh`, saklar `SKIM-STOP`). Token list `/root/ladang-dana/TOKEN-BASE.txt`. Tool ini hanya mengirim Telegram bila tx terkirim.

## Pitfalls

- **Biaya enumerasi mendominasi, bukan pemeriksaan.** 500 token × 3 factory ≈ 1.500 `eth_call` hanya untuk daftar pair; pasangan USDC jarang menghasilkan surplus, jadi pakai pasangan WETH saja dan thread tinggi (± 45) agar satu putaran selesai dalam hitungan menit. Pasangan USDC hanya berguna bila tokennya sendiri stable.
- **Frekuensi nyata rendah: 280 pool diperiksa → 0 surplus.** Perlakukan ini pemungut receh ber-kesabaran, bukan sumber utama; jalankan sebagai loop/jeda panjang dan hanya kirim notif saat tx benar-benar terkirim.
- **Surplus terbentuk justru dari token ber-fee/reflection** (transfer memotong saldo sehingga `balance > reserve` permanen). Token refleksi BSC adalah target paling produktif; token normal hampir selalu `balance == reserve`.
  → enumerasi mengembalikan 0 pair TANPA error. Gejalanya: log berhenti di "0 pair" padahal tokennya ada.
- Alamat factory Aerodrome lama `0x420DD381b53Ee8A21260674d77c6E4DAf6AA0c4A` **tidak berkode**; yang benar
  `0x420DD381b31aEf6683db6B902084cB0FFECe40Da`.
- Saldo pool berubah sendiri karena trader — bukti tetap saldo/log KITA, bukan `balanceOf(pair)`.
- Pair Solidly (Aerodrome) bisa `stable=true`; reserve-nya di unit berbeda dan surplusnya jarang; coba volatile dulu.
- Token dengan `token0==WETH` membuat perhitungan reserve harus dibalik — salah sisi = surplus palsu.
- Pool yang `getReserves()`-nya revert (bukan V2/Solidly) akan lolos enumerasi tapi selalu gagal di skim; saring dengan satu `eth_call` sebelum hitung.
