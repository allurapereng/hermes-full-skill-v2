# Panel web trading: render, mobile, dan verifikasi

Dipakai saat membangun/memperbaiki panel `/trade` (HTML statis + JSON per seksi yang disajikan
`http.server` di `panel.py`). Isinya cara yang terbukti, urutan verifikasi, dan jebakan yang sudah menggigit.

## 1. Struktur yang bekerja

- **Satu halaman statis** (`web/trade.html`, ±33 KB, satu blok `<script>`) + **JSON per seksi**:
  `trade_data.json` (6 lapis + sparkline), `trade_tf.json` (multi-TF), `trade_futures.json` (screener),
  `trade_live.json` (harga WS), `trade_uji` & `trade_ilmu` (dihitung saat request dari modul engine).
- Route baru ditambahkan di `do_GET`/`do_POST` `panel.py` **sebelum** fallback rute lain; setiap route menulis
  `return` sendiri supaya tidak jatuh ke handler berikutnya.
- Handler **meng-import modul engine** (`importlib.util.spec_from_file_location`) agar parameter/state tidak
  diduplikasi. Konsekuensi: kalau modul punya konstanta path yang sama dengan variabel data, impor akan gagal
  senyap di dalam `try/except` — cetak jumlah yang termuat setelah wiring.
- **Path berspasi** (`/root/TRADE/analisa bitcoin`) tidak bisa menjadi argumen PM2 (dipecah jadi dua). Buat symlink
  tanpa spasi lalu jalankan lewat symlink:
  ```
  ln -sfn "/root/TRADE/analisa bitcoin" /root/btcpanel
  pm2 start /root/btcpanel/panel/live_engine.py --name trade-live --interpreter python3
  ```
- **Jadwal refresh** yang tidak saling mengunci: WebSocket harga (~1,5 dtk), siklus analisa 20 dtk, screener berat
  dijalankan di **thread terpisah** setiap 240 dtk (kalau di loop utama, scan 60+ dtk memblokir harga).

## 2. Verifikasi render (wajib, bukan asumsi HTTP 200)

1. Ekstrak isi `<script>` lalu `node --check` — wajib OK.
2. Bandingkan id yang dipakai JS (`$("...")`, `getElementById("...")`) dengan `id="..."` di HTML;
   selisih harus **0**. Referensi yatim = `null` di tengah render, kartu kosong tanpa error terlihat.
3. Cek keseimbangan blok: `grep -c "<section"` == `grep -c "</section>"`.
4. Baca DOM nyata di browser: `textContent` kartu utama, jumlah baris `#u-openrows` / `#layers` / `#fut-rows`,
   dan `window.__errs` (pasang `window.addEventListener('error', ...)` di harness bila perlu).
5. Setelah edit HTML/CSS, **reload paksa** sebelum mengukur. `Cache-Control: no-store` dari server tidak menjamin
   browser tidak menyajikan salinan lama; gejala "CSS/JS baru tidak berlaku" hampir selalu cache.

## 3. Emulasi mobile di headless

```python
cdp('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=1, mobile=False)
```

- Hanya bentuk ini yang mengubah `innerWidth` menjadi 390 dan mengaktifkan `matchMedia('(max-width:640px)')`.
- `mobile=True` + `deviceScaleFactor=3` **tidak** mengubah `innerWidth` di harness ini (tetap ±925), dan
  `Browser.setWindowBounds` juga tidak — jangan simpulkan "mobile aman" dari pengukuran itu.
- Setelah override, `goto_url(...)` lalu reload; ukur ulang `innerWidth` untuk memastikan override masih aktif.

Metrik yang diperiksa:

| Metrik | Lulus bila |
|---|---|
| `document.documentElement.scrollWidth` | ≤ `innerWidth + 1` |
| elemen dengan `right > innerWidth` | tidak ada, kecuali isi `.tablewrap` (memang digeser) |
| `.botgrid` | `display:grid`, 2 kolom di mobile |
| tinggi tombol | ≥ 40 px (target sentuh) |
| `jsErrors` | 0 |

