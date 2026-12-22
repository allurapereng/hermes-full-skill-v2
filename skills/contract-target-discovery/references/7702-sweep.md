# Sapuan akun EIP-7702 — siapa yang dibayar

Kelas ini menang cepat tapi sering TIDAK menghasilkan uang bagi penyerang baru, karena hasil sapu dikirim ke kolektor milik delegate, bukan ke `msg.sender`.

## Mekanisme yang terbukti dari tx nyata

- Penyapu tidak mengirim satu authorization per korban. Ia memakai **akun batch miliknya sendiri** (`to` = akun ber-7702 ke delegate-nya) lalu mengirim `authorizationList` berisi self-auth dengan nonce berurutan (mis. `0x3a2ae…0x3a2b2` untuk 5 korban) dan satu calldata batch.
- `sweepNative(uint256)` = `SELFBALANCE` lalu `CALL(kolektor, value=saldo)`; kolektor dibaca dari `collector()` (`0x66d003ac`). Varian token: sweep token (`0xe90a182f`).
- Semua handler revert bila `CALLVALUE != 0` → saldo korban harus sudah ada SEBELUM delegasi, atau lewat tx type-4.
- Gas ~136.000 untuk 5 korban; tip sangat kecil (0,002 gwei) cukup karena tidak ada kompetisi.

## Kapan menang, kapan tidak

- Menang mudah terhadap penyapu pasif (diukur: 1 tx per ±1.500 blok) — 5/5 percobaan status 1, korban jadi 0.
- **Kalah secara ekonomi** bila delegate mengirim ke kolektornya: saldo kita tetap 0 walau tx sukses. Cek `collector()` dan cari opcode `CALLER` di jalur `sweepNative`; salinan delegate yang beredar di Base bisa rusak (fallback hanya meneruskan `msg.value` ke EOA tetap).
- Akun 7702 yang masih bersaldo dan ber-delegate ke ERC-4337 (`execute` dijaga `CALLER == EntryPoint`) TIDAK bisa disapu paksa — butuh kunci owner.

## Cek cepat sebelum membuang waktu

1. `eth_getCode` akun korban berawalan `0xef0100` + alamat delegate.
2. Baca `collector()` delegate; kalau bukan wallet kita dan tidak ada `CALLER`, anggap nol.
3. Baru hitung profit; jangan kirim hanya karena simulasinya lolos.

## Populasi

Sensus 1.300 blok hanya menemukan 401 otorisasi, 30 delegate, dan 3 akun bersaldo (0,1586 ETH gabungan) — semuanya kelas 4337. Artinya menunggu korban acak lebih produktif daripada menyapu massal, dan hasilnya receh (80–100 gwei per akun) kecuali delegate-nya membayar pemanggil.
