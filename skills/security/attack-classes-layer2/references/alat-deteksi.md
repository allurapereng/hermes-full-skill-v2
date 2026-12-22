# Alat deteksi: scripts/detect_kelas.py

Pemeriksa kelas A/B **read-only** (pakai `cast call`, tidak pernah mengirim tx).

## Pakai
```bash
cd /root/ladang-dana/lab-zero
python3 scripts/detect_kelas.py --rpc https://base-rpc.publicnode.com \
    --alamat 0xAAA,0xBBB            # atau --berkas daftar.txt ; --sampel N
```
Keluaran: `/root/ladang-dana/HASIL-DETEKSI-KELAS.json` + baris per alamat.

## Yang diuji
1. `owner() == 0x0` → kandidat initialize/takeover (kelas A).
2. `initialized() == true` TAPI owner `0x0` → renounce + jalur init (takeover).
3. `admin()`/ProxyAdmin `owner()` = EOA → `upgradeToAndCall` tanpa timelock.
4. Chainlink: `answer <= 0`, `updatedAt == 0`, `answeredInRound < roundId`.
5. ERC-1271: `isValidSignature(0x0,0x)` balas `0x1626ba7e` → PALSU.
6. `DOMAIN_SEPARATOR` ada → periksa nonce & chainId EIP-712 (perlu baca sumber).
7. Bridge `confirmAt(0x0) == 0` → pola Nomad.
8. CREATE2 pre-fund: saldo > 0 tapi `cast code` kosong (alamat `0x0` dikecualikan).
9. **Penjaga catch-all fallback**: `cast call <addr> 0xdeadbeef` — kalau kontrak tetap membalas data untuk selector acak, kontrak punya fallback yang menelan selector apa pun; temuan owner/admin/confirmAt dari nomor 1–7 lalu di-down-grade ke `catatan` (bukan `temuan`).

## Bukti uji-diri (kontrol positif & negatif)
- Kontrak `WalletOpenInit` (initialize terbuka, tanpa initializer) → ditandai **KELAS-A owner()==0x0** ✔
- Kontrak `Fake1271` (isValidSignature mengembalikan magic value tanpa recover) → ditandai **ERC-1271 PALSU** ✔
- Kontrak keras Base (Aave V3 Pool `0xA238Dd80…`, Comet cUSDCv3 `0xb125E668…`, Balancer Vault `0xBA1222…`, WETH `0x4200…0006`) → **bersih** (kontrol negatif) ✔
- Sapuan hidup 12 kontrak Base: 1 ditandai karena bug DETEKTOR (alamat nol), sudah ditambal → sesudahnya bersih.
- Kontrol catch-all fallback: `0xe143175ee1e7aee3639c08f5e57dad0d9e964eb5` (Base, pool/hook bergaya Uniswap-V4) membalas 32 byte nol untuk SETIAP selector → dulu ditandai `owner()==0x0` + `confirmAt(0x0)==0` (false positive); sesudah penjaga, bersih ✔

## Batas yang harus diingat
- Detektor ini **bukan bukti exploit**: temuan wajib diuji TX nyata (`initialize`/`upgradeToAndCall`) dan dibuktikan di fork.
- Proxy dengan `admin()` = kontrak timelock → tandai "perlu baca timelock", bukan langsung temuan.
- Kontrak tanpa `owner()`/`initialized()` yang benar-benar diam → bukan temuan, hanya tidak relevan.
- **Catch-all fallback** (`fallback` yang `return(0,32)` untuk selector apa pun) membuat semua panggilan view “berhasil” → semua temuan view-class palsu. Verifikasi selector ADA di bytecode (`cast code | grep <selector>`) sebelum percaya `owner()`/`confirmAt()`.
- **RPC publik 429** (base-rpc.publicnode.com ~1200 req/60s): panggilan gagal dibaca sebagai “tidak menjawab” → false NEGATIF massal. Pakai `ETH_RPC_HEADERS="x-api-key: <KEY>"` + endpoint arsip berbayar (Tatum) untuk sapuan >100 kontrak.
