# Sumber repo 3D WEB terverifikasi (12 REPO KILLER — bagian 3D WEB)

Diverifikasi nyata lewat `curl -s https://api.github.com/repos/<owner>/<repo>` dan `git clone --depth 1`,
2026-12-08 di VPS ini. **Tidak ada yang dikarang**: yang 404 ditulis 404, angka diambil apa adanya.

## Ringkasan

| # | repo | HTTP | bahasa | stars | lisensi | pushed_at | isi nyata (clone) |
|---|---|---|---|---|---|---|---|
| 1 | majidmanzarpour/threejs-game-skills | 200 | Python* | 3.484 | MIT | 2026-11-27 | 1,9 MB, 100 berkas, **10 skill** |
| 2 | wheresryan22/anatomy | 200 | JavaScript | 30.806 | MIT | 2026-10-18 | 40 MB, 173 berkas, **9 contoh** |
| 3 | viettranx/3dviz-pro-max | 200 | JavaScript | 1.681 | MIT | 2026-09-11 | 159 MB, 2.112 berkas |

\* `language: Python` dilaporkan API GitHub untuk threejs-game-skills (repo gerbang-agen berbasis
skrip); Isi sebenarnya mayoritas Markdown skill + scaffold TypeScript.

## 1. majidmanzarpour/threejs-game-skills (MIT, 3.484★)

- **Apa itu**: pack 10 skill agen untuk game three.js yang bisa dimainkan + verifikasi (skor gerbang).
  Berkas khas agen-skill (SKILL.md, references, scripts) + scaffold Vite/TS + kit VFX TypeScript.
- **Struktur**: `skills/threejs-game-director` (router/entrypoint) + 9 sibling:
  `threejs-gameplay-systems`, `threejs-aaa-graphics-builder`, `threejs-aaa-vfx-builder`,
  `threejs-game-ui-designer`, `threejs-debug-profiler`, `threejs-qa-release`,
  `threejs-3d-generator`, `threejs-image-generator`, `threejs-audio-generator`.
- **Contoh jalan**: scaffold di `skills/threejs-gameplay-systems/assets/threejs-vite-game/` (`index.html` +
  `package.json`, `three ^0.184.0`, `vite ^8.0.13`). **Butuh bundler** (`import ... from 'three'`),
  jadi tidak langsung jalan dari `http.server`.
- **Pelajaran yang diambil**: pola *director* (muat skill spesialis bertahap, jangan dump semuanya);
  verifikasi end-to-end (Playwright smoke + visual-regression + bot playtest); determinisme + test hook.
- **0 `.glb`** — aset 3D digenerate, bukan dibundel.

## 2. wheresryan22/anatomy (MIT, 30.806★)

- **Apa itu**: satu skill agen untuk membuat **figur isometrik** benda/sistem nyata yang detail
  (machine, sistem kompleks) — SVG + opsional shader WebGL 3D. "Menjelaskan ide dengan membangunnya
  sebagai objek nyata."
- **Struktur**: `SKILL.md` di root (33 KB) + `references/` (3d, webgl, verify, motion, kit, craft,
  print, publish, react, walkthrough) + `scripts/` (`capture.mjs`, `drive.mjs`) + 9 contoh di `examples/`
  (ripple-tank, raptor-engine, turning-dial, arcade-cabinet, desk-computer, push-button, dial-indicator,
  spot-plate, test-rig), masing-masing punya versi dark & `-light` + `build.mjs`.
- **Contoh jalan**: `examples/ripple-tank/ripple-tank.html` **satu berkas mandiri** (505.498 B, dua
  `<script type="module">` inline, **tanpa src eksternal/CDN**) memakai `getContext("webgl")` mentah +
  `gl_FragColor` (bukan three.js). → **jalan langsung** lewat `python3 -m http.server`.
- **0 `package.json`** (klaim "dependencies: 0", Node ≥ 20.10).
- **Pelajaran yang diambil**: stack tiga-lapis (SVG-belakang / kanvas shader / SVG-depan) supaya efek
  WebGL "duduk" di perspektif yang sama; shader hanya untuk cahaya/air/asap, bukan benda solid;
  tangkap lewat `capture.mjs`/`drive.mjs` yang menyalakan SwiftShader (`--enable-unsafe-swiftshader
  --ignore-gpu-blocklist`) dan **selalu baca PNG hasilnya**.

## 3. viettranx/3dviz-pro-max (MIT, 1.681★)

- **Apa itu**: skill agen untuk visualisasi 3D kreatif (three.js/Blender): 223 resep, 440 catatan
  pengetahuan, kit & study. Plugin Claude Code + Codex.
- **Struktur**: `skills/3dviz-pro-max/` (SKILL.md, references, scripts, `data/recipes`,
  `data/knowledge`, `templates/kits` 4 `*.glb`); `examples/` 38 study (masing-masing `index.html` +
  `scene.js`); `site/` (React/Vite); `evidence/`.
- **Angka diukur (2026-12-08)**: recipes JSON **223**, knowledge JSON **440**, direktori `templates/kits`
  **17**, study (`examples/*/index.html`) **38** — bandingkan klaim README (223 resep, 440 catatan,
  22 kit, 37 study): resep & catatan cocok, kit/study berbeda hitungan (tulis angka terukur, bukan klaim).
- **Contoh jalan**: `examples/*/scene.js` `import ... from 'three'` (`three 0.180.0`, `vite 7.1.5`,
  `pnpm@10.30.1`) → **butuh `pnpm i` + vite**, tidak jalan dari `http.server` tanpa bundler.
- **Pelajaran yang diambil**: katalog resep/knowledge + routing (cari record → resolve → design-context);
  "recipes, numerical defaults and look profiles are candidates to adapt, not instructions to copy";
  handoff Blender→three.js; anggaran berkas (`site/scripts/check-budgets.mjs`).

## Catatan mengutip (wajib)

- Selalu **sematan kanonik + commit** bila memakai potongan kode (bukan hanya nama repo).
- Contoh `import 'three'` **tidak** jalan tanpa bundler; jangan klaim "sudah dicoba" bila hanya membaca.
- `pushed_at` memberi tahu kesegaran; ketiganya rilis 2026 dan MIT (lihat `lisensi.md`).
