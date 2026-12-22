---
name: accounting-audit-system-builder
description: "Use when routing accounting work to the right module."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Accounting audit system builder

Router untuk 16 modul akuntansi/audit, satu modul per tahap siklus akuntansi. Tugas skill ini
hanya mengenali tahap user, menanyakan satu fakta yang masih kurang, lalu menyerahkan ke satu
modul. Skill ini tidak membangun skema, tidak membandingkan skema, dan tidak memposting jurnal.

## When to Use

- Use when user minta "set up our accounting system", "books of accounts", atau "prepare for
  the auditor" dan belum jelas tahap mana yang dimaksud.
- Use when user menyebut pekerjaan spesifik: purchases/supplier bills, sales/receivables,
  petty cash, day book, payroll, TDS, stock count, month-end, credit cycle, audit file.
- Use when proses Tally/manual bulanan perlu dipetakan ke modul yang tepat sebelum membangun apa pun.
- Use when ingin tahu modul mana yang ada di katalog dan apa batasnya.
- Bukan untuk: meminta router mengeluarkan CSV/SQL/JSON Schema/Notion template (itu tugas modul),
  konsultasi pajak/legal per yurisdiksi, atau audit resmi (dilakukan auditor berkualifikasi).
  Untuk analisis laporan keuangan/valuasi pakai skill finance yang sesuai.

## Alur kerja

1. **Tangkap tahap, bukan alat.** Baca permintaan dan letakkan di siklus:
   software selected → source document → transaction (purchase/sales) → cash/bank (receipt/
   payment) → petty cash/day book → reconciliation → month close/statements → credit cycle →
   audit file.
2. **Petakan ke kata kunci** (lihat tabel di bawah). Jika satu permintaan menyentuh dua tahap,
   pilih tahap paling awal yang belum beres dan sebutkan tahap berikutnya.
3. **Tanya satu fakta yang paling menentukan** (mis. "Di mana posisi siklus sekarang?"),
   bukan daftar panjang. Berhenti bertanya begitu jawaban tidak lagi mengubah rute.
4. **Rekomendasikan 2-3 modul** dengan alasan satu baris, lalu tunggu user memilih.
5. **Serahkan ke modul terpilih** dengan konteks yang sudah ada; jangan mengulang intake.
6. **Jika user minta artefak**, lanjutkan ke modul dan bangun di sana; routing bukan izin
   terpisah dan bukan alasan menolak.
7. **Verifikasi** bahwa modul yang dirujuk benar-benar terpasang sebelum menjanjikan hasilnya.

## Tabel rute

| Permintaan user | Modul |
| --- | --- |
| "which software", "new system", "migrate" | Software Selection |
| "where do we file invoices", "track documents" | Source Document & Filing |
| "purchases", "supplier bills" | Purchase Accounting |
| "sales", "invoices we raise", "receivables" | Sales Accounting |
| "money received", "collections" | Receipt Accounting |
| "money paid out", "vendor payments" | Payment Accounting |
| "petty cash", "small cash" | Petty Cash Management |
| "daily cash and bank", "day book" | Day Book |
| "party balances differ", "debtor statement mismatch" | Party / Ledger Reconciliation |
| "expenses", "bills without invoices" | Expense Accounting |
| "salary", "wages", "payroll entries" | Salary & Wage Accounting |
| "TDS", "withholding" | TDS Booking & Payment |
| "stock count", "shortage", "inventory match" | Inventory / Stock Reconciliation |
| "month end", "trial balance", "financial statements" | Monthly Closing & Statements |
| "collection period", "who owes us longest" | Credit-Cycle Analysis |
| "audit file", "auditor checklist", "year-end papers" | Audit Preparation |

## Siklus dan dokumentasi

```
Software selected
  -> Source document filed
    -> Transaction recorded (purchase | sales)
      -> Cash or bank movement recorded (receipt | payment)
        -> Cash counted and day book closed
          -> Ledgers, stock and statutory balances reconciled
            -> Month closed and statements produced
              -> Credit cycle analysed
                -> Audit file assembled
```

