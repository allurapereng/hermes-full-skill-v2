## Jalur uang: flash loan (mesin FL-SCAN v2)

Modal nol; laba tinggal di dompet setelah pinjaman dibayar. Mesinnya `scripts/fl_scan2.py`.

**Wide** — pool dienumerasi dari FACTORY (Uni v3 & Pancake v3, semua fee tier), token ditarik dari daftar lebar (Uniswap token list + CoinGecko `?include_platform=true`) ke `TOKEN-<chain>.txt`, bukan daftar hardcode:
```bash
python3 scripts/fl_scan2.py --rantai 8453 --daftar TOKEN-BASE.txt --maks-token 2820 \
  --min-liq 1000000000000000 --maks-pasangan 120 --keluar FL-KANDIDAT.jsonl
```

**Deep & akurat** — tiap pasangan dicari UKURAN OPTIMAL dengan ternary search lewat QuoterV2 dua arah; laba dihitung setelah fee 2 swap + gas, hanya lolos bila net > max($0,05; 3x gas). Pool belum init (`sqrtPriceX96 <= 4295128740`), `liquidity()==0`, dan pasangan kembar dibuang. Penghitung kemajuan per TOKEN (bukan per percobaan) supaya `maks` tidak habis di satu alamat.

**Ambang eksekusi** (gagal satu → jangan kirim tx):
1. PoC forge PASS 3x pada blok terbaru + ASSERT saldo kita naik.
2. Laba bersih PoC > 3x biaya gas nyata.
3. Saldo gas cukup (Base: sisakan >= 0,0008 ETH).
4. Pinjaman lewat Balancer V2 Vault `0xBA12222222228d8Ba445958a75a0704d566BF2C8` (fee 0).
5. Sesudah tx: baca receipt, saldo wallet WAJIB naik — status 1 saja bukan bukti.

Jalur yang sering lebih gemuk daripada arbitrase: **likuidasi** (pinjam token utang, lunasi posisi di bawah ambang, ambil bonus 5–10%) dan **skim surplus** — pool yang saldonya melebihi `reserve` menyimpan uang nganggur yang `skim(to)` kirim ke siapa pun; prosedur, selektor, factory, dan jebakannya di `references/skim-surplus.md` (alat: `skim_buru.py`).

**Kelas yang membayar PEMANGGIL** (bonus likuidasi, keeper tip, bounty on-chain) punya bentuk berbeda dari "pintu berisi": cara membedakan gerbang izin vs gerbang syarat, cara mengukur bayarannya di fork, angka terukurnya, dan realitas frekuensi/MEV ada di `references/kelas-pembayar-pemanggil.md`. Bacanya SEBELUM membangun eksekutor — kelas ini menjanjikan angka besar tapi bayar hanya saat syarat pasar muncul.

