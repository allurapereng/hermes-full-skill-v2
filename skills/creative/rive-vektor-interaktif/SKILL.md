---
name: rive-vektor-interaktif
description: "Use when animating reactive vector art with Rive."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [rive, vector, animation, state-machine, canvas, wasm]
triggers:
  - "animasi vektor yang bereaksi saat diklik atau di-hover"
  - "memasang @rive-app/canvas dan memuat berkas .riv di halaman"
  - "mengirim input state machine (trigger, boolean, number) ke Rive"
  - "mengganti GIF/Lottie dengan animasi kanvas yang stateful"
metadata:
  hermes:
    category: creative
---
# Rive — animasi vektor reaktif

Runtime resmi rive-app (`@rive-app/canvas`, WASM) untuk memutar berkas `.riv` dan memberi input state machine (klik, hover, nilai game). Bukan GIF: animasi vektor yang bereaksi.

## When to Use

- Animasi yang harus menanggapi input user (hero interaktif, karakter game, ikon stateful).
- Banyak animasi kecil di satu halaman (canvas 2D tidak kena batas konteks WebGL).
- Punya/membuat berkas `.riv` (Rive Editor atau Rive CLI untuk agent).
- Mau mengganti GIF/Lottie statis dengan animasi kanvas yang dikendalikan state machine.

- Bukan untuk: animasi deklaratif sekali jalan (CSS/GSAP), berkas Lottie `.json` (`lottie-web`/`web-motion-arsenal`), atau ilustrasi SVG statis (`illustration-arsenal`). Untuk efek 3D penuh pakai `threejs-web3d-arsenal`.

## Alur kerja

1. Siapkan berkas `.riv`; catat nama state machine dan nama tiap input dari Rive Editor.
2. Pasang paket `@rive-app/canvas`; untuk produksi salin `rive.js` + `rive.wasm` ke `aset/` agar tidak bergantung CDN.
3. Buat `<canvas>` berukuran tetap, lalu inisialisasi `new rive.Rive({ src, canvas, stateMachines, autoplay, layout, wasmUrl })`.
4. Di `onLoad` panggil `r.resizeDrawingSurfaceToCanvas()`; di `onLoadError` pasang fallback (mis. gambar statis).
5. Ambil input lewat `r.stateMachineInputs('NamaMesin')`; `.fire()` untuk trigger, `.value` untuk boolean/number.
6. Sambungkan event DOM (click, pointerenter, game loop) ke input; panggil `r.cleanup()` saat komponen dilepas.
7. Uji di localhost; cek konsol, `stateMachineNames`, dan tangkapan layar. Di mobile batasi lebar kanvas ≤360 px.

## Perintah nyata

```sh
npm i @rive-app/canvas
sed -n '1,25p' node_modules/@rive-app/canvas/package.json   # cek versi & entry point
mkdir -p aset
cp node_modules/@rive-app/canvas/rive.js node_modules/@rive-app/canvas/rive.wasm aset/
npx --yes serve aset -l 4173                                # lalu buka http://localhost:4173
```

```js
// aset/rive.js adalah bundle UMD; di HTML polos pakai global rive.Rive
const r = new rive.Rive({
  src: '/aset/kartu.riv',
  canvas: document.getElementById('kartu'),
  stateMachines: 'State Machine 1',
  autoplay: true,
  wasmUrl: '/aset/rive.wasm',
  layout: new rive.Layout({ fit: rive.Fit.Contain, alignment: rive.Alignment.Center }),
  onLoad: () => { r.resizeDrawingSurfaceToCanvas() },
  onLoadError: () => { document.body.dataset.rive = 'offline' },
})

function input(mesin, nama, nilai) {
  const i = (r.stateMachineInputs(mesin) || []).find((x) => x.name === nama)
  if (!i) return
  if (i.type === 2) i.value = nilai          // number
  else if (i.type === 1) i.value = nilai     // boolean
  else i.fire()                             // trigger
}

document.getElementById('kartu').onclick = () => input('State Machine 1', 'tekan', true)
```

```html
<canvas id="kartu" width="600" height="400"></canvas>
<script src="/aset/rive.js"></script>
```

## Bukti terpasang (VPS ini)

`/root/pustaka-web/uji/` = demo hidup: `index.html` + `aset/{rive.js,rive.wasm,uji.riv}`. Uji 17 Des: kanvas 642×428 terisi animasi, `stateMachineNames` = `['State Machine 1']`, tanpa galat konsol selain favicon. Tangkap layar `/tmp/uji-lr2.png`.

## Jebakan

- Skrip CDN/npm bukan modul ES: `import rive from '@rive-app/canvas'` hanya untuk bundler. Di HTML polos pakai `<script src="…/rive.js"></script>` lalu `rive.Rive` (global).
- `.riv` beda dengan `.json` Lottie — jangan tertukar.
- `stateMachines` harus persis nama mesin di berkas; salah nama = diam tanpa galat.
- `resizeDrawingSurfaceToCanvas()` wajib setelah load, kalau tidak tampak buram di layar Retina.
- Berkas lintas origin butuh CORS; simpan `.riv` di domain sendiri bila ragu.
- Trigger: `input.fire()`, bukan `value = true` (boolean dipakai untuk keadaan, bukan sekali-jalan).
- Bersihkan di SPA: `r.cleanup()` saat unmount, jangan biarkan RAF menumpuk.
- **Karakter gelap di kartu gelap tidak terbaca tanpa panggung.** Yang terlihat hanya matanya. Beri lapisan radial terang di belakang kanvas (putih → biru tua → transparan, `filter:blur`, `pointer-events:none`) plus `drop-shadow` ganda (glow + bayangan tanah), dan jangan menaruh gradien peredup bawah lebih dari ~25% tinggi kartu atau kaki ikut tenggelam. Uji dengan gambar, bukan dengan asumsi.
- **Di mobile, kanvas jangan didahulukan di atas judul/CTA** (`order:-1` menenggelamkan CTA di bawah lipatan); batasi lebarnya (≤360 px) dan pakai rasio lebar (16:11) supaya tinggi tidak memakan layar.
- Tanpa berkas `.riv` sendiri? Buat lewat Rive CLI (`rive.app/agents`) atau pakai contoh dari rive-app/rive-wasm.

## Verifikasi

- Muat halaman di localhost: `stateMachineNames` berisi nama mesin, kanvas terisi gambar, konsol bersih.
- Uji satu input sah (klik memicu trigger) dan satu nama input salah (tidak ada perubahan, tanpa crash).
- Jalankan ulang 2×; animasi yang sama harus mulai dari keadaan awal yang sama setelah reload.

## Sumber

- https://rive.app/docs/runtimes/web/web-js
- https://rive.app/docs/runtimes/web/state-machines
- https://rive.app/docs/runtimes/web/inputs
- https://github.com/rive-app/rive-wasm
