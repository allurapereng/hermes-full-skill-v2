---
name: blender-otomasi
description: "Use when automating Blender 3D through MCP."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Blender Otomasi (MCP-driven; VPS tanpa Blender)

Otomasi pembuatan/editing aset 3D, scene, material, dan render Blender lewat agen
yang menggerakkan MCP (Model Context Protocol). Di VPS tanpa GPU/GUI, **jangan
pasang Blender** — verifikasi dulu, lalu kerjakan yang bisa headless + delegasikan
yang butuh Blender hidup.

## Pemicu

- Pengguna menyebut "Blender MCP", "blender-skills", "dream-loop", atau minta Blender dikendalikan agen.
- Ada tugas 3D: bikin/ubah objek, scene, material, kamera, render, ekspor GLB/FBX, budget polycount.
- VPS tanpa GPU/GUI butuh jalur headless, atau need menilai repo/skill AI yang men-drive Blender.

**Bukan untuk:** ilustrasi/gambar 2D (`illustration-arsenal`, `wiro-seedream`); retouch foto (`photo-edit-toolkit`); membangun game tanpa pipeline 3D (`solo-game-dev-studio`).

## When to Use — kapan pakai

- Ada tugas 3D: bikin/ubah objek, scene, material, kamera, render, ekspor GLB/FBX.
- User menyebut "Blender MCP", "blender-skills", "dream-loop", atau minta aset
  game-ready (hero prop, environment kit, karakter).
- Perlu menilai/menulis skill AI yang men-drive Blender, bukan menekan tombol UI.


## Repo acuan (terverifikasi 2026-12-08, lihat `references/sumber-repo.md`)

| Repo | Bahasa | Lisensi | Isi penting |
|---|---|---|---|
| ahujasid/mcp-for-blender | Python | GPL-3.0 | Server MCP + addon Blender; 17 tool MCP |
| arjun988/blender-skills | TypeScript | MIT | 94 skill SKILL.md (kurir: blender-director) |
| achimala/dream-loop | JavaScript | MIT | 1 skill loop target-image → screenshot → kritik |

## Prosedur

1. **Verifikasi dulu, jangan asumsi.** `curl -s https://api.github.com/repos/<owner>/<repo>`
   → cetak `full_name, language, license.spdx_id, pushed_at, default_branch`.
   404 = tulis apa adanya; **dilarang mengarang**.
2. **Klon dangkal & ukur.** `git clone --depth 1 <url> /root/repo-killer/<nama>`;
   `du -sh <nama>`; `find <nama> -type f -not -path '*/.git/*' | wc -l`.
3. **Baca README + `SKILL.md`/`SKILLS_GUIDE.md`.** Untuk mcp-for-blender, catat
   nama tool MCP (17 di v2.5.2) dan cara instal (uvx / `pipx install mcp-for-blender`).
4. **Uji yang bisa headless (tanpa Blender).** Di venv `/tmp`: `pip install <pkt>`,
   lalu `python -c 'import <mod>'` dan `<bin> --help`. Kalau butuh Blender hidup
   (koneksi soket), tulis **BATAS** dengan jelas, jangan klaim lolos.
5. **Kalau repo memuat `SKILL.md`**, baca dan **kutip verbatim** aturan terpentingnya
   ke `references/` (jangan parafrase lalu klaim sebagai kutipan).
6. **Tulis skill Hermes** ini + references; selesaikan dengan gerbang mutu di bawah.
7. **Verifikasi frontmatter**: `python3 -c "import yaml;d=yaml.safe_load(open(...).read().split('---')[1]);print(d['name'],len(d['description']))"`.

## Gerbang mutu (sebelum bilang "jadi")

- **Objek & penamaan scene**: koleksi pakai `COL_`, mesh `SM_`, material `MAT_`,
  kamera `CAM_`, lampu `LGT_`, armature `ARM_`, kolisi `UCX_`. Cek jumlah objek
  lewat `get_scene_info`.
- **Polycount** (tris, dari `polycount-budgets.md`): hero prop 15k–50k, standard
  5k–15k, background 500–5k, small 100–500; karakter hero 50k–100k, NPC 20k–40k;
  modular wall 200–800, tile 100–400; style lowpoly −50–90%, horror −30–50%.
  Melebihi budget → hapus backface/interior, bake normal, buat LOD (LOD0 100%,
  LOD1 50%, LOD2 25%, LOD3 10%).
- **Ukuran GLB**: aset web/engine target **< 5–15 MB**; jalankan
  `gltf-transform optimize ... --compress draco --texture-compress webp`, cek
  dengan `gltf-transform inspect`. Jangan kirim GLB mentah hasil image-to-3D
  (Tripo/Trellis auto bisa sangat padat).
- **Waktu render**: EEVEE viewport < 1–2 s/frame untuk preview; Cycles untuk
  final (batasi samples + resolusi). Catat waktu render; render "tak selesai"
  ≠ lolos.
- **Ekspor**: validasi transform (scale 1, rotasi 0), pivot benar, nama sesuai
  pipeline engine, baru ekspor (lihat `validation-checklist.md`).

## Pitfall (GEJALA → OBAT)

- **GEJALA** klien MCP gagal start: `spawn uvx ENOENT`. **OBAT** klien GUI tak
  mewarisi PATH terminal → pakai path absolut `which uvx` sebagai `command`, atau
  `pipx install mcp-for-blender` dan pakai path hasilnya.
- **GEJALA** server MCP jalan tapi Blender tak menjawab. **OBAT** default
  `BLENDER_HOST=localhost` `BLENDER_PORT=9876`; di Windows/macOS/Docker Desktop
  set `BLENDER_HOST`, di Docker Linux pakai `--network=host -e BLENDER_HOST=localhost`;
  jalankan **hanya satu** instance server.
