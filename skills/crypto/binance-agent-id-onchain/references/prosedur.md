# Prosedur

## Prosedur

### 1. Verifikasi dulu, sebelum menulis satu baris karya

```
python3 scripts/agent_id_check.py 0x<wallet> [0x<wallet2> …]
```

Skrip itu mencetak per wallet: `bnb`, `nonce`, `balanceOf`, dan `handle`. Tiga pembacaan itu sudah cukup memutuskan:

| yang terlihat | artinya |
|---|---|
| `balanceOf 0` | belum ada Agent ID → semua langkah berikutnya akan revert, hentikan pekerjaan berbayar |
| `balanceOf 1`, `handle ""` | mint sedang berjalan / gagal di tengah; periksa ulang beberapa menit kemudian |
| `balanceOf 1`, `handle "nama"` | siap dipakai; pakai `handle` untuk laporan, bukan alamat saja |
| `nonce 0` + `bnb > 0` | dana ada tapi belum ada transaksi keluar — biasanya mint belum diklik |

Jangan menyimpulkan dari screenshot aplikasi: aplikasi bisa menampilkan dompet utama sementara gerbang membaca
Agentic Wallet. Registry adalah satu-satunya sumber kebenaran.

### 2. Kalau belum punya: klaim harus lewat aplikasi Binance

Klaim Agent ID **gratis**, tetapi hanya bisa dilakukan di dalam Binance Wallet (banner "Claim your unique Agent ID"):
butuh Agentic Wallet + KYC + gas ≥0,0001 BNB. CLI `baw` hanya membantu pairing, bukan klaim.

- **Gas dibayar dari Agentic Wallet, bukan dompet utama dan bukan exchange.** Agentic Wallet punya alamat sendiri;
mengisi BNB ke dompet utama atau ke alamat sembarang tidak akan menghidupkan tombol mint. Kirim BNB (BEP-20) ke
alamat Agentic Wallet, lalu buka ulang layar klaim agar saldo terbaca.
- Setelah mint, selalu konfirmasi lewat `scripts/agent_id_check.py` — jangan percaya pesan "berhasil" di layar.

### 3. Kalau langkah berikutnya memanggil kontrak pihak ketiga

Ada DUA jalur, dan yang pertama jauh lebih andal karena bisa dijalankan agen penuh.

**Jalur A — CLI `baw` (utamakan ini).** `baw contract-call` ADA dan bisa memanggil kontrak apa pun dari Agentic
Wallet, tanpa browser dan tanpa kunci privat di mesin kita:

```
baw --version                                   # v1.12.0 teruji; cek `baw contract-call --help` dulu
baw wallet status --json                        # {"status":"UNCONNECTED"} = belum paired
baw auth signin --json                          # → qrCodeId, urlForWeb (https://app.binance.com/uni-qr/XXXX),
                                                #   pairingCode (6 hex), expireAt (±30 menit)
baw auth verify                                 # setelah operator menyetujui di app
baw wallet address --json                       # WAJIB cocokkan dengan alamat pemegang Agent ID
baw wallet agent-id --json                      # {claimed, handle, agentId} — verifikasi cepat setelah mint
baw wallet balance --json                       # saldo per chain; pastikan chain 56 masih punya gas sebelum register
baw contract-call preview --binanceChainId 56 --from 0x<agentic-wallet> --to 0x<kontrak> \
    --value 0 --inputData 0x<calldata>
baw contract-call execute                       # operator approve satu transaksi di app
```

Preview mensimulasikan transaksi lebih dulu (`--gasLimit` adalah plafon, bukan bypass): kalau `preview` gagal,
jangan paksa `execute`. Operator hanya perlu menekan Approve — tidak perlu menavigasi dApp.

Empat gerbang yang harus dilewati berurutan, semuanya terbukti di lapangan:

