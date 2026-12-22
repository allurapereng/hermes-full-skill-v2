# Position Sizing & Exit Economics

## Model biaya round-trip

```
biaya_total = fee_platform_kali_2         (dibayar di sisi beli DAN sisi jual)
            + transfer_tax_kali_2         (khusus Token-2022, juga 2 sisi)
            + dampak_harga_beli           (kita menggerakkan kurva sendiri saat masuk)
            + dampak_harga_jual           (kita menggerakkan kurva sendiri saat keluar)
            + biaya_tetap_per_tx x jumlah_tx   (priority fee + Jito tip + base fee)
```

**Dampak harga** pada kurva `x*y=k` dengan reserves `(S, T)` saat membeli `dS`:
```
tokens_out = T - (S*T)/(S+dS)
dampak     = (dS/tokens_out) / (S/T) - 1
```
Pendekatan cepat yang cukup untuk sizing: `dampak ≈ dS/(S+dS)`.
**Dampak dihitung DUA KALI** — sekali saat masuk, sekali saat keluar. Ini yang sering dilupakan:
posisi yang terlalu besar bukan cuma mahal masuk, tapi juga menghancurkan harganya sendiri waktu dijual.

## Angka terukur (pump.fun: kurva lahir 30 SOL, fee 1% per transaksi, SOL $116,96)

| nominal | fee 2% | dampak 2 arah | biaya tetap | TOTAL | % dari beli |
|---|---|---|---|---|---|
| $3 | $0,06 | $0,005 | $0,14 | $0,21 | 6,91% |
| $5 | $0,10 | $0,014 | $0,14 | $0,26 | 5,13% |
| $10 | $0,20 | $0,057 | $0,14 | $0,40 | 3,99% |
| **$20** | $0,40 | $0,228 | $0,14 | **$0,77** | **3,85%** |
| $30 | $0,60 | $0,513 | $0,14 | $1,26 | 4,18% |
| $50 | $1,00 | $1,425 | $0,14 | $2,57 | 5,13% |
| $75 | $1,50 | $3,206 | $0,14 | $4,85 | 6,46% |
| $100 | $2,00 | $5,700 | $0,14 | $7,84 | 7,84% |
| $200 | $4,00 | $22,80 | $0,14 | $26,94 | 13,47% |

Biaya tetap = 3 transaksi × (base fee 0,000005 SOL + priority 0,0002 SOL + Jito tip 0,0002 SOL).

## Aturan titik optimal

- **Di bawah titik optimal, biaya TETAP per transaksi yang mendominasi** — nominal kecil mati
  karena priority fee + tip, bukan karena fee platform.
- **Di atas titik optimal, dampak harga diri sendiri yang mendominasi** — posisi besar di kurva
  dangkal merugikan di dua sisi sekaligus.
- Untuk kurva 30 SOL dengan fee ~1% per sisi, minimum biaya ada di sekitar **$10–30**, dan di atas
  **$50** posisi sudah memakan dirinya sendiri.
- **Selalu hitung ulang untuk kurva/chain yang berbeda.** Kedalaman kurva dan fee platform berbeda
  per launchpad — jangan pindahkan angka ini tanpa menghitung.

## Rasio untung:rugi (di nominal $20, biaya 3,85%)

| skenario | nilai keluar | bersih |
|---|---|---|
| TP1 + TP2 penuh (rata-rata ~2,5x) | $50 | **+$29,2** |
| Cuma TP1 (2x) | $40 | **+$19,2** |
| Trailing, keluar 1,5x | $30 | **+$9,2** |
| Stop-loss (0,6x) | $12 | **−$8,8** |
| Rug / tidak bisa keluar (0,05x) | $1 | **−$19,8** |

Rasio ≈ **3,3 : 1** → butuh hit-rate sekitar **1 menang dari 4** untuk tetap di atas air.

> Sampaikan angka ini sebagai **matematika biaya**, bukan jaminan profit. Kalau operator membaca
> rasio ini sebagai "dijamin untung", koreksi eksplisit.

## Dua posisi biaya yang sering terlewat

- **Transfer tax Token-2022 (`transferTaxBps`).** Muncul di sisi beli DAN sisi jual. Kalau feed launch
  menunjukkan programnya Token-2022, tambahkan bps-nya ke fee per sisi sebelum menghitung break-even.
  Nilai bps di feed bisa 0 / 100 / 300 — jangan asumsikan seragam.
- **Sewa akun token (ATA).** ~0,00204 SOL per token; **kembali hanya kalau akunnya ditutup**.
  Kalau tidak di-sweep, tiap trade menyangkutkan sejumlah itu dan lama-lama menumpuk. Sweep rutin
  akun token kosong = uang kembali tanpa trading.

## Konsekuensi ke aturan keluar

- Time-exit keras memotong ekor distribusi. Kalau TP2 dipasang jauh (mis. +200%) sementara time-exit
  2 menit, TP2 nyaris tidak akan pernah kena. Katakan ketegangan ini ke operator dan minta dia memilih.
- Stop-loss wajib ada sebelum TP1, kalau tidak koin rug bisa habis −90% dalam hitungan detik sementara
  time-exit belum jalan.
- Profit dihitung dari **saldo wallet asli**, bukan dari harga di layar — harga quote bisa hantu
  saat likuiditas tipis.
