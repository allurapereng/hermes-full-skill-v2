---
name: sega
description: 'Use when a game HUD or menu needs arcade punch.'
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [design, sega, arcade, game-ui, hud, pixel]
triggers: ["HUD game arcade", "menu game retro", "tombol punchy", "UI Dreamcast"]
dependencies: []
metadata:
  hermes:
    category: design
---

# Sega — arcade yang memukul, HUD yang tidak mengganggu

Sega adalah antarmuka game dengan biru elektrik, kuning agresif, huruf piksel, dan tombol yang
terasa seperti tuas mesin arcade. Di HUD, pemain bukan penonton: mereka sedang bermain. Setiap elemen
harus bisa dibaca dalam sekali lirik dan tidak pernah menutupi aksi.

## When to use

- Menu game, HUD, layar hasil, atau antarmuka arcade yang dipakai dengan controller.
- Brief menyebut "Sega", "arcade", "Dreamcast", "game UI", "HUD", atau "tombol punchy".
- Ada resolusi target (mis. 1280x800 atau 1920x1080) dan jarak tonton yang diketahui.

Bukan untuk: aplikasi produktivitas atau web publik (`clean`, `professional`); situs brand yang
  memakai pixel hanya sebagai hiasan (`pacman` untuk halaman, bukan HUD); game dengan UI minimalis
  diegetik yang tidak butuh panel (`sega` jangan dipakai untuk semua game).

## Aturan inti (ambang, bukan selera)

1. **HUD = hanya yang dibutuhkan sekarang**: 3-5 elemen; buang yang tidak memengaruhi keputusan dalam
   beberapa detik. Progres/stok bisa muncul saat berubah atau di layar pause.
2. **Tempat tetap**: health kiri-bawah, minimap kanan-atas, objective kiri-atas, prompt bawah-tengah;
   kelompokkan ke sudut, dalam safe area 5%.
3. **Ukuran minimum**: pada 1280x800 karakter terkecil >= 9px (disarankan 12); pada 1920x1080
   minimal ~14px, disarankan 18px. Jangan ada teks HUD di bawah 12px di 1080p.
4. **VT323 untuk angka/label pendek** pada >= 18px; menu dan teks panjang memakai sans/mono yang
   lebih tenang. VT323 tipis dan tinggi; jangan memakainya untuk paragraf.
5. **Tombol punchy**: border 4px tinta, radius 0, bayangan `6px 6px 0` tinta; active `translate(4px, 4px)`
   dan bayangan 0; focus 3px kuning `#FFDA14` offset 3px. Tinggi target sentuh >= 44px.
6. **Warna**: biru `#4502FF` untuk bidang (putih di atasnya 7.8:1), kuning `#FFDA14` untuk aksen
   (di atas biru 5.65:1; hitam di atas kuning ~15:1). Jangan mengandalkan warna saja: tambahkan ikon,
   pola, atau label.
7. **Gerak**: animasi perubahan 120-160ms; flash hit maksimal 2 frame; tidak ada pulse idle; tidak
   ada lebih dari 3 kilatan per detik.
8. **Controller dan sentuh**: urutan fokus jelas, prompt tombol di dekat aksi, tanpa hover-only;
   semua kontrol bisa dijangkau dengan D-pad/stick.

## Langkah kerja

1. Daftar semua info yang bisa diketahui pemain, lalu buang yang tidak dipakai dalam beberapa detik.
2. Tetapkan resolusi target dan safe area 5%; gambar sudut untuk health, minimap, objective, prompt.
3. Pilih skala tipe: VT323 untuk angka HUD >= 18px; sans/mono untuk menu; uji di layar terkecil.
4. Bangun kit tombol: normal, hover, active, focus, disabled; pastikan bentuk dan bayangan konsisten.
5. Tambahkan umpan balik kena/tembak dengan flash 2 frame dan suara; batasi durasi.
6. Uji dengan controller: navigasi menu, kembali, fokus awal, dan tidak ada elemen yang tertutup HUD.
7. Uji 1280x800 dan 1920x1080, 21:9, kontras, buta warna, dan `prefers-reduced-motion`.

## Contoh

