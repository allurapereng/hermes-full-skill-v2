# 4. Ukuran dan target (setelan aktif)
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 4. Ukuran dan target (setelan aktif)


**Ukuran selalu mengikuti mandat terakhir, dan mandat itu harus dibaca dari konstanta mesin (`MARGIN`, `LEV`, `MAX_POS`),
bukan dari ingatan.** Setelan yang pernah berlaku: uang asli margin **$15–18** · lev 20× · maks **2** posisi;
portofolio/paper margin **$30** · lev 20× · maks **4** posisi. Sebelum mengubah ukuran, sebut mandat aktifnya dan
tulis angkanya di laporan.

**Jumlah posisi adalah PLAFON, bukan target.** Kalau kandidat yang lolos kurang dari plafon (mis. ADX 9,8 saat syarat 22),
biarkan slotnya KOSONG — mengisi kuota dengan kandidat di bawah ambang mengubah satu kesalahan menjadi beberapa beruntun,
dan itu kesalahan agen, bukan pasar. Pengecualian hanya bila operator memerintahkan entry tetap jalan (§10.6).

SL **16% margin** saat trailing aktif · TP **10% margin** ($1,80) saat trailing aktif.

**Level harus muat dua sisi: SL di luar noise, TP tercapai di dalam horizon hold.** Audit 51 trade nyata:
SL 1,0×ATR kena 26× (0 menang, −$226,64) · TP 3,0×ATR hanya kena **2×** (+$33,93) · keluar karena **waktu** 23×
(+$167,59, WR 17/23 = 74 %). Artinya SL terlalu rapat dan TP terlalu jauh sekaligus; yang menghasilkan uang justru
keluar tepat waktu. Setelan turunannya: **SL 1,4×ATR · TP 1,8×ATR · hold 480 mnt**. Kalau TP hanya kena <10 % dari
trade, TP-nya terlalu jauh — turunkan TP, jangan menambah frekuensi.

**Skor keyakinan internal bukan prediktor.** Pada 51 trade yang sama, kelompok keyakinan ≥80 justru −$13,11 — jangan
menaikkan ukuran/leverage karena skor tinggi, dan jangan menurunkan ambang untuk mengisi slot.

- **Fee bisa memakan seluruh keuntungan kotor — periksa struktur exit sebelum menyalahkan arah.** Pada 52 transaksi
  terukur: `gross +$24,83` vs `fee −$23,70` → net **+$1,10** (95% keuntungan diserahkan ke bursa). Penyebabnya keluar
  bertahap: `TP1 50% → SL ke BE` membayar fee **3–4× per posisi**, dan leg BE selalu rugi tepat sebesar fee.
  Bila `fee ≈ gross`, ubah struktur exit menjadi **SATU TP** (fee dipotong separuh) — jangan menambah frekuensi trade,
  karena itu menambah pembayaran fee. Rincian + resep forensik: skill `futures-entry-precision` §6–§7.
- **Resep level berbasis ATR wajib** (SL 1,3×ATR · zona entry 0,05–0,30 ATR · TP1 1,1×ATR · TP2 **1,9×ATR**,
  plus aturan RR1<1 → keluar 50/50): `references/resep-level-atr.md`. Jangan memakai persentase tetap seperti SL 0,8% harga.
- **TP2 dipilih dengan EV, bukan dengan harapan.** SL 1,3 / TP 1,9 menghasilkan EV **+0,228×ATR** per trade — tertinggi
  dari 8 kombinasi yang diuji; TP1 1,1 (lama) hanya +0,101. TP 2,2×ATR terlalu jarang tercapai sehingga EV-nya jatuh.
  Tabel lengkap: `references/ev-sl-tp.md`.
- Notional $360/posisi; dua posisi = $36, jadi saldo harus ≥ $38 agar posisi kedua tidak ditolak `-2019 Margin is insufficient`.
- ATR 15M wajib **≤ 0,58%** (SL 0,8% = ≥1,4× ATR → di luar noise). ATR 1,26% pernah membuat SL kena wick tanpa salah arah.
- **TP 4% margin hanya bila operator minta TP cepat TANPA trailing.** Selama aturan trailing (4b) berlaku, TP wajib 10% margin;
kalau TP dipasang 4%, posisi ditutup sebelum ROE +5% dan trailing jadi aturan mati kertas.
- Konsekuensi matematis: TP 10% vs SL 16% → impas WR 61,5%; TP 8% → 66,7%; TP 4% → 80%. Jangan turunkan TP di bawah 8%
kecuali WR aktual di atas 80% selama ≥10 trade — dan sebut angkanya, jangan menambah frekuensi.

