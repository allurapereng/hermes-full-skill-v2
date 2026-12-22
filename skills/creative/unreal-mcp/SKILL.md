---
name: unreal-mcp
description: 'Use when driving the Unreal Editor through MCP tools.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# Unreal Engine MCP Skill

Companion skill for the `unreal-engine` entry in the Hermes MCP catalog. The
MCP server (Epic's official, experimental "Unreal MCP" plugin, internal id
`ModelContextProtocol`) runs INSIDE the Unreal Editor process and exposes
editor functionality as typed tools. This skill teaches how to drive it well:
discovering the live tool surface, sequencing calls safely, translating
plain-English asks into scenes that actually look good, and verifying work
visually. The user should never need to touch the editor beyond launching it.

## When to Use — kapan dipakai

- Membangun atau mendandani level, menempatkan/memindahkan aktor, mengatur lighting dan atmosphere, atau menyetel material instance.
- Memotret/menangkap render, mengimpor aset, atau menjalankan automation test di editor yang hidup.

Use when the user wants anything done in Unreal Engine: build or dress a
level, spawn/move/delete actors, set up lighting and atmosphere, create or
tune material instances, frame a camera shot, capture screenshots or renders,
import assets, inspect the scene or UI, run automation tests, or script the
editor. Works for single actions ("make the sun golden hour") and for
complete multi-step projects ("build me a moody forest clearing with a
campfire and render a shot of it").

Don't use for: DCC-style mesh modeling/sculpting (model in Blender and
import the result), or for editing Unreal C++ project source (that's normal
code work — use the terminal; this skill is about the live editor).

- Bukan untuk: modeling/sculpt mesh (kerjakan di Blender lalu impor) atau mengedit source C++ Unreal (itu kerja terminal biasa, bukan editor hidup).

## From Plain English to a Scene

The user gives intent, not specs. Translate before you build:

1. **Extract the brief.** Subject, mood, time of day, interior/exterior,
   style, deliverable (screenshot? render? playable level?). Ask at most one
   round of clarifying questions, then commit — you are the technical
   director; don't bounce Unreal jargon back at the user.
2. **Plan the build order.** The order that works: level/environment shell →
   blocking (major geometry/meshes in place) → lighting + atmosphere →
   materials → set dressing/detail → camera → capture/render. Post the plan
   as a todo list for multi-step builds.
3. **Build with the loop above**, one milestone at a time, screenshot at
   each milestone.
4. **Art-direct yourself.** Compare each screenshot against the brief:
   readable silhouette? believable light direction/intensity? horizon not
   dead-center? scale correct against a human-height reference? Fix before
   moving on.
5. **Deliver.** Screenshots/renders as files (`MEDIA:` path), plus a short
   summary of what exists in the level and where it was saved.

`references/recipes.md` has complete worked builds (exterior daylight scene,
moody interior, golden-hour cinematic + render, asset import & placement)
with the exact call sequences and values.

## Reference Files

Load on demand; keep SKILL.md-level rules in mind throughout.

| Reference | Contents |
|---|---|
| `references/tool-surface.md` | Shipped toolsets catalog, discovery protocol detail, plugin console commands/CVars/flags, screenshot & capture paths, MCP Inspector debugging, extending with custom Python/C++ toolsets |
| `references/advanced-workflows.md` | Sophisticated workflows, live-verified: ProgrammaticToolset batching, Blueprint DSL authoring loop (create→DSL→compile→spawn), PIE test sessions, Sequencer orientation (140 tools), LogsToolset self-debugging, automation testing, semantic asset search, config settings, per-situation decision table |
| `references/scene-craft.md` | Numeric cheat sheet: physical light intensities, color temperatures, exposure/EV100, fog densities, mood recipes (noon/golden hour/overcast/night/interior), scale tables, content path conventions |
| `references/recipes.md` | End-to-end worked builds with exact call sequences |
| `references/pitfalls.md` | Setup, runtime, and workflow pitfalls with fixes — read before your first session and whenever something misbehaves |

## Perintah

```bash
# Editor 5.8+: Plugins → Unreal MCP + AllToolsets; Editor Preferences → Model Context Protocol → Auto Start Server
# Console editor (backtick): ModelContextProtocol.StartServer
hermes mcp install unreal-engine        # tulis mcp_servers.unreal-engine → http://127.0.0.1:8000/mcp
ss -ltnp | rg ":8000"
# Di sesi Hermes: mcp_unreal_engine_list_toolsets lalu tool mcp_unreal_engine_*
```

## Jebakan

- Editor harus hidup sebelum sesi Hermes; kalau tidak, tool `mcp_unreal_engine_*` tidak terdaftar — buka sesi baru setelah editor siap.
- Plugin AllToolsets wajib; tanpa itu server konek tetapi nol tool.
- `ModelContextProtocol.GenerateClientConfig` untuk Claude Code/Cursor, bukan Hermes; Hermes membaca `config.yaml`.
- Port/path diubah di Editor Preferences → samakan `url` di `~/.hermes/config.yaml`.
- macOS butuh Xcode penuh + license accepted; editor keluar saat launch tanpa itu.
- Jangan asumsikan scene kosong; query aktor/properti dulu sebelum edit.
- Mesh modeling/sculpt di Blender lalu impor; jangan paksa toolset editor untuk modeling.
- Simpan level/dirty package tiap milestone; jangan menumpuk perubahan yang belum disimpan.
- Tool surface hidup: jangan cache daftar tool; panggil `list_toolsets` tiap sesi.

## Verification Checklist

- [ ] `list_toolsets` returns toolsets at session start (connection healthy)
- [ ] Scene state queried before first edit (never assumed empty)
- [ ] After each milestone: changed actors/properties re-queried and a
      screenshot reviewed against the brief
- [ ] Level/dirty packages saved after each milestone and at the end
- [ ] Deliverables exist on disk (screenshot/render paths confirmed) and are
      reported to the user with absolute paths
- [ ] Editor left in a clean state: no pending modal, no unsaved surprise,
      user told exactly what was created/changed and where

## Detail references
- `references/operating-loop.md` — Operating Loop
- `references/the-tool-surface-discovery-not-a-fixed-list.md` — The Tool Surface: Discovery, Not a Fixed List
- `references/pitfalls-top-of-mind-full-list-in-references.md` — Pitfalls (top of mind — full list in references/pitfalls.md)
- `references/prerequisites.md` — Prerequisites

## Verifikasi

- `list_toolsets` 2× di awal sesi; keduanya harus mengembalikan toolset (koneksi sehat).
- Bandingkan screenshot akhir dengan brief: siluet, arah cahaya, horizon, skala manusia.
- Deliverable ada di disk (path absolut) dan aktor yang diubah sudah di-query ulang.
- Uji satu masukan salah (aktor tidak ada); harus error, bukan sukses palsu.
- Editor ditinggal tanpa modal/dirty surprise; sebut apa yang dibuat/diubah.

## Sumber

- https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/
- https://dev.epicgames.com/documentation/en-us/unreal-engine/remote-control-for-unreal-engine
- https://github.com/modelcontextprotocol
