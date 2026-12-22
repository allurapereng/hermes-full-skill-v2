# Melonggarkan gerbang masuk + daftar "scan koin baru"

Permintaan yang sering datang dalam satu tarikan napas:

> "tidak butuh akun X, yang penting punya website umur ≤20 hari yang belum pernah dipakai CA/koin
> lain, dan koin yang skornya di bawah ambang tetap muncul di chat sebagai scan koin baru"

Artinya dua perubahan terpisah: (1) syarat masuk dilonggarkan, (2) notifikasi pantauan dipisah dari
jalur beli. Keduanya punya jebakan sendiri.

## Jebakan 1 — mematikan gerbang umur TIDAK membuat akun X jadi opsional

Fungsi reuse yang menolak field kosong:

```python
def check_x(ind, handle, mint):
    if not handle:
        return {"ok": False, "reason": "tanpa akun X", "seen_before": 0}
```

`g1_enabled=false` hanya melewati **pemeriksaan umur**. Kalau cek pemakaian-ulang masih dipanggil,
koin tanpa X tetap DITOLAK — dan karena pemanggilnya di kode ini `if need_x else {"ok": True}`, satu
toggle yang sama juga mematikan cek reuse. Dua kebutuhan itu harus jadi dua flag.

```python
def check_x(ind, handle, mint, wajib: bool = False) -> dict:
    if not handle:
        return {"ok": not wajib, "seen_before": 0,
                "reason": "tanpa akun X" + ("" if wajib else " (gak wajib)")}
```

```python
need_x       = bool(g("g1_enabled", True))    # gerbang UMUR X
need_x_reuse = bool(g("g1_reuse", True))      # cek PEMAKAIAN-ULANG X
...
if need_x_reuse:
    r_x = g3.check_x(ind, v.x_handle, mint, wajib=bool(g("g1_wajib", False)))
else:
    r_x = {"ok": True, "reason": "cek akun X dimatikan"}
```

Hasil yang diinginkan: **tanpa X → lolos**, **X baru → lolos**, **X sudah dipakai koin lain → tolak**.

## Jebakan 2 — "website wajib" harus dipaksakan ke SEMUA sumber

Kalau ada cabang khusus launchpad (`sf_domain_wajib=false` → "tanpa website: syarat domain dilewati"),
koin tanpa website dari sumber itu tetap lolos. Set `sf_domain_wajib=true` supaya seragam, lalu BACA
BANNER BOOT proses yang benar-benar berjalan untuk memastikan tidak ada sumber yang kebobolan.
Umur website dipisah per sumber (`g2_max_days`, `g2_max_days_sf`) — samakan keduanya saat aturannya
berlaku umum.

## Jebakan 3 — penyaring skor di awal fungsi rute mematikan "tetap tampilkan di chat"

Urutan yang benar: kumpulkan data dulu (holder/mcap/liq) → baru putuskan skor → baru rute.

```python
if _minskor > 0 and _skor < _minskor:
    _liq = MC.liq_usd(k, px)
    self._catat_scan(te, v, mc, _liq)              # daftar pantau manual
    await self._notif_scan_baru(te, v, mc, _liq)   # kirim ke chat, lengkap
    return                                         # SEBELUM queue.push & daftar tunggu
```

`return` WAJIB berada sebelum `queue.push(...)` dan sebelum `self.tunggu[mint] = {...}` supaya koin
skor rendah tidak mungkin kebeli walau harganya nanti melonjak. Notif "scan koin baru" dan notif
"layak beli" memakai perender blok koin yang SAMA agar format konsisten di chat.

## Daftar scan: simpan + tampilkan

- Simpan sebagai file sendiri (`data/scan.json`), maksimum beberapa ratus entri, tulis atomic
  (tmp + `os.replace`).
- Bentuk catatan disatukan lewat satu helper (`_rec_koin`) supaya daftar LOLOS dan daftar SCAN tidak
  berbeda format; daftar SCAN menambah `scan: True`, `mcap`, `liq`.
- Sediakan view panel sendiri (tombol), dan sebut di view itu aturan yang berlaku — termasuk bahwa
  **akun X tidak wajib** — supaya operator tidak bingung kenapa ada koin tanpa X.
- Kalau daftar scan ikut dimuat ulang saat boot, koin lama tidak menghilang setelah bot restart
  (operator memakainya sebagai layar pantau, bukan log sesaat).
- **Baris daftar scan punya isi minimum — operator menagih TANGGAL, bukan cuma umur.** Tiap baris:
  simbol + nama + label sumber (bedakan tiap jaringan), CA, akun X (umur + **tanggal dibuat**),
  domain (umur + **tanggal dibuat**), jumlah koin yang pernah di-deploy dev, jumlah pemegang +
  konsentrasi top10, skor, mcap, liq, dan jam masuk. Tanggal dibuat diturunkan dari epoch hasil
  gerbang (`time.strftime("%Y-%m-%d", time.localtime(ts))`), domain memakai tanggal registrasi RDAP.
  Satu helper penyusun catatan dipakai daftar LOLOS dan daftar SCAN supaya formatnya tidak berbeda.