## 4. Card-mode tabel di mobile

Tabel 10–11 kolom tidak boleh dipaksa muat; ubah menjadi kartu berlabel.

```css
@media (max-width:640px){
  #ujicard thead{display:none}
  #ujicard .tablewrap{overflow:visible !important}
  #ujicard .tablewrap table{min-width:0 !important;width:100% !important}
  #u-openrows tr{display:block;border:1px solid var(--line);border-radius:12px;padding:10px 12px;
    margin:0 0 10px;background:#fff}
  #u-openrows td{display:grid;grid-template-columns:96px minmax(0,1fr);align-items:center;
    column-gap:10px;border:none;padding:4px 0;font-size:12.5px;text-align:right}
  #u-openrows td::before{content:"";color:#6b7280;font-weight:600;font-size:11px}
  #u-openrows td:nth-child(1)::before{content:"Koin"}
  #u-openrows td:nth-child(2)::before{content:"Arah"}
  /* … lanjutkan per kolom; histori punya label sendiri */
}
```

Jebakan yang sudah menggigit:
- **`table{min-width:540px}` merusak card-mode.** Kolom menjadi `96px 408px`, nilai terdorong keluar kartu dan
  tampak "label tanpa nilai" — terlihat seperti bug render padahal murni lebar minimum tabel. Selalu set
  `min-width:0;width:100%` untuk tabel yang di-card-kan, dan verifikasi `getComputedStyle(td).gridTemplateColumns`
  totalnya ≤ lebar baris.
- `display:flex; justify-content:space-between` pada `td` bekerja tapi kurang deterministik saat isi berupa teks +
  elemen; `display:grid` dengan dua kolom eksplisit lebih stabil.
- Tabel yang tetap tabel: `.tablewrap{overflow-x:auto;-webkit-overflow-scrolling:touch}` + `table{min-width:540px}`
  dan petunjuk `geser tabel →` lewat `::before` (hanya di mobile).
- `html,body{overflow-x:hidden}` hanya di dalam media query mobile — jangan di desktop, karena menyembunyikan bug
  layout yang seharusnya terlihat.

## 5. Tombol, segmented control, dan status

- Tombol dasar: radius 12 px, padding 9/16, hover naik 1 px + shadow, `:active` mengecil, `:focus-visible` ring
  biru. Target sentuh mobile ≥ 40 px.
- Segmented control: `.seg{padding:4px;background:#f3f5f9;border-radius:14px}` dan `.seg .btn{border:none;background:transparent}`;
  yang aktif diberi latar putih + shadow. Di mobile `.seg{width:100%}` + `.seg .btn{flex:1}`.
- **Penandaan aktif lewat JS, bukan class CSS saja**: `style.setProperty("background-color", "#fff", "important")`,
  `color`, `box-shadow`, dan `transition:none`. Transisi `background` yang tidak pernah repaint di headless membuat
  tombol aktif tetap transparan walau aturan CSS benar.
- Chip status menampilkan keadaan nyata: `mode PAPER`, `mode LIVE_BLOCKED · <alasan>`, `kunci binance · TERVERIFIKASI`.
  Tombol yang tampak aktif tanpa efek adalah kebohongan termahal di panel trading.

## 6. Branding/header

- `<title>` + wordmark: span gradien (weight 800) + badge kapsul (`BINANCE FUTURES`, 12,5 px, tracking .18em,
  padding 4/11) + logo inisial. Badge < 12 px terbaca "mengambang" dan dikeluhkan.
- Nav pil anchor (`#tfcard`, `#futcard`, `#ujicard`, `#ilmucard`) memudahkan lompat ke seksi di HP.

## 7. Checklist singkat sebelum melapor "sudah rapi"

```
node --check        → OK
id JS vs id HTML    → selisih 0
<section> balance   → sama
mobile 390px        → scrollWidth ≤ innerWidth, 0 elemen meluber (luar .tablewrap)
card-mode tabel     → td grid total ≤ lebar baris, label ::before tampil
browser render      → angka kartu terisi, baris tabel > 0, jsErrors 0
```
