# Jendela rilis: apa yang benar-benar terjadi di detik-detik pertama

Diukur pada 96 koin pump.fun yang baru rilis (cuplikan mcap kurva tiap ~0,6 s,
75 detik per koin) lewat RPC pribadi. Alat: `probe_rilis.py`, `analisa_rilis.py`,
`analisa2_penyaring.py`, `simulasi_setelan.py` (semuanya di
`~/.hermes/cache/scratch/`). Cara baca harga: akun kurva pump.fun, `dataSlice`
offset 8 panjang 48 → vTok (u64), vSol (u64) → mcap_SOL = (vSol/1e9)/(vTok/1e6)*1e9.

## Angka yang menentukan setelan

- Masuk detik 3, keluar 3-15 s: **hanya 25% koin di atas harga masuk**, median
  **0,0%**, 19% capai +20%, 14% +30%, 3% +100%. Klaim "70-80% koin naik di detik
  awal" TIDAK didukung data.
- **Puncak terjadi detik 3-6** (57 dari 93 koin). Jual di detik 10-15 = menjual
  setelah puncak; rata-rata di detik 30 sudah −3%, detik 60 −11%.
- "Denyut awal" BUKAN penyaring yang baik: koin dengan denyut 0,6→2,0 s di atas
  +35% justru hasil sesudahnya paling buruk (rata-rata −11,8%) — kita membeli
  puncak. Koin yang denyut awalnya datar/negatif sedikit lebih baik.
- Biaya pulang-pergi nyata (terukur dari quote Jupiter pada koin hidup):
  dampak beli 1,3-5% + dampak jual 1,5-6,5% + fee prioritas + fee pump.fun 2%
  ≈ **5-6% untuk ukuran $10, ~8% untuk $5**. Wajib naik >6% baru untung.

## Simulasi aturan keluar (90 koin, biaya 6% sudah dipotong)

| masuk | setelan lama (tp43/no-trail/stop-90/37s) | setelan pilihan (tp30/trail-12/stop-15/10s) |
|---|---|---|
| detik 1 | +1,85% | **+4,14%** per tembakan |
| detik 2 | −7,60% | −1,78% |
| detik 3 | −2,96% | +2,70% |
| detik 5 | −12,66% | −5,22% |

Menang 22-26 dari 87-93 (≈25%) → keuntungan datang dari EKOR (3% koin naik
100%+). Yang membuat setelan baru lebih baik bukan penyaring masuk, tapi
(a) masuk ≤3 detik, (b) batas rugi nyata, (c) **jual menurun** dari puncak,
(d) waktu keluar kasar 10 detik. Trailing memotong rugi sampai separuh.

## Setelan yang dipasang (dari peringkat F)

`target_tp 30` · `turun_puncak -12` · `puncak_min 8` · `turun_mati -15` ·
`jeda_target 10` · `maks_detik_beli 4` · `naik_min_beli 0` · ukuran ≤$10 ·
`fee_prioritas_sol 0,002` · `slip_beli_bps 800` · `slip_jual_bps 1500`.

## Fitur "jual menurun" (trailing)

Dulu `aturan.tinjau()` hanya punya TP / batas rugi / waktu habis — batas rugi
dihitung dari HARGA MASUK sehingga keuntungan yang sudah terlihat tidak
terlindungi. Sekarang ada `turun_puncak` (mis. −12) + `puncak_min` (mis. +8):
jual kalau harga mundur sekian persen dari PUNCAK, dan aturan baru hidup setelah
koin sempat naik `puncak_min`. Diperiksa SEBELUM batas rugi.

## Jebakan pengukuran (penting)

- Proksi RPC 8547 men-cache `getAccountInfo` 120 detik → cuplikan harga terlihat
  RATA (semua koin 0,0%) kalau tidak mengirim kepala **`x-segar: 1`**. Ini
  persis yang membuat pengukuran pertama (116 koin) tidak berarti apa-apa.
- Tata letak akun kurva: pembeda 8 bita di depan. Membaca u64 dari offset 0
  menghasilkan angka ngawur (vTok ≈ 6,9e12) yang masih lolos mata kalau tidak
  dicek: vTok harus ~1,07e15, vSol ~3,0e10 lamports, supply 1e15.
- `bondingCurveKey` dari aliran PumpPortal = alamat akun kurva, langsung bisa
  dibaca — tidak perlu menurunkan PDA sendiri.
- Dompet bot bisa kosong tanpa disadari (0,00188 SOL = $0,20) dan panel
  mematikan `mode_asli`/`bot_on` sendiri kalau saldo < `min_sol_sisa`. Periksa
  saldo SEBELUM menyimpulkan "bot tidak jalan".
