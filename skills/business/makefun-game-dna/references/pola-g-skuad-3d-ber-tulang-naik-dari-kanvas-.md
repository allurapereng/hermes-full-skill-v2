## Pola G — SKUAD 3D BER-TULANG (naik dari kanvas 2D)

Kalau operator menyebut karya "kuno" dan minta pemain/penonton "lebih real", ganti renderer ke three.js
ESM + model GLB ber-tulang. Resep terukur ada di `references/3d-squad-pipeline.md` (import map lokal,
`GLTFLoader` + `SkeletonUtils.clone`, `AnimationMixer` Idle/Run dengan `crossFadeFrom`, kit diwarnai per
pemain, penonton InstancedMesh). Kalau operator menyebut "kuno" dan minta animasi orang main bola beneran,
JANGAN menjawab dengan model prosedural baru (kapsul + sendi) — dia sudah menolak bentuk itu; langsung ke GLB.

Dua gerbang yang wajib lulus SEBELUM kirim hasil ke chat:

1. **Halaman benar-benar memuat skuad.** `--dump-dom` lalu cari `SQUAD FAILED TO LOAD` / `LOADING SQUAD`.
   Kalau muncul, game hanya menggambar lapangan kosong dan jam berhenti 00:00 — bukan "hampir jadi".
2. **Ukuran PNG ≤ 262144 B.** Chrome 1280×720 menghasilkan ±510 KB; quantize PIL (`colors=256`,
   MEDIANCUT, FLOYDSTEINBERG) menurunkannya ke ±110 KB tanpa merusak keterbacaan HUD.

