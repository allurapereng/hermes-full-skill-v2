# Sumber repo — status verifikasi nyata

Diperiksa pada 2026-12-08 via `curl -s https://api.github.com/repos/<owner>/<repo>` lalu `git clone --depth 1`
ke `/root/repo-killer/<owner>_<repo>`. Angka di bawah adalah keluaran API/klon, bukan perkiraan.

| # | Repo diminta | HTTP | Repo aktif | Bahasa | Stars | Lisensi | pushed_at |
| - | --- | --- | --- | --- | --- | --- | --- |
| 1 | `heygen-com/hyperframes` | **200** | `heygen-com/hyperframes` | TypeScript | 97258 | `Apache-2.0` | 2026-12-08T07:47:41Z |
| 2 | `remotion-dev/skills` | **200** | `remotion-dev/skills` | TypeScript | 8985 | `None` (tanpa berkas LICENSE) | 2026-12-07T10:56:44Z |
| 3 | `calesthio/OpenMontage` | **301 Moved Permanently** | → `OpenMontageInc/OpenMontage` | Python | 86261 | `AGPL-3.0` | 2026-12-01T18:05:51Z |

## Catatan redirect OpenMontage (penting)

`github.com/calesthio/OpenMontage` **bukan** 404: ia membalas **301** dan nama aktifnya sekarang
**`github.com/OpenMontageInc/OpenMontage`** (dikonfirmasi lewat `curl -sL` → field `full_name: OpenMontageInc/OpenMontage`).
Repo ini juga masih di-mirror/di-fork oleh pihak lain (mis. `deenojo/OpenMontage`, `alfabeita/OpenMontage`).
Owner lama `calesthio` masih ada dan masih punya repo lain (mis. `calesthio/generative-media-skills`).

## Isi terukur tiap klon

- **heygen-com_hyperframes** — 420 MB, 11570 berkas. Monorepo `packages/*` (cli, core, engine, producer, studio,
  aws-lambda, gcp-cloud-run, sdk, player, shader-transitions, …) versi **0.10.23**. Punya `skills/` (9 skill:
  figma, hyperframes, hyperframes-cli, hyperframes-registry, media-use, remotion-to-hyperframes, reverse-any-video,
  slideshow, style-sampling), 29 `SKILL.md`, plugin agent (`plugin.json`, `.claude-plugin/`, `.cursor-plugin/`,
  `.codex-plugin/`), 585 dokumen `.mdx`. Bahasa dominan: `.ts` (5447) + `.tsx` (634) + `.html` (1107).
- **remotion-dev_skills** — 2.4 MB, 291 berkas, murni kumpulan skill markdown: `skills/` berisi **14 `SKILL.md`**,
  255 berkas, 165 `.md`, 2.0 MB. Versi skill **4.0.549** (sama dengan `npm view remotion version`).
  Tanpa berkas LICENSE di repo ini.
- **OpenMontageInc_OpenMontage** — 165 MB, 2312 berkas. `pipeline_defs/` **13 pipeline**,
  `tools/` 27 entri (**222** `.py`), `skills/{core,creative,meta,pipelines}` + `.agents/skills/` dan
  `.claude/skills/` (**141 `SKILL.md`**), `schemas/`, `remotion-composer/`, `backlot/`, `lib/` (22 modul).
  Bahasa dominan: `.py` (660) + `.md` (1106).

## Header commit klon (bukti freshness)

- hyperframes: `9c395a4 2026-12-08 fix(engine): a GPU render wider than 4096 encodes with libx264…`
- remotion-dev/skills: `95b307d 2026-12-07 Update template`
- OpenMontage: `ba0f204 2026-12-01 fix(video_compose): isolate props for concurrent Remotion renders`
