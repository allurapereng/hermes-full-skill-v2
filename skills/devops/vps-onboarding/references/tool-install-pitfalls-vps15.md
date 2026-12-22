# Tool Install Pitfalls — Real Tested di VPS 15GB

Dari sesi install 9 repo GitHub (Sept 2026), berikut catatan pitfall real:

## 1. Browser-use (browser-use/browser-use)

```bash
# ❌ pip install browser-use          — GAGAL (bukan PyPI package)
# ❌ pip install git+...              — GAGAL (bubus dependency gak ada)
# ✅ python3.11 -m pip install git+... --no-deps   — BERHASIL
# ✅ python3.11 -m playwright install chromium      — BERHASIL
```

**Pitfall:**
- Butuh Python ≥3.11 (`pip` default di Ubuntu = Python 3.10)
- Dependency `bubus==1.5.6` gak ada di PyPI — pake `--no-deps`
- Playwright chromium ~114MB, pastiin disk cukup
- Camoufox cache di `/root/.cache/camoufox` bisa 1.3GB — aman dihapus tiap kali

## 2. Vibe-Trading (HKUDS/Vibe-Trading)

```bash
# ❌ pip install vibe-trading    — GAGAL (bukan PyPI)
# ✅ pip install git+https://github.com/HKUDS/Vibe-Trading.git  — BERHASIL
```
Repo cuma berisi 1 file Python — lightweight.

## 3. Camofox-browser (jo-inc/camofox-browser)

```bash
cd /root && npm install camofox-browser  # BERHASIL — 162 packages, ~2 menit
```
**Pitfall:** Install agak lama (~2 menit) karena download chromium binary.

## 4. Codegraph (colbymchenry/codegraph)

```bash
# Download dari GitHub releases
curl -sL "https://github.com/colbymchenry/codegraph/releases/download/v1.6.0/codegraph-linux-x64.tar.gz"
tar xzf codegraph.tar.gz
cp -r codegraph-linux-x64 /opt/codegraph
ln -sf /opt/codegraph/bin/codegraph /usr/local/bin/codegraph

# Init + index
codegraph init /root -f -y   # 4.764 files, ~42 detik

# MCP config di config.yaml:
# mcp_servers:
#   codegraph:
#     command: /usr/local/bin/codegraph
#     args: [mcp]
```
**Pitfall:** Binary ~123MB di `/opt/codegraph/`. Index pertama ~42 detik.

## 5. Dify (langgenius/dify) — DOCKER GAGAL di 15GB

```bash
# ❌ docker compose up -d    — GAGAL (30+ image, ~5GB, disk penuh)
# ✅ Clone source code       — ~500MB, lebih ringan
```

Docker-compose.yaml bawaan punya 30+ image — butuh VPS minimal 25GB.
Solusi: install dari source code atau pilih container manual (API + Web + Postgres + Redis aja).

## 6. Disk Budget untuk 15GB VPS

Setelah install SEMUA tools:
| Item | Size |
|:-----|:----:|
| Codegraph binary | 123MB |
| Camofox npm | 200MB |
| Browser-use + Playwright | 200MB |
| Vibe-Trading | <5MB |
| npm cache | ~100MB |
| Camoufox browser cache | ~1.3GB (variable) |
| Playwright chromium | 114MB |
| **Total tools (clean)** | **~750MB** |
| **Total + cache** | **~2.2GB** |