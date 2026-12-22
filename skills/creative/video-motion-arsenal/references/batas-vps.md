# Batas VPS & apa yang SUDAH / BELUM teruji

Lingkungan uji: VPS Linux tanpa GPU, 8 core AMD EPYC 9J45, RAM ~15.6 GB, disk 280 GB bebas,
Node v26.7.0 (`/root/.hermes/tools/node-26.7.0-linux-x64/bin`), npm 11.19.0, ffmpeg/ffprobe 4.4.2,
Chrome headless di `/opt/google/chrome/chrome`, python3 3.14.9.

## SUDAH teruji (angka nyata)

- `npm view hyperframes …` → version `0.10.23`, license `Apache-2.0`, bin `hyperframes`.
- `npm install hyperframes` di `/tmp/uji-video` → "added 76 packages in 3s".
- `npx hyperframes doctor` → seluruh required check lulus; **Chrome belum diunduh**, whisper-cpp/TTS/BGM opsional.
- `npx hyperframes lint .` → `0 errors, 0 warnings` (setelah memperbaiki komposisi statis).
- `HYPERFRAMES_BROWSER_PATH=/opt/google/chrome/chrome npx hyperframes render -o out.mp4` →
  `out.mp4` **9.6 KB**, 2.0 s, **5.4 s** waktu render, mode `screenshot capture · software gpu`.
- `ffprobe` → `codec_name=h264`, `width=1280`, `height=720`, `nb_frames=60`, `duration=2.000000`.
- OpenMontage: parse 13 `pipeline_defs/*.yaml` dengan pyyaml → 13 OK, 0 bad.
- OpenMontage: subset kontrak offline → **328 passed in 2.27s** (butuh `requests`, `websockets` di venv).

## BELUM teruji (jangan diklaim)

- **Render HyperFrames dengan animasi GSAP / timeline `window.__timelines`** — belum; contoh uji sengaja statis
  (`data-no-timeline`) tanpa CDN agar tidak menyentuh jaringan.
- **`remotion` runtime nyata** (`npx remotion render`) — repo `remotion-dev/skills` hanya markdown; runtime tidak
  diinstal/diuji. `npm view remotion version` = `4.0.549` hanya memverifikasi kesesuaian versi skill.
- **Pipeline OpenMontage end-to-end** (`make demo`, `render_demo.py`) — butuh provider API key & Remotion; TIDAK dijalankan.
- **Chrome headless via CDN/unduhan otomatis** (chrome-headless-shell 158.x) — dihindari; dipakai system Chrome.
- **`--docker`, `--quality high`, `--fps 60`, `aws-lambda`, `gcp-cloud-run`** HyperFrames — belum.
- **WebGL/shader transitions**, `hyperframes capture <url>`, transkripsi whisper-cpp — belum.
- 131 dari 141 skill `SKILL.md` OpenMontage tidak dibaca satu per satu; hanya struktur + INDEX + 1 skill contoh.

## Praktik aman di VPS ini

- Selalu install CLI repo ke scratch (`/tmp/uji-video`), jangan `-g` global, agar tidak mengacaukan `PATH`.
- Python repo: venv terpisah (`/tmp/om-venv`), `pip install` daftar minimal, jangan sentuh `/root/makefun`,
  `/tmp/soccer2`, `/root/hermes3d`.
- Set `HYPERFRAMES_BROWSER_PATH=/opt/google/chrome/chrome` agar render tak mengunduh Chrome dan tak menggantung.
- Render bersifat satu-shot dan keluar sendiri; `preview` (server port 3002) yang harus dimatikan manual.
