# Penyapu EIP-7702: cara mengenali, menilai, dan mendahului bot

Ditulis dari kerja nyata 2026-12-17 di mainnet. Semua angka terukur, bukan perkiraan.

## Kenapa `funded` sering tidak bisa diambil

- Dua alamat hasil derivasi (idx 155 & 189 dari seed demo) berisi 0.0000004748 dan 0.0000001446 ETH.
- `eth_getCode` keduanya = `0xef0100` + `8a67b5020ee254ef48e3b6a04927f39baf7e408a` (delegasi EIP-7702).
- Bytecode delegate (717 byte) hanya memuat SATU konstanta alamat (USDT `0xdac17f95…`) dan 7× opcode `CALLER`:
  fungsi `sweepNative(uint256)` mengirim seluruh saldo ETH ke **pemanggil**, tanpa izin.
- Bot `0x34f41c98…` memantau dan memanggil `sweepNative(0)` dalam < 12 detik setelah saldo naik:
  - topup 0.000060 ETH → disapu, tx bot `0x4b4df6089ec33752ef6d8f6ef59c0f2220878306434094ae3399c127a13ca4cc`.

Kesimpulan: saldo kecil di alamat ber-7702 adalah milik siapa pun yang paling cepat memanggil.

## Kesalahan yang sudah dibayar

1. **Kirim ETH biasa ke alamat ber-7702.** `receive()` delegasinya revert: tx status `0x0`, `gasUsed` tepat
   `0x5208` (21.000), saldo tidak pindah, gas hangus. Butuh gas ≥ 80.000.
2. **Topup lalu sapu (dua transaksi).** Selalu kalah: bot memanggil sweep lebih dulu, topup kita ikut dibawa.
3. **Topup kecil + tip tinggi (0,9 gwei) + poll 120 ms.** Masih kalah; tip tidak menembus karena bot
   bereaksi pada blok, bukan pada harga gas.

## Metode yang TIDAK bisa disela

Satu transaksi, pengirim = penerima hasil sweep:

```
to    = alamat korban (ber-7702, delegate penyapu)
value = topup gas (boleh 0 bila korban sudah punya saldo > gas)
data  = 0x3cf3a025 + 32 byte nol      # sweepNative(0) = sapu seluruh ETH ke msg.sender
gas   = 150000
```

Ditandatangani dompet kita. Saat tx dieksekusi: nilai kita masuk, kontrak delegasi menyapu seluruh saldo
(termasuk dust lama + topup kita) ke `msg.sender` = kita. Bot tidak punya celah waktu.

Bukti metode jalan: tx `0x8f68f7bc438bf2dbbb52be145c5e89d616051fb479e3597c32e357b2fdba4fba`
(status 1, gasUsed 30.687). Saat itu dust korban sudah keburu diambil bot, jadi hasilnya hanya nilai kita
kembali minus gas — tetapi mekanismenya terbukti.

## Gerbang ekonomi (wajib)

| Besaran | Angka mainnet 17 Des 2026 |
|---|---|
| gasPrice | 0,15–0,2 gwei |
| biaya tx sweepNative (≈31.000 gas) | ≈0,0000062 ETH |
| ambang layak (3× biaya) | ≥ 0,00002 ETH |
| dust tipikal alamat 7702 terbengkalai | 0,0000001–0,0000005 ETH (tidak layak) |

Aturan: **jangan sapu bila saldo < 0,00002 ETH** kecuali sekadar membersihkan; hasilnya rugi gas.

## Mencari kandidat baru

Alamat ber-7702 lahir dari transaksi tipe `0x4`, tetapi `authorizationList[].address` adalah alamat
**kontrak delegate**, bukan pemilik alamat yang didelegasikan. Pemilik harus dipulihkan dari tanda tangan:

1. Pesan = `0x05 || rlp([chainId, delegate, nonce])`, lalu `keccak`.
2. `eth_keys.keys.Signature(vrs=(yParity, r, s))` — `yParity` HARUS 0/1; memberi 27 langsung ditolak
   `BadSignature`.
3. `recover_public_key_from_msg_hash(...).to_canonical_address()` = alamat pemilik.
4. Ambil `eth_getCode` alamat pemilik; harus berawalan `0xef0100` (kalau kosong, otorisasi belum aktif).
5. Baca saldo; sapu dengan metode atomik di atas bila lolos gerbang ekonomi.

Skrip: `scripts/scan_7702.py` (`--blok`, `--min`, `--sapu`, `--maks`, `--naik`). Saat mengirim, alamat
`to` WAJIB di-`to_checksum_address()` dulu — `eth_account` menolak bentuk lain sebagai field tidak sah.

## Klasifikasi delegate (WAJIB sebelum menyapu)

Bentuk kode menentukan siapa yang dibayar. Empat kelas terukur:

| Delegate | Ukuran | CALL | CALLER | Perilaku `sweepNative(0)` |
|---|---|---|---|---|
| `0x8a67b502…` | 717 B | 13 | 7 | mengirim SELURUH saldo ke pemanggil — ini yang menguntungkan |
| akun pintar ERC-4337 (mis. `0x7702cb55…`, EntryPoint `0x4337084d…`) | 6.636 B | 16 | 7 | hanya sebagian kecil, ke pemilik/beneficiary — pemanggil TIDAK dapat |
| proxy 7702 `0x535023ed…` | 423 B | 0 | 3 | status 1, saldo tidak berpindah sama sekali |
| penyapu lain `0x7785a22f…` | 1.801 B | 2 | 2 | status 1, saldo tetap (arg 0 maupun arg = saldo) |

Aturan saring: `100 < ukuran < 1.000` dan `CALL ≥ 5` dan `CALLER ≥ 3`. Di bawah itu jangan dibuang gas.

**`eth_call` sukses bukan bukti.** Kontrak dengan fallback (dan proxy) membalas sukses untuk calldata apa pun,
termasuk yang tidak melakukan apa-apa. Uji akhir hanya: kirim tx, lalu bandingkan saldo target sebelum/sesudah.

Hasil pemindaian nyata: dari 1.335–1.548 otorisasi, hanya 0–3 alamat per 250–700 blok yang memakai delegate
kelas pemanggil, dan saldonya hampir selalu 0 karena sudah disapu bot. Kandidat besar (0,949 / 0,069 / 0,059 ETH)
semuanya jatuh di kelas 4337 — bukan milik pemanggil.

## Pagar

- Dompet penyerang harus punya gas; tx atomik membawa `value` topup, jadi dompet harus mampu menutup
  `value + gas × maxFee`. Cek sebelum kirim.
- Saldo alamat yang masih AKTIF dipakai pemiliknya juga ikut tersapu — itu wajar, bukan salah alat.
- Jangan menyapu token (delegate hanya menyentuh ETH; `sweepNative(0)` argumen 0 = mode ETH).
- Simpan tx hash tiap percobaan; tanpa hash, klaim hasil tidak sah.
