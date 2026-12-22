# Mode mobile untuk panel dashboard (viewport 390 px)

Dipakai saat operator bilang "tampilan mobile juga rapi" / "pastikan tidak ada eror di HP".
Definisi selesai: halaman **tidak** bergeser horizontal, tabel padat terbaca, target sentuh cukup,
dan **0 error JS** — semuanya diukur, bukan dikira-kira.

## 1. Nyalakan emulasi viewport dan buktikan dulu

```python
cdp('Emulation.setDeviceMetricsOverride', width=390, height=844,
    deviceScaleFactor=1, mobile=False)
goto_url('http://127.0.0.1:8080/<panel>?nc=<acak>')
wait_for_load()
print(js("({vw: innerWidth, mq: matchMedia('(max-width:640px)').matches})"))
```

`vw` harus 390 dan `mq` harus `true`. Kalau `vw` masih 900–1300, emulasi tidak terpakai:
jangan menyimpulkan "CSS media query tidak jalan" dari pengukuran yang salah viewport.
Memperkecil window browser (`Browser.setWindowBounds`) **tidak** mengubah viewport di
backend headless — yang mengubah hanya `Emulation.setDeviceMetricsOverride`.

## 2. Setelah mengubah CSS, reload paksa sebelum mengukur

Server mengirim `Cache-Control: no-store` pun browser pada sesi verifikasi yang sama bisa
masih memakai HTML lama. Gejalanya: `curl` menunjukkan aturan baru, `getComputedStyle`
menunjukkan aturan lama, dan semua pengukuran terlihat "tidak berubah".

```python
js("location.reload(true)")
time.sleep(7)          # beri waktu fetch data panel selesai
```

Kalau masih lama: `goto_url(url + '?nc=' + str(time.time()))`.

## 3. Skrip audit overflow

```javascript
(() => {
  const vw = innerWidth;
  const bad = [...document.querySelectorAll('body *')].filter(el => {
    const r = el.getBoundingClientRect();
    return r.width > 0 && (r.right > vw + 1 || r.left < -1)
        && !el.closest('.tablewrap');          // tabel memang boleh lebih lebar
  }).slice(0, 10).map(el => ({tag: el.tagName, cls: String(el.className).slice(0,40)}));
  return {
    vw, docW: document.documentElement.scrollWidth,
    overflow: document.documentElement.scrollWidth > vw + 1,
    bad,
    errs: (window.__errs || []).length
  };
})()
```

`overflow: true` = halaman bergeser; `bad` = elemen yang keluar layar di luar tabel.
`.tablewrap` dikecualikan karena wadah itu memang punya `overflow-x:auto`.

## 4. Tabel padat → kartu (tanpa menyentuh JS render)

```css
@media (max-width:640px){
  #kartu thead{display:none}
  #kartu .tablewrap{overflow:visible !important}
  #kartu .tablewrap table{min-width:0 !important;width:100% !important}
  #kartu tbody tr{
    display:block;border:1px solid var(--line);border-radius:12px;
    padding:10px 12px;margin:0 0 10px;background:#fff}
  #kartu tbody td{
    display:grid;grid-template-columns:96px minmax(0,1fr);
    align-items:center;column-gap:10px;
    border:none;padding:4px 0;font-size:12.5px;text-align:right}
  #kartu tbody td::before{content:"";color:#6b7280;font-weight:600;font-size:11px}
  #kartu tbody td:nth-child(1)::before{content:"Koin"}
  #kartu tbody td:nth-child(2)::before{content:"Arah"}
  #kartu tbody td:nth-child(3)::before{content:"Leverage"}
  /* … lanjutkan sesuai urutan kolom tabel itu */
}
```

Label lewat `nth-child` aman selama urutan kolom tetap; tidak perlu menambah `data-label`
di setiap `<td>` atau mengubah template string render.

## 5. Jebakan: nilai "hilang" karena `min-width` tabel

Gejala di screenshot: kartu menampilkan label di kiri dan **ruang kosong** di kanan.
Penyebab: aturan tabel-scroll (`table{min-width:540px}`) tetap berlaku, sehingga kolom grid
menjadi `96px 408px` = 504 px di dalam kartu 366 px; nilai terdorong keluar layar.

Deteksi satu baris:

```javascript
const td = document.querySelector('#kartu tbody td');
getComputedStyle(td).gridTemplateColumns   // '96px 408px' = bug
```

Obatnya `min-width:0; width:100%` untuk tabel di dalam kartu-mode + `overflow:visible` pada
wadahnya. Sesudah itu ukur lagi: total kolom harus ≤ lebar kartu (mis. `96px 189px`).

## 6. Sisa aturan mobile yang sudah diterima operator

- `html,body{overflow-x:hidden;max-width:100%}` sebagai jaring pengaman, tapi **bukan** pengganti
  perbaikan elemen yang meluber — selalu cari pelakunya dulu.
- Grid metrik kartu: 2 kolom, label 9,5–10 px, nilai 14–15 px, `white-space:nowrap` pada nilai.
- Tombol & segmented: tinggi ≥40 px, `flex:1` di dalam wadah sehingga mudah ditekan.
- Tabel yang tetap tabel: beri `geser tabel →` (tampil hanya di mobile) supaya operator tahu
  isinya bisa digeser.
- Section yang dipindah (mis. "taruh di paling bawah"): verifikasi **urutan nyata** lewat
  `getBoundingClientRect().top + scrollY` per section dan pastikan yang diminta punya nilai terbesar.

## 7. Bukti yang dilaporkan ke operator

Sebutkan angka: viewport, `docW`, status overflow, jumlah baris yang tampil, tinggi tombol,
dan jumlah error JS. Sertakan screenshot (mobile) supaya dia bisa menilai sendiri. Kalau ada
cacat yang baru ketahuan saat uji, sebutkan cacatnya dan perbaikannya — bukan hanya "sudah rapi".
