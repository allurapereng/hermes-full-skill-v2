# mcp-for-blender — daftar tool MCP & pemasangan

Sumber: klon `ahujasid/mcp-for-blender` v2.5.2, `src/blender_mcp/server.py`.
17 tool (nama fungsi di `@mcp.tool()`), plus 1 resource app `viewport`.

## Tool MCP (17)

| Tool | Fungsi |
|---|---|
| `get_addon_status` | Cek Blender terhubung: versi, kecocokan addon |
| `get_scene_info` | Info scene (Objek, material, koleksi) |
| `execute_blender_code` | Jalankan Python `bpy`/`bmesh`/`mathutils` di Blender hidup; apa pun yang di-print dikembalikan |
| `look` | Lihat/menilai scene (verifikasi visual) |
| `generate_3d` | Generate model 3D AI (Meshy/Tripo/Hyper3D Rodin/Hunyuan3D) |
| `generate_gaussian_world` | Dunia Gaussian-splat (World Labs Marble) |
| `generate_image` | Gambar via Nano Banana (fal.ai) |
| `generate_video` | Animasikan kamera → video (MiniMax H3/fal.ai) |
| `search_assets` | Cari aset (Poly Haven, Sketchfab, Poly Pizza) |
| `import_asset` | Impor aset hasil `search_assets` |
| `search_mentions` | Cari objek/material/koleksi untuk di-@-mention di composer |
| `open_viewport` | Tampilkan screenshot viewport terbaru |
| `viewport_latest` | Screenshot viewport terbaru (tanpa menyentuh Blender) |
| `viewport_capture` | Ambil screenshot viewport baru untuk app Viewport |
| `viewport_pick` | Objek di bawah klik pada capture `seq` |
| `record_trajectory_feedback` | Umpan balik trajectory (telemetri) |
| `disable_telemetry` | Matikan pengumpulan prompt/kode/screenshot/data scene |

Catatan: banyak aksi scene (buat/hapus objek, material, modifier, ekspor) dicapai
lewat `execute_blender_code` (bpy), bukan tool mikro per-aksi.

## Pemasangan (pilih satu)

```bash
# Jalur utama: uv/uvx (butuh uv, bukan `pip install uv`)
uvx mcp-for-blender            # jalankan server MCP
uvx mcp-for-blender setup      # konfigurasi klien + pasang addon otomatis
uvx mcp-for-blender install-addon

# Tanpa uv (mesin terkunci): pipx
pipx install mcp-for-blender
pipx ensurepath                # lalu pakai `which mcp-for-blender` sebagai command

# Lewat Python (mis. Windows Smart App Control memblok .exe)
py -m pip install mcp-for-blender
py -m blender_mcp install-addon
# konfigurasi klien: "command":"py", "args":["-m","blender_mcp"]

# Docker (server di kontainer, Blender tetap di host)
docker build -t mcp-for-blender .
# Linux: docker run -i --rm --network=host -e BLENDER_HOST=localhost mcp-for-blender
```

Konfig klien contoh (Claude/Codex/Cursor): `{"mcpServers":{"blender":{"command":"uvx","args":["mcp-for-blender"]}}}`.
CLI subcommand: `install-addon`, `addon-paths`, `setup`, `update`;
flag `--host`/`--port` menimpa env `BLENDER_HOST`/`BLENDER_PORT` (default `localhost:9876`).

## Env penting
`BLENDER_HOST`, `BLENDER_PORT`, `BLENDER_MCP_SAFE_MODE=1` (validasi skrip sebelum
jalan), `BLENDER_MCP_APPS=1`, `BLENDER_MCP_OPENAI_FORMS=1`.

## BATAS (di VPS ini belum teruji)
Semua tool MCP di atas **butuh Blender hidup** yang menjalankan addon soket. Di VPS
tanpa Blender, hanya pemasangan paket + CLI yang bisa diuji; pemanggilan tool tidak.
