# Loop, input, kamera — kode yang dipakai

Semua potongan di bawah sudah dipakai di entri GELANGGANG (kanvas 1280×720,
4 petarung × 12 jurus, 4 tangkapan layar, 0 galat JS, 61 fps di Chrome headless).

## 1. Kerangka minimal

```html
<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gelanggang</title>
<style>
  html,body{margin:0;height:100%;background:#0b0d12;color:#e5e7eb;
            font:16px system-ui;-webkit-user-select:none;user-select:none}
  #panggung{position:relative;width:100%;height:100%;display:grid;place-items:center}
  canvas{width:min(100vw,calc(100vh*16/9));height:auto;image-rendering:pixelated;
         display:block;background:#111827}
  #hud{position:absolute;top:0;left:0;right:0;display:flex;gap:12px;
       padding:10px 14px;font-size:clamp(14px,2.6vw,22px);font-weight:700;
       pointer-events:none;text-shadow:0 1px 2px #000}
  #hud .kanan{margin-left:auto}
</style></head><body>
<div id="panggung">
  <canvas id="kanvas" width="1280" height="720"></canvas>
  <div id="hud"><span id="skor">SKOR 0</span><span id="gelombang">RONDE 1</span>
       <span class="kanan" id="waktu">60</span></div>
</div>
<script src="./main.js"></script>
</body></html>
```

HUD di HTML (bukan `fillText`) — itu yang membuatnya tetap terbaca saat kanvas
menyusut ke 390 px.

## 2. Loop waktu tetap

```js
const TICK = 1/60, MAKS_LANGKAH = 5;
let acc = 0, lalu = performance.now();
const dunia = { t: 0, skor: 0, ronde: 1, selesai: false };

function frame(sekarang) {
  let dt = (sekarang - lalu) / 1000; lalu = sekarang;
  if (dt > 0.25) dt = 0.25;
  acc += dt;
  let n = 0;
  while (acc >= TICK && n < MAKS_LANGKAH) { simulasi(TICK); acc -= TICK; n++; }
  gambar(acc / TICK);
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
```

`simulasi(TICK)` **tidak boleh** menyentuh DOM atau waktu nyata; `gambar(alpha)`
boleh (interpolasi posisi agar halus).

## 3. Input keyboard + pointer

```js
const tombol = Object.create(null);
addEventListener("keydown", (e) => {
  if ([" ", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Enter"].includes(e.key)) e.preventDefault();
  tombol[e.key.toLowerCase()] = true;
  if (e.key === "Enter") mulai();
}, { passive: false });
addEventListener("keyup", (e) => { tombol[e.key.toLowerCase()] = false; });
addEventListener("blur", () => { for (const k in tombol) tombol[k] = false; });

const kanvas = document.getElementById("kanvas");
const duniaLebar = 1280, duniaTinggi = 720;
kanvas.addEventListener("pointerdown", (e) => {
  const r = kanvas.getBoundingClientRect();
  const x = (e.offsetX / r.width) * duniaLebar;
  const y = (e.offsetY / r.height) * duniaTinggi;
  tembak(x, y);                      // mouse = sasaran, selalu di ruang dunia
});
```

Di `simulasi()`: `if (tombol["a"] || tombol["arrowleft"]) pemain.x -= KECEPATAN*dt;`

Alasan tombol disimpan (bukan langsung menggerakkan): gerak jadi fungsi dari
jumlah tick, bukan jumlah event — fps 30 dan fps 120 memberi kecepatan sama.

## 4. RNG ber-seed (mulberry32)

```js
function rng(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6D2B79F5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const R = rng(20261129);
const antara = (a, b) => a + (b - a) * R();
```

Cek: `grep -rn "Math.random\|Date.now" game/ --include=*.js | grep -v vendor`
harus kosong (atau hanya di kode hiasan yang tidak memengaruhi skor).

## 5. Tumbukan

```js
function tabrak(a, b) {                     // kotak vs kotak
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}
function geser(p, dx, dy, rintangan) {      // resolusi per sumbu
  p.x += dx;
  for (const r of rintangan) if (tabrak(p, r)) {
    p.x += dx > 0 ? (r.x - (p.x + p.w)) : (r.x + r.w - p.x);
  }
  p.y += dy;
  for (const r of rintangan) if (tabrak(p, r)) {
    p.y += dy > 0 ? (r.y - (p.y + p.h)) : (r.y + r.h - p.y);
    if (dy > 0) p.diTanah = true;
  }
}
function kenaLingkaran(px, py, cx, cy, r) { // peluru
  const dx = px - cx, dy = py - cy;
  return dx * dx + dy * dy <= r * r;        // tanpa sqrt
}
```

## 6. Kamera

```js
function kamera(p, lebarLayar, lebarDunia) {
  const target = p.x + p.w / 2 - lebarLayar / 2;
  return Math.max(0, Math.min(target, lebarDunia - lebarLayar));
}
// menggambar:
ctx.save(); ctx.translate(-kx | 0, -ky | 0); gambarDunia(); ctx.restore();
```

`| 0` pada translate (bukan pada posisi objek) mencegah sprite bergetar di
koordinat pecahan, tanpa membuat gerak jadi kaku.

## 7. Menunggu satu frame sebelum tangkap layar

Game yang menggambar di rAF pertama kadang belum punya isi saat `screenshot`
dipanggil. Tunggu ≥ 700 ms (dua smoke test kita memakai 900 ms) dan, kalau
perlu, paksa satu tick: `document.dispatchEvent(new Event('tick'))` atau klik
kanvas sekali supaya fokus + loop mulai.
