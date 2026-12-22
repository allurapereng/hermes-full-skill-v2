# 7b. Animasi & interaksi (Lenis/Rive) di halaman nyata

## 7b. Animasi & interaksi (Lenis/Rive) di halaman nyata

- **Hero beranimasi bukan alasan menaruh kanvas di atas teks pada mobile.** `order:-1` pada kartu hero mendorong CTA utama
  ke bawah lipatan (di 390×844 tombol tersisa 6 px dari tepi). Urutan yang benar: teks → CTA → baru kanvas; batasi kartu
  ≤ 360 px dan rasio ≥ 16:11. Uji juga di tinggi 640 px, bukan hanya 844.
- **Rive:** `rive.js` dari npm/CDN **bukan** modul ES — pakai `<script src>` global `rive.Rive`, jangan `import` (kalau
  diimpor, konsol berbunyi "does not provide an export named 'default'" dan kanvas kosong). Simpan `rive.js` + `rive.wasm`
  di domain sendiri, set `layout: new rive.Layout({fit: rive.Fit.Contain})`, panggil `resizeDrawingSurfaceToCanvas()` saat
  load, dan sediakan cabang `onLoadError` yang mengubah label status jadi "offline" — jangan biarkan hero diam tanpa penanda.
- **Karakter gelap di latar gelap butuh panggung, bukan sekadar border.** Siluet hitam di kartu #0d1219 hilang; yang
  terbaca cuma matanya. Beri lapisan radial terang (`.hero-art::before`, putih→biru tua→transparan, `filter:blur`,
  `pointer-events:none`) + `drop-shadow` ganda (glow + bayangan) supaya bentuk dan kontak kaki terbaca; turunkan
  gradien peredup bawah (`::after`) ke ≤ 25% tinggi kartu agar kaki tidak tenggelam.
- **Lenis:** `scroll-behavior:smooth` CSS harus dimatikan, `autoRaf:true` JANGAN digabung RAF sendiri, dan seluruh
  inisialisasi dilewati saat `prefers-reduced-motion: reduce`. Bukti inersia diukur, bukan diklaim: roda 800 px lalu
  sampling `scrollY` tiap 90 ms — harus naik bertahap (bukan melompat sekali).
- **Filter kartu yang memakai atribut `hidden` wajib memasangkan `[hidden]{display:none}`** kalau kartunya `display:flex`;
  tanpa itu filter tampak tidak bekerja walau logika JS benar.

