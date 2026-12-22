---
name: design-spatial
description: 'Use when fixing spacing, alignment and visual balance.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Design spatial

## When to use

- Layout yang sudah jadi terasa "off": elemen tidak sejajar, jarak tidak konsisten, atau beban visual berat di satu sisi — perlu diukur dan dirapikan, bukan didesain ulang dari nol.
- Halaman lolos build tapi ada overflow horizontal, elemen bertabrakan, atau titik fokus hilang di salah satu lebar layar.
- Perlu bukti terukur (centroid, rhythm, collision) untuk menolak/menerima hasil render sebelum menyatakan selesai.
- Bukan untuk: memilih arah visual/brand dari nol (pakai `tastegate` / `hx-m-taste-arah`), atau audit aksesibilitas WCAG penuh (`hx-web-audit-aksesibilitas`).

## Alur kerja

1. Render halaman di beberapa lebar (390px phone, 768px, 1280px desktop) dengan server statis: `python3 -m http.server 4173`, lalu screenshot headless.
2. Kritik dengan mata segar, bukan mata pembuat: minta judge terpisah (subagent yang tidak menulis halaman) mencari apa yang **salah** — kolisi, tepi menempel, alignment ragged, beban timpang, tidak ada focal point, patah di lebar tertentu.
3. Gate wajib overflow: `document.documentElement.scrollWidth > innerWidth` harus false di semua lebar. **Jangan** pakai `overflow-x:hidden` untuk menutupi; `clip` hanya untuk dekorasi yang disengaja setelah cek focus ring, menu, dan konten offscreen.
4. Audit angka: tempel `scripts/layout-audit.js` ke `browser_evaluate` (Playwright MCP), lalu ambil screenshot ber-overlay dan lihat gambarnya. Angka menunjuk lokasi; mata memutuskan apakah itu cacat nyata atau pilihan desain.
5. Ukur keseimbangan: rasterisasi halaman, hitung centroid massa visual; target `|centroid_x − 0.50| < 0.03`. Jangan mengandalkan VLM atau perasaan.
6. Perbaiki temuan yang nyata (prioritas: overflow/collision → contrast/tap → alignment/spacing rhythm), render ulang, ulangi audit sampai bersih.
7. Ulangi di lebar lain; satu perbaikan yang benar di desktop bisa merusak breakpoint lain.

## Perintah kunci

```js
// gate overflow — semua elemen, semua lebar
document.querySelectorAll('*').forEach(el => {
  const r = el.getBoundingClientRect();
  if (r.right > innerWidth + 1 || r.left < -1) console.log(Math.round(r.right), el);
});
```

```js
// di Playwright MCP: tempel isi scripts/layout-audit.js utuh, lalu panggil
browser_evaluate({ function: "() => { /* <paste scripts/layout-audit.js> */ ; return __audit({}); }" })
browser_take_screenshot()   // overlay sekarang ada di halaman — LIHAT gambarnya
```

```js
// opsi audit: selector yang tepi kirinya harus sejajar + kontainer rhythm vertikal
__audit({ align: '.card .title, .card .price', space: '.feature-list', draw: true })
__clearAudit()
```

```js
// konstanta kepadatan tipografi untuk cek ritme (portrait/h1/kicker/lead/body/meta)
const DENS = {portrait:0.34, h1:0.82, kicker:0.42, lead:0.22, body:0.16, meta:0.5};
```

## Jebakan

- **`100vw`** termasuk lebar scrollbar (~15px) — di halaman yang scroll vertikal ini menjamin overflow horizontal. Pakai `100%`.
- **Flex/grid child tanpa `min-width:0`** tidak mau menyusut di bawah kontennya (judul panjang di card, `<pre>` di grid cell). Tambahkan `min-width:0`.
- **String panjang tanpa spasi** (URL, hash, token): `overflow-wrap:anywhere` atau `word-break:break-word`.
- **Header/nav/toolbar**: `flex-wrap: wrap`, jangan `nowrap`; item yang tumbuh akan mendorong keluar layar.
- Lebar piksel tetap lebih besar dari viewport, margin negatif besar, atau elemen `position:absolute` raksasa adalah penyebab overflow tersering.
- **Jangan pernah menerima metrik yang belum dilihat.** Flag adalah petunjuk untuk melihat, bukan keputusan otomatis; avatar di banner "bertabrakan" bisa jadi desain yang disengaja.
- **Gunakan signal untuk menangkap kecelakaan, bukan menegakkan konvensi.** Drift alignment 7px mungkin ganjil atau justru optical adjustment.
- **Gate = correctness** (overflow, contrast, tap); **signal = convention** (balance, alignment, spacing rhythm). Jangan memperlakukan signal sebagai hard fail.
- **Urutan tata letak mengikuti TASK**, bukan urutan teknis: control di atas, hasil di dekat aksi, hentikan di titik tugas berakhir.
- Jangan memotong audit jadi "sekali jalan" pada satu lebar; bug breakpoint klasik muncul di 768–1024px.

## Verifikasi

- Semua lebar yang diuji melaporkan 0 pelanggaran overflow (`scrollWidth <= innerWidth`).
- Screenshot ber-overlay benar-benar dilihat; setiap flag yang diabaikan punya alasan tertulis.
- Centroid memenuhi `|centroid_x − 0.50| < 0.03` atau penyimpangan dijelaskan sebagai pilihan.
- Jalankan ulang `__audit({})` setelah perbaikan terakhir; hitungan tidak bertambah.

## Sumber

- https://web.dev/articles/cls
- https://developer.mozilla.org/en-US/docs/Web/CSS/overflow
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- https://utopia.fyi/
