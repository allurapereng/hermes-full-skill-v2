# 12. Sumber upstream terverifikasi (12 REPO KILLER)

## 12. Sumber upstream terverifikasi (12 REPO KILLER)

Diverifikasi nyata 2026-12-08 (API GitHub + `git clone --depth 1`). Rincian penuh (stars, bahasa, isi, catatan mengutip)
ada di skill `threejs-web3d-arsenal`, berkas `sumber-repo.md`.

| repo | HTTP | bahasa | stars | lisensi | isi jalan? |
|---|---|---|---|---|---|
| majidmanzarpour/threejs-game-skills | 200 | Python* | 3.484 | MIT | scaffold Vite/TS (`three ^0.184`) → **butuh bundler** |
| wheresryan22/anatomy | 200 | JavaScript | 30.806 | MIT | `examples/ripple-tank.html` **satu berkas mandiri** (raw WebGL) → jalan dari `http.server` |
| viettranx/3dviz-pro-max | 200 | JavaScript | 1.681 | MIT | `examples/*/scene.js` `import 'three'` (0.180) → **butuh pnpm+vite** |

\* `language` dilaporkan API GitHub; isi nyata = skill Markdown + scaffold TypeScript.

Pelajaran baru dari uji render di VPS ini (tanpa GPU, SwiftShader) — semua terukur:
- `three.min.js` vendored yang beredar sebagai "r150" bisa **sebenarnya r160** (`THREE.REVISION`=160);
  r160 memakai `outputColorSpace` (bukan `outputEncoding` yang memicu warning "removed").
- Contoh repo ber-`import 'three'` **tidak** jalan dari `python -m http.server` (butuh bundler + `npm i three`);
  contoh **satu berkas mandiri** (anatomy) jalan langsung — pakai itu atau tulis halaman vendored sendiri.
- Shader isometrik berat = **2,5 fps** di SwiftShader; scene primitif + ACES = **32,7 fps**. Anggarkan, jangan janji 60 fps.
- Frame nyata: halaman three.min.js r160 → **18.728 warna unik**, 182.758 B, **0 pageerror** (1 warning deprecasi + 1 favicon 404).
- Verifikasi render tetap lewat CDP (`cdp_shot.py`), bukan `chrome --screenshot`.

