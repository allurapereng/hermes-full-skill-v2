# Koin tolakan gerbang: tetap harus KELIHATAN, jangan hilang di log

## Aturan
Koin yang ditolak gerbang risiko (anti-rug, authority, dsb) **wajib tetap TERCATAT**
di daftar/panel dengan label jelas (contoh: "COIN INDIKASI RUG"), tetap TIDAK masuk
antrean beli. Alasannya: koin tolakan justru kelas paling berguna buat dipantau
manual — kalau hilang dari daftar, operator kehilangan bahan belajar.

**Notifikasi mandirinya OPSIONAL (saklar), pencatatannya TIDAK.** Begitu koin yang
sama sudah punya notif utama (LAYAK BELI / NAIK), status anti-rug wajib menempel DI
DALAM notif utama itu — pesan kedua berdiri sendiri dibaca operator sebagai duplikat.
Sinergi dengan `references/satu-notif-jahat-aman-dan-dobel-foto.md`.

Jangan cuma tulis 1 baris `[GERBANG TOLAK] ...` lalu buang objeknya.

## Pola yang terbukti (hoodsniper)
1. Fungsi `_catat_rug(te, v, alasan)` dipanggil tepat setelah log tolakan:
   simpan ke `self.scan` (daftar yang sama dengan koin lolos) + field
   `label` + `rug_alasan`, lalu `_notif(teks, _tombol_web(mint, chain))`.
2. **Pagar anti-banjir WAJIB**: dedupe per mint (set) + batas N pesan/menit
   (config `*_notif_per_menit`). Gerbang risiko nolak puluhan koin per menit —
tanpa pagar, notif jadi banjir dan Telegram kena rate limit.
3. **Isi metrik di LATAR BELAKANG**, jangan di jalur gerbang:
   `asyncio.create_task(self._isi_mcap_rug(rec, te))` — pakai fungsi yang sama
dengan jalur normal (`chains.mcap.kurva_sumber` + `gates.antirug.mcap_usd`)
   supaya angkanya sebanding. Kalau diisi di jalur gerbang, latency naik dan
   koin bagus ikut kena.
4. Panel/daftar: tambah badge dari field `label` tepat di baris simbol, plus
   alasan dipotong ~110 char biar 1 koin tetap 1 blok rapi.
5. Sediakan saklar `*_notif: true/false` — operator harus bisa matikan kalau
dirasa terlalu ramai, tanpa ubah kode. Saklar itu **cuma boleh mematikan KIRIM**
(lihat bagian di bawah).

## Mematikan notif mandiri TANPA mematikan pencatatan

Pola salah yang sudah menggigit: `if not cfg.get("rug_notif", True): return {}`
di AWAL fungsi `_catat_rug` — itu bukan cuma membungkam pesan, tapi mematikan
seluruh jalur: rekor tidak masuk `self.scan`, `_isi_mcap_rug` tidak jalan, dan
jalur anti-rug lain yang menumpang fungsi itu ikut mati. Hasilnya "koin tetap
tercatat" jadi bohong, tanpa satu pun error di log.

Bentuk yang benar — pisahkan HITUNG/CATAT dari KIRIM:

```python
_kirim = bool(self.cfg.get("rug_notif", True))
rec = {...}                      # tetap susun rekor
self.scan.append(rec)            # tetap masuk daftar/panel
asyncio.create_task(self._isi_mcap_rug(rec, te))   # metrik tetap diisi
if not _kirim:
    self.log(f'[RUG] {sym} indikasi rug — TIDAK dinotif (cuma dicatat): {alasan}')
    return rec                   # keluar sebelum _notif(...)
self._notif(teks, self._tombol_web(mint, chain))
return rec
```

Cek juga PEMANGGIL LAIN: jalur yang memanggil dengan `kembali=True` (minta hasil
saja, bukan pesan) sudah benar dan tidak boleh ikut diubah jadi ikut mengirim.

**Verifikasi pasangan-log (bukan klaim):** cari koin yang sama di jendela waktu yang
sama — baris `[RUG] <SYM> … TIDAK dinotif (cuma dicatat)` lalu baris `[LAYAK] notif
<SYM>` beberapa detik setelahnya. Sepasang baris itu = bukti satu pesan per koin,
sekaligus bukti pencatatannya masih hidup.

## Cara verifikasi (bukan klaim)
- Habis restart, tunggu tolakan NYATA, lalu baca `data/<daftar>.json`:
  hitung entri ber-`label` + tampilkan mcap/liq-nya.
- Cek log untuk error pengiriman (`[RUG] notif gagal`), bukan cuma "tidak ada
  Traceback": `panel.notif` **tidak** menulis log saat sukses, jadi bukti
  terkuat = tidak ada baris gagal + konfirmasi operator di chat.

## Jebakan
- Sisipan f-string ber-`\n` lewat script patch: pastikan `\n` tetap escape
  literal di file tujuan, JANGAN di-replace jadi newline asli (penyebab
  SyntaxError) — selalu `py_compile` setelah patch.
- Jangan taruh tolakan rug di daftar "LOLOS SCAN" (itu daftar layak beli) —
  taruh di daftar SCAN KOIN BARU biar tidak bikin operator salah kira.