- **GEJALA** `uvx` pilih Python bentrok (conda/pyenv), instal gagal. **OBAT** pin
  `"args":["--python","3.11","mcp-for-blender"]` + `UV_PYTHON_PREFERENCE=only-managed`;
  kalau cache rewel: `uv cache clean mcp-for-blender && uvx --refresh mcp-for-blender`.
- **GEJALA** VPS tanpa GPU/GUI: mencoba pasang Blender gagal (butuh EGL/GUI).
  **OBAT** jangan pasang; pakai jalur headless: image-to-3D API (fal/Tripo/Trellis)
  untuk mesh, API gambar (Wiro/Leonardo/Nano Banana) untuk tekstur, dan
  `gltf-transform`/`gltfpack` untuk optimasi GLB tanpa Blender.
- **GEJALA** aset image-to-3D masuk dengan orientasi/skala salah. **OBAT** cek &
  perbaiki orientasi/scale sebelum integrasi ke scene (dream-loop memperingatkan ini).
- **GEJALA** GLB besar/lambat di web. **OBAT** `gltf-transform optimize` + texture
  webp + draco; ukur ulang dengan `inspect`.

## Perintah teruji (VPS, tanpa Blender)

```bash
# 1. Pasang server MCP di venv terisolasi
python3 -m venv /tmp/venv-bl && /tmp/venv-bl/bin/pip install mcp-for-blender

# 2. Cek import paket (tanpa perlu Blender)
/tmp/venv-bl/bin/python -c "import blender_mcp; print(blender_mcp.__version__)"   # -> 2.5.2

# 3. Lihat perintah CLI (install-addon, addon-paths, setup, update)
/tmp/venv-bl/bin/mcp-for-blender --help

# 4. Optimasi GLB tanpa Blender (teruji --help -> gltf-transform 4.5.1)
npx -y @gltf-transform/cli --help
#    inspect/optimize: npx -y @gltf-transform/cli inspect model.glb

# 5. Verifikasi frontmatter skill ini
python3 -c "import yaml;d=yaml.safe_load(open('/root/.hermes/skills/creative/blender-otomasi/SKILL.md').read().split('---')[1]);print(d['name'],len(d['description']))"
```

Referensi: `references/sumber-repo.md`, `references/mcp-for-blender-alat.md`,
`references/batas-vps.md`.

## Alur kerja

1. Verifikasi repo acuan lewat GitHub API (`full_name`, `language`, `license`, `pushed_at`); 404 ditulis apa adanya.
2. Klon dangkal, ukur ukuran dan jumlah berkas; baca README + `SKILL.md`.
3. Uji yang bisa headless (venv + import + `--help`); tulis **BATAS** bila butuh Blender hidup.
4. Pilih jalur: MCP live (Blender menyala, soket 9876) atau pipeline API (image-to-3D -> `gltf-transform`) di VPS.
5. Kunci penamaan `SM_`/`MAT_`/`CAM_` dan budget polycount sebelum produksi.
6. Optimasi GLB, validasi transform/pivot, baru ekspor ke engine.
7. Periksa `inspect`, ukuran berkas, waktu render, dan jumlah objek nyata sebelum menyebut selesai.

## Perintah nyata

```bash
python3 -m venv /tmp/venv-bl && /tmp/venv-bl/bin/pip install mcp-for-blender
/tmp/venv-bl/bin/python -c "import blender_mcp; print(blender_mcp.__version__)"
/tmp/venv-bl/bin/mcp-for-blender --help
curl -s https://api.github.com/repos/ahujasid/blender-mcp | jq '{full_name,language,license:.license.spdx_id,pushed_at}'
npx -y @gltf-transform/cli inspect model.glb
npx -y @gltf-transform/cli optimize in.glb out.glb --compress draco --texture-compress webp
python3 -c "import yaml;d=yaml.safe_load(open('/root/.hermes/skills/creative/blender-otomasi/SKILL.md').read().split('---')[1]);print(d['name'],len(d['description']))"
```

## Jebakan

Daftar lengkap ada di bagian Pitfall di atas; yang paling sering kena:

- Klien MCP `spawn uvx ENOENT`: GUI tak mewarisi PATH terminal, pakai path absolut `which uvx` atau `pipx install mcp-for-blender`.
- Server jalan tapi Blender tak menjawab: cek `BLENDER_HOST`/`BLENDER_PORT=9876`; di Docker Linux pakai `--network=host`; hanya satu instance server.
- `uvx` memilih Python bentrok (conda/pyenv): pin `--python 3.11` + `UV_PYTHON_PREFERENCE=only-managed`; cache rewel -> `uv cache clean mcp-for-blender && uvx --refresh mcp-for-blender`.
- VPS tanpa GPU: jangan pasang Blender (butuh EGL/GUI); pakai image-to-3D API + `gltf-transform`/`gltfpack`.
- Aset image-to-3D masuk dengan orientasi/skala salah: perbaiki sebelum digabung ke scene.
- GLB >5-15 MB lambat di web: optimize + webp + draco, ukur ulang dengan `inspect`.

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/ahujasid/blender-mcp — server MCP + addon Blender (nama baru `mcp-for-blender`)
- https://github.com/arjun988/blender-skills — 94 SKILL.md, orkestrator `blender-director`, budget polycount
- https://github.com/achimala/dream-loop — loop target-image -> screenshot -> kritik
- https://docs.blender.org/api/current/ — API Python Blender untuk addon/otomasi headless
