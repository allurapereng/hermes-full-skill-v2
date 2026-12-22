# 3. Lokasi harga (pembeda rugi vs untung)
<!-- Dipindah dari SKILL.md: blok di bawah ini verbatim, termasuk judul aslinya. -->

## 3. Lokasi harga (pembeda rugi vs untung)

- **Gerbang mesin v8: posisi dalam RANGE 200 candle.** `pos_range200 = (harga − low200)/(high200 − low200)×100`;
  LONG wajib ≤ 40% (bagian bawah range), SHORT wajib ≥ 60%. Kandidat di TENGAH range (40–60%) selalu gugur — itu
  perilaku benar, bukan mesin rusak: fade tanpa tepi berarti SL/TP tidak punya tepi range yang membelanya.
- **Laporan kandidat wajib mencetak pos_range200** bersama ADX/volume; angka lokasi tanpa range acuannya tidak bisa dinilai.
- Dilarang mengejar: long bila koin sudah naik ≥1,5% (6j) / ≥1,0% (2j); short bila sudah turun sebesar itu.
- **TP harus muat di dalam range**: TP long ≤ high10, TP short ≥ low10. Target di luar range hampir pasti gagal.
- **JANGAN PERNAH melonggarkan gerbang lokasi untuk mengisi slot.** Terukur: tiga posisi yang dibuka dengan
  gerbang lokasi dilewati semuanya rugi — SAND −$4,01 (dibeli di 81% range), SEI −$4,77, IOTA −$4,70
  (keyakinan 38,1 < ambang 52) = **−$13,48 dari modal $200**. Aturan yang berlaku: keyakinan boleh diturunkan
  (52 → 45) atas perintah operator, **lokasi tidak boleh**. Kalau melonggarkan lokasi terasa perlu, jawabannya
  adalah tidak entry.
- **Skrip pembuka posisi bertingkat (pass ketat → pass longgar) adalah jebakan.** Skrip yang punya pass kedua
  (`abaikan_lokasi=True`, `KEY_MIN → 0`, `jeda buka → 0`) akan mencetak "gerbang dilonggarkan" lalu tetap membuka
  posisi walau dipanggil untuk maksud "gerbang penuh". Sebelum memakai skrip apa pun untuk entry: baca log yang ia
  cetak sendiri (baris `KEY_MIN`, `jeda`, `gerbang ... dilewati`) dan pastikan pass longgar dimatikan di kode
  (bukan di argumen), karena argumen sering tidak ada. Verifikasi sesudah entry: field `gerbang` di state posisi
  harus menyebut `dua-arah-ketat`/`gerbang-penuh`, bukan `longgar-operator`.
- **Pindai dua arah, tapi jangan sampai menambah posisi dengan mengorbankan lokasi.** Memindai LONG dan SHORT
  terpisah (tanpa mengunci ke bias BTC) memang menambah kandidat, tetapi pada universum 199–217 simbol
  **96–98% tetap gugur di LOKASI + ADX** — hasil realistis 1 posisi, bukan 3. Jumlah maksimum posisi adalah
  PLAFON; menyebut "cuma dapat 1 dari 3" sebagai kegagalan berarti siap melonggarkan gerbang lagi.
- **Nol kandidat berhari-hari bukan alasan melonggarkan LOKASI — hitung dulu di gerbang mana kandidat mati.**
  Jalankan satu sapuan dan cetak jumlah gugur per alasan (`warmup`, `tren TF tidak searah`, `jauh dari EMA`, `RSI`,
  `ADX`, `ATR`, `lokasi`). Longgarkan gerbang **konteks** (TF tambahan, band RSI, jarak EMA) dan biarkan gerbang
  **struktural** (lokasi range, ADX, ATR maksimum) apa adanya. Contoh terukur: 152 koin → 0 lolos karena 72 masih
  warmup dan 60 gagal keselarasan TF; menurunkan syarat TF 4H ke 1H (konteks) membuka 2 posisi tanpa menyentuh lokasi.
  Kalau yang mendominasi justru `lokasi`, jawabannya tetap tidak entry, bukan melonggarkan.

