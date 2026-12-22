---
name: lenis-smooth-scroll
description: "Use when menambah smooth scroll Lenis di web."
version: 1.1.0
author: Hermes Agent
license: MIT
tags: [scroll, animasi, gsap, react, frontend, lenis]
triggers:
  - situs butuh scroll inersia halus
  - menyambungkan Lenis dengan GSAP ScrollTrigger
  - pakai ReactLenis/useLenis di React
  - scroll lompat atau dobel di halaman ber-Lenis
dependencies: [node, npm, lenis]
metadata:
  hermes:
    category: web-development
    tags: [scroll, animasi, gsap, react]
    related_skills: [web-motion-arsenal, web-build-ship, eldoraui-komponen]
---

# Lenis — scroll inersia

Pustaka scroll halus dari darkroom.engineering (MIT). Untuk situs/landing beranimasi.
**Bukan** untuk halaman tabel, form panjang, atau panel dengan scroll internal.

## When to use

- Landing/portofolio dengan scroll-driven animation (GSAP ScrollTrigger, Motion).
- Perlu easing scroll tanpa menulis ulang listener `wheel`/`touch`.
- Ingin animasi parallax yang mengikuti posisi scroll yang stabil.
- **Bukan untuk:** dashboard padat tabel, halaman form panjang, aplikasi dengan banyak panel
  `overflow: auto` (pakai scroll native); halaman yang isinya di bawah 2 layar.

## Langkah kerja

1. `npm i lenis`.
2. Pilih **satu** sumber RAF: `autoRaf: true` (vanilla) **atau** loop sendiri (selalu untuk React/GSAP).
3. Vanilla:
   ```js
   import Lenis from 'lenis'
   const lenis = new Lenis({ lerp: 0.1, smoothWheel: true, autoRaf: true })
   ```
4. React: `<ReactLenis root options={{ autoRaf: false }} ref={lenisRef} />` + `useLenis`,
   dan impor CSS `import 'lenis/dist/lenis.css'`.
5. GSAP: satu ticker saja —
   ```js
   gsap.ticker.add((t) => lenisRef.current?.lenis?.raf(t * 1000))
   gsap.ticker.lagSmoothing(0)
   ```
6. Verifikasi: scroll roda 900 px menghasilkan `scrollY` bertahap (bukan satu lompatan), dan
   `prefers-reduced-motion` mematikan smoothing.

## Contoh

```jsx
import { ReactLenis } from 'lenis/react'
import 'lenis/dist/lenis.css'

export default function Layout({ children }) {
  return <ReactLenis root options={{ lerp: 0.1 }}>{children}</ReactLenis>
}
```

```js
// jeda/resume saat modal terbuka
lenis.stop(); lenis.start()
// lompat ke anchor
lenis.scrollTo('#harga', { offset: -80 })
```

## Edge case

- **`autoRaf: true` + RAF sendiri** = kecepatan dobel. Hapus salah satu; di React pakai `autoRaf: false`.
- **CSS `scroll-behavior: smooth`** bentrok dengan Lenis — matikan global.
- **Modal/drawer/tabel scroll sendiri** wajib `data-lenis-prevent`, kalau tidak rodanya menular ke halaman.
- **Anchor `#id`**: pakai `lenis.scrollTo()`, bukan `scrollIntoView()`.
- **iOS Safari**: `syncTouch` mati secara default; memaksanya memicu lompatan.
- **`position: fixed`** di dalam `data-lenis-prevent` tetap perlu `overscroll-behavior: contain`.
- **Ganti route (SPA)**: Lenis instance persisten; panggil `lenis.scrollTo(0, { immediate: true })`
  setelah navigasi, atau buat instance di layout root saja.
- **Reduced motion**: `smoothWheel: !matchMedia('(prefers-reduced-motion: reduce)').matches`.

## Guardrail

- Jangan memakai Lenis di halaman yang punya input form panjang — keyboard + scroll mulus saling ganggu.
- Jangan pasang dua ticker (Lenis + GSAP + Motion) tanpa menyatukan waktu; pilih satu.
- Jangan mengklaim "halus" tanpa mengukur `scrollY` bertahap di browser nyata.
- Hapus instance dengan `lenis.destroy()` saat unmount/cleanup.

## Kriteria selesai

- Satu sumber RAF terverifikasi (tidak ada animasi dobel di DevTools Performance).
- `scrollY` naik bertahap pada uji roda; `prefers-reduced-motion` terhormat.
- `scroll-behavior: smooth` dimatikan; `data-lenis-prevent` ada di kontainer scroll internal.
- Build lulus (`npm run build`) dan tidak ada error console.

## Sumber

- `https://raw.githubusercontent.com/darkroomengineering/lenis/main/packages/react/README.md` —
  `<ReactLenis root>`, `useLenis`, `import 'lenis/dist/lenis.css'`, contoh `autoRaf: false` dengan GSAP
  ticker dan Framer Motion `frame.update` (dibuka 2026-12-21).
- `https://github.com/darkroomengineering/lenis` — lisensi MIT, repositori utama (dibuka 2026-12-21).
- `https://lenis.dev/` — dokumentasi opsi instance (dibuka 2026-12-21).