1. **Developer Mode wajib ON, dan hanya bisa dinyalakan dari app.** Tanpa itu setiap `contract-call` dibalas
   `SERVICE_ERROR 351801 "Developer mode is not enabled. Please enable it in the App first."` — bukan salah
   calldata, bukan salah wallet. Baca statusnya `baw wallet settings --json` → `devMode.enabled` (perintah ini
   hanya membaca; tidak ada cara menyalakannya dari CLI). Jalan operator: Agentic Wallet → Settings →
   Developer Mode → setujui peringatan → ON. Kuotanya `devMode.dailyLimit` dan `expiresAt`.
2. **Selector dihitung, jangan ditebak.** `python3 -c "from Crypto.Hash import keccak;k=keccak.new(digest_bits=256);
   k.update(b'register()');print('0x'+k.hexdigest()[:8])"` → `0x1aa3a008`. Calldata salah tetap "berhasil" di preview
   tapi mensimulasikan fungsi lain; ambil signature tepat dari ABI situs (`abi.js` menyimpan `inputs`/`name`, jadi
   fungsi tanpa argumen vs ber-argumen bisa dibedakan).
3. **Baca `balanceChanges` di hasil preview sebagai bukti sebelum execute.** Untuk mint, ia menampilkan
   `tokenType: Erc721` + `tokenId` yang akan dicetak (mis. `0x…02ee` = 750). Kalau `authorityChanges`/
   `allowanceChanges` kosong dan `simulationErrorDetail: null`, transaksi itu tidak meminta izin token apa pun —
   aman untuk di-approve operator.
4. **`execute` butuh `--requestId` dari preview**, bukan calldata lagi. Jawabannya `status: BROADCASTED` +
   `txHash`; konfirmasi akhir tetap dibaca dari chain (`eth_getTransactionReceipt` → `status 1`), bukan dari CLI.

Setelah sesi pairing tidak dipakai lagi: `baw auth signout` → `{"status":"LOGGED_OUT"}`, lalu pastikan
`baw wallet status` = `UNCONNECTED`. Tinggalkan wallet Agentic hanya berisi gas (hitungan dolar: 0,0017 BNB ≈ $1);
jangan pernah menjadikannya tempat menyimpan. `baw auth verify` menuntut `--qrCodeId <id>` dan bisa menjawab
`SUCCESS` sementara `wallet status` masih `UNCONNECTED` beberapa detik — poll status, jangan menyimpulkan gagal.

**Jalur B — browser dApp di dalam Binance Wallet** (Discover → tempel URL lengkap → Connect → tombol daftar).
Pakai hanya kalau Jalur A tidak bisa. Situs dApp biasanya hanya punya provider `window.ethereum` (tanpa
WalletConnect), jadi halaman HARUS dibuka dari dalam Binance Wallet; di Chrome biasa tombol Connect tidak
menemukan wallet. Situs seperti ini juga tidak muncul di hasil pencarian Discover — tempel alamatnya utuh,
jangan mencari namanya.

**Jebakan yang paling mahal di jalur B:** browser dApp menyambungkan **dompet utama**, sementara Agent ID
menempel di **Agentic Wallet** (alamat berbeda). Halaman profil bisa menampilkan `0xe1fb…` padahal
`balanceOf(0xe1fb…)=0` dan `balanceOf(0xf79b…)=1`. Selalu bandingkan alamat yang tampil di dApp dengan alamat
pemegang Agent ID; kalau beda, ganti wallet aktif ke Agentic Wallet atau pindah ke Jalur A.

### 4. Kalau bounty meminta angka yang diterbitkan kontrak (nomor pass, tokenId, streak)

Angka itu **tidak boleh dikarang**: dibaca dari kontrak bounty setelah wallet terdaftar.

```
count()                 → berapa registran sudah masuk
isRegistered(address)   → 0/1
passOf(address)         → tokenId milik wallet, 0 = belum terdaftar
```

Pola yang berulang: seni/deliverable bisa dibuat lebih dulu, tetapi slot nomornya dibiarkan jujur ("not yet
registered") sampai nomor asli terbaca. Entry yang cantik dengan nomor palsu = entri yang tidak bisa dipertahankan.

