# Pelajaran baru dari uji render (VPS tanpa GPU)

## Pelajaran baru dari uji render (VPS tanpa GPU)

Semua ini hasil eksekusi nyata di VPS, bukan dari dokumentasi:

1. **CLI v0.10.23 lebih baru dari contoh di skill lama.** Perintah aktual yang lolos:
   `npx hyperframes lint .` lalu `npx hyperframes render -o out.mp4` (tanpa subcommand `--output` ganda).
   Beberapa dokumen baru memakai `npx hyperframes check --json` sebagai pemeriksa kontrak — keduanya ada.
2. **Jangan biarkan render mengunduh Chrome.** `doctor` melaporkan "Chrome Not downloaded yet: render
   downloads chrome-headless-shell first", tetapi render tetap bisa sukses memakai system Chrome:
   `HYPERFRAMES_BROWSER_PATH=/opt/google/chrome/chrome npx hyperframes render -o out.mp4`
   (juga set `PUPPETEER_EXECUTABLE_PATH` sebagai cadangan). Hasil: `out.mp4` 1280×720 h264, 60 frame, 2.0 s,
   render 5.4 s, mode `screenshot capture · software gpu`.
3. **Komposisi statis butuh `data-no-timeline`.** Tanpa itu `lint` memberi **error** `missing_timeline_registry`
   (dan warning `missing_data_no_timeline`) serta menambah poll 45 s tiap render. Tambahkan `data-no-timeline`
   pada elemen root `data-composition-id`.
4. **`data-duration`/`data-fps` eksplisit di root** menentukan panjang render; tanpa itu panjang diinferensi dan
   bisa meleset. Gerbang: `ffprobe` harus melaporkan `nb_frames == duration * fps` (±1).
5. **Warning `nested_structure_needs_subcomposition`**: elemen `class="clip"` yang memuat anak ber-timing harus
   dipindah ke sub-komposisi (`data-composition-src`).
6. **Verifikasi selalu**: selesai render jangan percaya log saja — jalankan `ffprobe` atas `out.mp4`.