Setiap transaksi: business transaction → source document → verifikasi dokumen (party, nomor,
tanggal, deskripsi, rate, amount, tax) → klasifikasi → penilaian pajak (sebelum entry) → entry
sekali → filing → ledger review → rekonsiliasi → closing → statements → analisis → year-end
adjustments → audit file preparation.

## Perintah nyata

```bash
# katalog ada di skill ini; hitung modul dan lihat path-nya
grep -c '^| .* | `skills/' references/catalog.md          # -> 16
grep -o '`skills/[a-z-]*/SKILL.md`' references/catalog.md | nl

# cek apakah modul yang dirujuk benar-benar terpasang (bukan janji)
for m in skills/monthly-closing-statements/SKILL.md skills/audit-preparation/SKILL.md; do
  test -f "$m" && echo "ADA $m" || echo "TIDAK ADA $m"
done
```

Contoh intake:

```
We are a 9 person trading business. Accountant asks for a month-end pack and we
assemble it by hand every month.
```

→ tahap "month close", rekomendasi: Monthly Closing & Statements (utama), Day Book dan
Party / Ledger Reconciliation (pendukung bila data belum rapi).

## Jebakan

- **Katalog menyebut 16 modul, tetapi implementasinya tidak dibundel** di skill ini. Path
  `skills/<module>/SKILL.md` relatif terhadap root repositori upstream; cek keberadaan sebelum
  menjanjikan output.
- **Jangan membangun skema di router.** Field list milik modul; menuliskan ulang di sini membuat
  dua sumber kebenaran yang cepat menyimpang.
- **Jangan tanya semua sekaligus.** Satu pertanyaan per langkah; berhenti saat jawaban berikut
  tidak mengubah rute.
- **Tanya hanya jumlah transaksi, registrasi pajak, dan nama software** — jangan minta data
  pelanggan/transaksi nyata untuk contoh; template memakai baris fiktif.
- **Istilah pajak (VAT/GST/TDS)** berasal dari katalog berorientasi India/Asia Selatan. Tanyakan
  yurisdiksi; jangan menebak tarif atau aturan setor.
- **"Audit" bukan output pack ini.** Pack menyiapkan bukti; audit dilakukan auditor berlisensi.
- **Jangan menyarankan modul yang tidak diminta tanpa alasan**; user bingung dan rute melenceng.
- **Jangan menandai gagal sebagai `Done`.** Cek hasil sebelum menyatakan selesai.

## Verifikasi

- Rute yang dipilih dapat ditelusuri ke satu baris tabel dan satu tahap siklus.
- Jumlah modul yang disebut cocok dengan `grep -c` (16) — jangan mengarang "20 modul".
- Sebelum menyerahkan, path modul terpilih ada (`test -f`); jika tidak, katakan bukan bundled.
- Rekomendasi berisi 2-3 modul, masing-masing dengan alasan satu baris, dan menunggu pilihan.
- Tidak ada field schema yang ditulis ulang di router; tidak ada klaim tarif pajak tanpa yurisdiksi.
- Satu putaran tanya-jawab: minimal pertanyaan, tanpa mengulang intake modul.
- Uji negatif: path modul palsu (`skills/tidak-ada/SKILL.md`) harus dilaporkan TIDAK ADA, bukan
  diserahkan seolah modulnya tersedia.

## Rujukan

- `references/asli.md`
- `references/catalog.md`

## Sumber

- https://github.com/sickn33/agentic-awesome-skills — repositori asal katalog 16 modul.
- https://github.com/sickn33/agentic-awesome-skills/blob/main/CATALOG.md — daftar modul dan path skill.
- https://www.ifrs.org/ — standar akuntansi internasional untuk batas "statements".
- https://www.icai.org/ — referensi praktik audit/akuntansi (konteks katalog asal).
