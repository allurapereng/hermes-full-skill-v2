# Sumber Repo — verifikasi nyata (2026-12-08)

Semua data dari `curl -s https://api.github.com/repos/<owner>/<repo>`, klon
`git clone --depth 1`, dan pengukuran lokal. Tidak ada yang dikarang.

## 1. ahujasid/mcp-for-blender  (nama lama: ahujasid/blender-mcp)
- Nama lengkap: `ahujasid/mcp-for-blender`
- Deskripsi: "Community plugin to control Blender 3D with any LLM of your choice. Not affiliated with the official Blender Foundation."
- Bahasa: **Python** · Lisensi: **GPL-3.0** (pyproject: `GPL-3.0-or-later`; ada juga LICENSE-MIT)
- Stars: 37823 · `pushed_at`: 2026-12-08T05:45:54Z · `default_branch`: `main`
- Paket PyPI: `mcp-for-blender` (dulu `blender-mcp`); versi di klon: **2.5.2**
- Ukuran klon: **5.2M** · berkas (tanpa .git): **98**
- Komponen: `addon.py` (addon Blender, 385 KB), `src/blender_mcp/server.py` (server MCP)
- Instal: `uvx mcp-for-blender` / `pipx install mcp-for-blender` / `python -m blender_mcp`
- Uji headless di VPS: `pip install` OK, `import blender_mcp` OK (2.5.2), `--help` OK.
  Tool MCP butuh Blender hidup → lihat `mcp-for-blender-alat.md`.

## 2. arjun988/blender-skills
- Deskripsi: "94 specialist Blender skills for Cursor, Claude Code, Kiro & Codex -> MCP-powered production pipeline from blockout to engine export."
- Bahasa: **TypeScript** · Lisensi: **MIT**
- Stars: 6316 · `pushed_at`: 2026-11-06T08:42:41Z · `default_branch`: `main`
- Ukuran klon: **5.8M** · berkas (tanpa .git): **579**
- Berisi **94 skill** (SKILL.md) — cermin di `.claude/skills/` dan `.cursor/skills/`
  (95 entri per sisi = 94 skill + folder `references/`; nama unik = 94/95).
- Orkestrator: **blender-director** (routing produksi). Kategori: modeling, production,
  technical, pipeline (export/QA), art styles, horror packs, worlds/moods, genre.
- Shared refs: `asset-pipeline.md`, `mcp-integration.md`, `naming-conventions.md`,
  `validation-checklist.md`, `polycount-budgets.md`, `reference-image-match.md`.

## 3. achimala/dream-loop
- Deskripsi: "Agent skill for impressive 3D visuals using Blender + image gen + subagent critic"
- Bahasa: **JavaScript** · Lisensi: **MIT**
- Stars: 2684 · `pushed_at`: 2026-12-02T23:14:39Z · `default_branch`: `main`
- Ukuran klon: **14M** · berkas (tanpa .git): **13**
- Berisi 1 skill (`SKILL.md`) + `references/` (plus-mode/pro-mode workflow, fal.md,
  assets-3d.md) + `scripts/` (`fal-batch.mjs`, `preview-server.py`) + demo GIF.

## Kutipan verbatim — aturan terpenting

**dream-loop `SKILL.md`** (lisensi MIT, oleh @anshuc):
> "The key piece of Dream Loop is to first create the \"dream version\" of the user request using image generation, then iterate to build it."
> "Store the image in `.dream-loop/target.png`."
> "Don't degrade visual fidelity to hit the time budget. Don't take shortcuts."

**dream-loop `references/plus-mode/assets-3d.md`**:
> "DO NOT use Blender for modeling. It is too slow/expensive."
> "Watch out for unexpected orientation or scale in the GLB that needs to be corrected when integrating into the scene."

**blender-skills `references/mcp-integration.md`** (MIT):
> "When Blender MCP is available, **execute operations through MCP** instead of describing manual UI steps."
> Anti-patterns: "❌ \"Press Tab to enter Edit Mode, then...\"", "❌ Destructive apply without backup", "❌ Export without validation pass".

**blender-skills `blender-director/SKILL.md`** (MUST NOT):
> "- Explain Blender UI when MCP is available"
> "- Declare \"done\" without visual-match checklist when reference was provided"
> "- Add micro-greebles before silhouette and panel-break tiers"
