## 1. Loop waktu tetap (jangan pakai delta variabel)

Game yang memakai `dt` dari rAF berubah perilakunya saat fps turun (di mesin juri
yang lebih lambat). Pakai akumulator:

```js
const TICK = 1 / 60;              // detik per langkah simulasi
let acc = 0, lalu = performance.now();
function frame(sekarang) {
  let dt = (sekarang - lalu) / 1000; lalu = sekarang;
  if (dt > 0.25) dt = 0.25;        // tab yang di-background tidak meledakkan sim
  acc += dt;
  let langkah = 0;
  while (acc >= TICK && langkah < 5) { simulasi(TICK); acc -= TICK; langkah++; }
  gambar(acc / TICK);              // interpolasi untuk render halus
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
```

Kode lengkap (loop + input + RNG + tumbukan + kamera) di
`references/loop-input-camera.md`.

