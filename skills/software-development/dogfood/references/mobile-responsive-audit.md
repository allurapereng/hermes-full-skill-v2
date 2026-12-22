# Audit responsif mobile (viewport 390×844)

Dipakai saat user meminta panel/web "rapi di HP" atau melaporkan layout rusak di mobile. Tujuannya bukti terukur,
bukan tangkapan layar yang terlihat "kurang lebih rapi".

## 1. Emulasi dan cache

```python
cdp('Emulation.setDeviceMetricsOverride', width=390, height=844, deviceScaleFactor=1, mobile=False)
goto_url(url + '?v=9911')
wait_for_load(); time.sleep(2)
js('location.reload(true)')
time.sleep(6)
```

- `mobile=True` bisa gagal menempel: DPR berubah (3) tetapi `innerWidth` tetap lebar desktop. Selalu cetak `innerWidth`
  sebelum dan sesudah; kalau masih 1280, jangan uji — perbaiki dulu cara set viewport.
- `window.resizeTo` dan `Browser.setWindowBounds` tidak mengubah viewport di browser headless terkelola.
- Tanpa reload paksa, CSS baru tidak terpakai dan kamu akan "memperbaiki" masalah yang sudah beres.

## 2. Pengukuran

```js
(() => {
  const vw = innerWidth, tw = document.querySelector('.tablewrap');
  const bad = [...document.querySelectorAll('body *')].filter(el => {
    const r = el.getBoundingClientRect();
    return r.width > 0 && (r.right > vw + 1 || r.left < -1) && !el.closest('.tablewrap');
  }).slice(0, 10).map(el => ({tag: el.tagName, cls: String(el.className).slice(0, 30)}));
  return {vw, docW: document.documentElement.scrollWidth, bad,
          tableClient: tw && tw.clientWidth, tableScroll: tw && tw.scrollWidth,
          tableOverflow: tw && getComputedStyle(tw).overflowX};
})()
```

Lulus bila: `docW ≤ vw + 1`, `bad` kosong, dan setiap wadah tabel punya `overflow-x:auto` (geser terjadi di dalam kartu,
 bukan pada halaman).

## 3. Pola CSS yang terbukti

```css
@media (max-width: 640px){
  html, body{overflow-x:hidden; max-width:100%}
  .wrap{padding:16px 12px 40px}
  .hero, .two{grid-template-columns:1fr !important}
  .metric-grid{grid-template-columns:1fr 1fr !important; gap:10px 12px}
  .metric-grid b{white-space:nowrap; font-size:14px}   /* angka jangan pecah 2 baris */
  .btn{min-height:40px; padding:10px 14px; font-size:12.5px}  /* target sentuh */
  .seg{width:100%} .seg .btn{flex:1}
}
```

## 4. Tabel → kartu (tanpa geser)

```css
@media (max-width: 640px){
  #tabel-utama thead{display:none}
  #tabel-utama .tablewrap{overflow:visible !important}
  #tabel-utama .tablewrap table{min-width:0 !important; width:100% !important} /* WAJIB */
  #tabel-utama tr{display:block; border:1px solid var(--line); border-radius:12px;
                  padding:10px 12px; margin:0 0 10px; background:#fff}
  #tabel-utama td{display:grid; grid-template-columns:96px minmax(0,1fr);
                  align-items:center; column-gap:10px; border:none; padding:4px 0;
                  font-size:12.5px; text-align:right}
  #tabel-utama td:nth-child(1)::before{content:"Koin"}
  #tabel-utama td:nth-child(2)::before{content:"Arah"}
  /* lanjutkan label per kolom sesuai urutan tetap tabel */
}
```

`td::before` memberi label tanpa menyentuh JS render. Cocok untuk tabel dengan urutan kolom tetap.
Tabel lain yang tetap tabel: biarkan `min-width:540px` + `overflow-x:auto` + petunjuk "geser tabel →".

## 5. Verifikasi visual dan struktural

- `getComputedStyle(td).gridTemplateColumns` harus ≤ lebar kartu. `"96px 408px"` di kartu 366px = nilai meluber.
- `w.scrollLeft = 60` lalu baca nilainya: bila berubah, wadah benar-benar bisa digeser.
- Screenshot + `vision_analyze` untuk menangkap tumpang tindih yang tidak terdeteksi angka (teks bertumpuk, kontras).
- Cek juga setelah perubahan: 0 error JS (`window.__errs`) dan jumlah baris tabel tetap sama seperti desktop.

## 6. Pitfall

- Media query yang ditulis benar bisa tampak "tidak jalan" hanya karena cache — selalu reload paksa dulu.
- `overflow-x:hidden` pada `html,body` menyembunyikan overflow, bukan memperbaikinya: pastikan elemen penyebab sudah
  dibungkus wadah scroll sendiri, kalau tidak isi jadi terpotong tanpa bisa dijangkau.
- Mengubah urutan seksi: pindahkan blok `<section>` utuh (cari penutup `</section>` pertama), lalu verifikasi urutan dengan
  `getBoundingClientRect().top + scrollY`, bukan dari urutan teks di file.