- **Kolom tanggal bisa KOSONG tanpa ada bug: gerbang yang timeout tetap meloloskan koin.** Kalau
  kebijakan bot "gerbang timeout → lanjut dengan info yang ada", hasil gerbangnya berisi
  `age_days: None` dan catatannya kehilangan tanggal — itu konsekuensi, bukan galat. Dua hal wajib
  supaya tidak menyesatkan: (a) saat menyusun catatan, kalau umur/tanggal kosong sementara
  handle/domainnya ADA, baca ulang SEKALI (tanpa memblokir alur) untuk melengkapi; (b) di tampilan
  tulis "gak kebaca" — biarkan blank, karena blank dibaca operator sebagai "umur tak terhingga"
  atau "bot rusak".
- **Cache gerbang menyimpan KEGAGALAN juga, jadi baca-ulang biasa mengembalikan kegagalan yang sama.**
  Modul gerbang yang menyimpan hasil ke cache ber-TTL (mis. 3600 detik) menyimpan hasil sukses MAUPUN
  gagal, sehingga panggilan pelengkap mengembalikan entri gagal itu seketika. Butuh parameter bypass
  (`force=True`) yang melewati pembacaan cache. Pasang hanya di jalur pelengkap catatan (beberapa koin
  per menit), JANGAN di jalur gerbang normal.
- **Koin berskor lolos bisa muncul di daftar scan JUSTERU karena aturannya "semua koin yang lolos
  syarat masuk daftar".** Kalau begitu, judul view tidak boleh berbunyi "cuma dipantau, gak dibeli";
  beri status PER BARIS (`masuk rekomendasi beli` vs `gak dibeli — dipantau N menit`) supaya operator
  tidak menyimpulkan koin bagus tidak akan dieksekusi.

## Cara membuktikan (bukan cuma membaca kode)

- **Alat uji WAJIB membaca config, jangan menuliskan ambangnya di skrip.** Pernah kejadian: ambang
  dinaikkan 3%→8% di config, tapi alat uji tetap mencetak "SINYAL BELI" di +3,1% karena angkanya
  ditulis di dalam skrip uji (`elif naik >= 3.0`). Uji yang hardcode akan selalu lulus sambil
  menyembunyikan perubahan produksi — dan justru bikin panik seolah kodenya salah. Baca
  `config/sniper.json` di awal skrip uji, lalu cetak ambang efektifnya di keluaran.
- **Uji batasnya, bukan cuma satu titik:** ambang −0,1 · ambang · ambang +0,1 (mis. 7,9% TUNGGU,
  8,0% SIAP BELI, 8,1% SIAP BELI). Ini yang membuktikan pembulatan/konversi persen↔fraksi benar.
- **Periksa satuan di dua sisi:** persen (8.0) vs fraksi (0.08). Kode produksi yang benar berbentuk
  `(naik_pct / 100.0) < min_hijau_pct`; kalau salah sisi, ambang 8% akan berperilaku seperti 800%.

1. Uji fungsi gerbang langsung: `check_x("", wajib=False)` → lolos · `check_x(handle_pakai_ulang)` →
   tolak · `check_domain("")` → tolak · `check_domain(domain_baru)` → lolos.
2. Baca banner boot proses yang SEDANG jalan (bukan isi file config) untuk melihat toggle efektif
   setelah merge default.
3. Uji catat + render daftar scan pakai objek tiruan, dengan `SCAN_PATH` diarahkan ke file sementara
   supaya data produksi tidak terkotori.

Dua jebakan yang bikin alat ujinya sendiri menipu:

- **Periksa dulu perender panel itu sinkron atau async sebelum memanggilnya di alat uji.** Memanggil
  perender sinkron lewat `asyncio.run(...)`/`await` gagal palsu (`object tuple can't be used in
  'await' expression`) dan kelihatan seperti bug tampilan padahal tampilannya benar. Cek dulu dengan
  `search_files`/`grep -n "def <nama_render>"`: tanpa `async` di depannya, panggil langsung.
- **Bukti tampilan = render view-nya offline dengan objek tiruan, lalu CETAK teks + tombolnya.** Assert
  potongan yang menentukan (tanggal muncul, `dev: 1`, `pemegang 42`, ada URL `gmgn.ai` dan
  `fomo.family`), bukan cuma "tidak error". Ini juga satu-satunya cara cepat membuktikan tombol
  deep-link menempel di baris yang benar.