```css
:root {
  --blue: #4502ff;
  --yellow: #ffda14;
  --ink: #0b0b12;
  --paper: #ffffff;
  --vt: "VT323", monospace;
  --ui: "JetBrains Mono", ui-monospace, monospace;
}
.hud { position: fixed; inset: 5%; display: grid;
       grid-template: "objective . minimap" auto "health . ." 1fr "prompt prompt prompt" auto / 1fr 1fr 1fr;
       pointer-events: none; }
.hud__health { grid-area: health; font: 400 28px/1 var(--vt); color: var(--paper); }
.hud__minimap { grid-area: minimap; justify-self: end; }
.hud__prompt { grid-area: prompt; justify-self: center; font: 700 18px/1 var(--ui); background: var(--ink); color: var(--yellow); padding: 10px 16px; }
.btn {
  font: 400 20px/1 var(--vt); color: var(--paper); background: var(--blue);
  border: 4px solid var(--ink); border-radius: 0; box-shadow: 6px 6px 0 var(--ink);
  min-height: 48px; padding: 12px 20px;
}
.btn:active { transform: translate(4px, 4px); box-shadow: 0 0 0 var(--ink); }
.btn:focus-visible { outline: 3px solid var(--yellow); outline-offset: 3px; }
@media (prefers-reduced-motion: reduce) { .btn, .hud { transition: none; animation: none; } }
```

## Edge cases

- **VT323 terlalu kecil**: di 14px garisnya hilang; naikkan ke 18-20px atau ganti font HUD.
- **HUD menutupi subtitle**: beri zona subtitle terpisah (bawah-tengah) dan geser prompt atau
  health; jangan menumpuk.
- **21:9**: jangkar grup ke sudut dan biarkan tengah kosong; jangan merentangkan bar health.
- **Layar 1280x800**: batas 9px adalah lantai, bukan target; desain untuk 12-14px.
- **Buta warna**: health rendah jangan hanya merah; tambahkan kedip pola/ikon dan angka.
- **Flash berlebihan**: hit flash 2 frame, bukan seluruh layar; hindari kilatan > 3/detik.
- **Lokalisasi**: teks Jerman/Indonesia lebih panjang; beri ruang dan ellipsis, jangan mengecilkan font.
- **Controller hilang**: tampilkan prompt untuk keyboard/touch secara dinamis, bukan HUD ganda.

## Guardrail

- Jangan menampilkan lebih dari 5 elemen HUD; kalau ragu, buang.
- Jangan memakai warna sebagai satu-satunya pembeda status.
- Jangan membuat elemen HUD berdenyut atau berkedip terus-menerus.
- Jangan memakai VT323 untuk kalimat panjang atau teks di bawah 16px.
- Jangan menaruh HUD di luar safe area atau menutupi area aksi/subtitle.

## Kriteria selesai

- [ ] HUD <= 5 elemen, masing-masing punya tempat tetap di sudut dan safe area 5%.
- [ ] Teks HUD >= 14px di 1080p (disarankan 18) dan >= 12px di 1280x800.
- [ ] Semua status punya ikon/teks selain warna; kontras >= 4.5:1.
- [ ] Tombol punya active, focus 3px kuning, dan target >= 44px.
- [ ] Navigasi controller mencapai semua menu; tidak ada hover-only; prompt tombol sesuai perangkat.
- [ ] Animasi 120-160ms, flash maksimal 2 frame, tidak ada loop idle.
- [ ] Uji 1280x800, 1920x1080, 21:9; HUD tidak menutupi subtitle atau fokus.

## Sumber

Dibuka 21 Des 2026 (query: "Sega arcade UI design", "retro game UI pixel typography buttons", "arcade game HUD design best practices"):

- Game HUD design: rules for a HUD players can read — HUD hanya info yang dibutuhkan sekarang, tempat
  tetap di sudut, lantai 9px pada 1280x800 (12px lebih baik), ~14px minimum dan 18px disarankan pada
  1080p, jangan color-only, animasi perubahan bukan idle: https://envyui.com/blog/game-hud-design
- Game UI Design: A Practical Guide — HUD bersaing dengan gerak dan efek; pertimbangkan controller,
  touch, mouse, safe zone TV, dan resolusi: https://madegooddesigns.com/game-ui-design
- Designing For TV: Principles, Patterns And Practical Guidance (Part 2) — margin 5% dan fokus remote
  untuk layar yang ditonton dari jauh: https://www.smashingmagazine.com/2025/09/designing-tv-principles-patterns-practical-guidance/
