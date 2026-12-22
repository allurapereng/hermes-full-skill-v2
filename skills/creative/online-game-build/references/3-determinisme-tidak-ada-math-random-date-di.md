## 3. Determinisme: tidak ada `Math.random` / `Date` di sim

```js
function rng(seed) {                     // mulberry32
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
```

- Seed tetap (`const R = rng(1337)`) → dua kali jalan memberi hasil sama.
- Waktu simulasi dari akumulator tick, bukan `Date.now()`.
- `Math.random()` hanya boleh untuk hiasan yang tidak memengaruhi skor/piksel utama.
- Bukti: jalankan dua kali, bandingkan hash tangkapan layar ke-2 dan ke-4.

