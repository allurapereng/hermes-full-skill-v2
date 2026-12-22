# Flash loan, bug kontrak, dan batas yang tidak boleh dilewati

## Kenapa teknik ini dipakai, dan kenapa TIDAK untuk mengambil dana orang lain

Flash loan = pinjam dana besar tanpa jaminan dalam satu transaksi, lalu kembalikan. Di jalur **bounty yang membayar**,
teknik ini adalah cara membuktikan dampak sebuah bug: kalau bug bisa dipakai flash loan untuk memindahkan/mencetak dana,
larporannya bernilai $10.000 – $1.000.000+ (Immunefi/HackenProof/Sherlock/Cantina).

Yang **tidak** boleh, walau operator memintanya:

1. **Mengambil dana dari kontrak pihak ketiga** (drain/withdraw lewat bug) = pencurian. Program bounty tidak pernah
   mengizinkan ini; Immunefi mensyaratkan PoC di fork/testnet dan pengembalian dana.
2. Dana on-chain **bisa dilacak** (tornado pun sekarang bisa dianalisis); penyerang tercatat permanen di explorer,
   dan kredensial penyerang dapat ditandai di bursa.
3. Akibat praktisnya ke kita: **semua platform sah yang sudah kita daftari** (taskmarket, licium, gofrantic,
   basedagents, promotedby, make.fun, immunefi) beserta VPS dan dompet kita bisa dibekukan/ditutup.

Jadi batasnya: **PoC di fork lokal / testnet, laporan ke program yang membayar.** Tidak ada transaksi ke kontrak
orang lain tanpa izin program.

## Cara pakai lab (terbukti 14 Des 2026)

```bash
bash scripts/pasang-lab-fl.sh
cd /root/ladang-dana/lab-fl
forge test --fork-url https://base-rpc.publicnode.com -vv
```

Hasil nyata yang sudah tercatat: `test_FlashLoan_Balancer_TanpaModal` PASS — **1.000 USDC** (
`1000000000` unit) dipinjam dari Balancer V2 Vault (`0xBA12222222228d8Ba445958a75a0704d566BF2C8`) di fork Base,
diterima di callback, dibayar kembali 1:1 (fee Balancer 0), gas 172.995. Ditambah kontrol negatif: alamat tanpa dana
tidak bisa mentransfer (revert).

## Pola kerja untuk target BERBAYAR

1. Ambil scope program (alamat kontrak + repo) dan catat mana yang in-scope.
2. Fork jaringan tempat kontrak itu hidup (`forge test --fork-url <rpc> --fork-block-number <blok>` untuk hasil
   yang bisa diulang; blok dicatat di laporan).
3. Tulis hipotesis serangan sebagai uji: saldo/kewajiban sebelum vs sesudah; ukur **kehilangan terukur** (bukan "kelihatan bisa").
4. Gunakan `Penerima` (Balancer, fee 0) atau `IAaveV3Pool.flashLoanSimple` untuk memberi modal serangan.
5. Lulus tiga gerbang baru layak lapor: (a) in-scope, (b) PoC jalan di fork/lokal 3× stabil + kontrol negatif,
   (c) ada kehilangan terukur (angka).
6. Simpan PoC + langkah reproduksi; kirim lewat platform yang membayar (Immunefi = akun kita sudah terverifikasi).

## Jebakan yang sudah menggigit

- Import test harus `../src/interfaces.sol` (bukan `./interfaces.sol`) bila interfaces ada di `src/` — forge menolak build.
- Token Base (USDC) **revert**, bukan balas `false`, saat saldo kurang → kontrol negatif harus `vm.expectRevert()`.
- `forge-std` harus ada di `lib/` (git clone); tanpa itu build gagal.
- Fork besar butuh RPC yang punya arsip: `base-rpc.publicnode.com`, `1rpc.io/base`, `base.drpc.org`, `mainnet.base.org`.
  `base.gateway.tenderly.co` mudah kena 429 bila dipakai borongan.
