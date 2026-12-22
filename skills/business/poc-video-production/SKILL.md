---
name: poc-video-production
description: 'Use when a vendor/triager asks for a video.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: business
---

# Video PoC production (for vulnerability reports)

## When to Use

- Program/vendor bilang "we need a video PoC", atau operator menyerahkan finding/PDF dan minta video demonstrasi.
- Perlu video MP4 60–120 dtk berisi bukti HTTP nyata + rekaman browser untuk temuan yang bisa diulang.
- Perlu memilih rute produksi: hybrid (terminal+Playwright), terminal saja, atau walkthrough PDF.

- Bukan untuk: video marketing/demo produk, atau video yang tidak mengulang exploit (bukan bukti).

## Rule 0 — re-run the exploit chain BEFORE you storyboard

**Do not plan the video from the written report.** The report may describe behaviour the live target
no longer has, and a video faithfully animating a stale claim is worse than no video.

Session case that created this rule: the report said the crafted OAuth authorize URL lands the victim
on the vendor's legitimate login page. Re-running it showed the chain from the `api.` host 302s into a
**404** — the SPA login is served on the `app.` host instead. A video built from the report would have
displayed a 404 and handed the triager a reason to reject the finding.

So: reproduce every reported step against the live target (or lab) first, capture the REAL output, and
only then decide what the video can honestly claim. If a step no longer behaves as documented, tell the
operator before building anything — that is a **report correction**, and finding it is the most
valuable thing you can do in this task.

## Route selection

| Situation | Route | Why |
|---|---|---|
| Exploit re-runnable in a browser or over an HTTP API | **A — hybrid: rendered terminal + Playwright** | highest fidelity; shows the real requests *and* the real page |
| CLI / API only | **B — rendered terminal from real transcripts** | no invented output, full control of pacing and highlighting |
| Only a static PDF exists | **C — page walkthrough with zoom/pan** | weakest. A triager asking for "video PoC" wants to see it happen. Say so before spending effort. |

Default to **A** for web findings: terminal segments carry the request/response proof, the browser
recording carries the visible impact.

## Segment order that works

1. **Title card** — finding title, target, endpoint, severity, researcher, date.
2. **The primitive**, as real HTTP: the unauthenticated request and its success response.
3. **"No auth gate" proof** — send a deliberately-invalid body and show the server answers with a
   *validation* error (400) rather than *unauthorized* (401). This demonstrates there is no auth check
   to fail, without creating extra state on the target.
4. **The control / negative case** that makes the finding precise (e.g. an unregistered redirect URI
   returns 400 while the registered one returns 302). This is what makes a triager trust the report.
5. **Browser recording** — the visible consequence, with a composited address bar.
6. **Closing card** — impact, plus an explicit statement of what was NOT done (no victim account used,
   no interaction).

Target 60-120 s. Triage attention is short.

## Hard rules for the artifact

- **MP4 / H.264 / `yuv420p` / `+faststart`.** That combination is what vendor portals accept.
- **English** captions and labels (external artifact).
- **Redact real secrets.** Render as `first8…[REDACTED, N chars]`; keep the full value's
  `len + sha256` in a side file for your own verification. Never put a live `client_secret` / token /
  key into a frame.
- **Never perform the destructive or impacting step.** Demonstrate the primitive and the mechanism,
  then state in the closing card that no victim interaction occurred. For a pre-auth RCE against live
  third-party production, build a local lab running the vulnerable version instead of firing the
  payload at them.
- **Minimise state created on live third-party services.** One registration, not five. Write every
  artifact ID you create into a file and tell the operator, so they can add it to the revocation list.
- **All on-screen text must come from real captured output.** Typed-looking terminal frames are fine;
  invented responses are not.
- **Deliver ONE version.** When the re-run forces a change and the submission has NOT happened yet,
  rebuild so the report and the video agree and ship that as the single version — no "correction",
  "v2", "corrected", "previously" or "superseded" framing anywhere, and do not leave the old build
  where it can be submitted by mistake (park it in `superseded/`). A correction section is only for a
  report that was *already* submitted. Name the video exactly as the report references it so the two
  are visibly a pair.
- **Prove the frames contain only your text.** Re-render the same card with PIL and diff it against the
  frame extracted from the finished MP4: H.264 noise is ~0.05 %, so a matching text bbox and an
  identical text-row count proves no extra line slipped in (this is how a wrong contact alias was
  cleared). Also grep the build scripts for anything that must not appear.

## Jebakan

- **Storyboard dari laporan tertulis**: laporan bisa basi (kasus nyata: chain dari host `api.` 302 ke 404, login SPA ada di host `app.`). Jalankan ulang dulu; koreksi laporan adalah temuan paling berharga.
- **Alat tidak terpasang**: `asciinema`, `agg`, ImageMagick, `gifski` absen — render frame terminal dengan PIL lalu pipe RGB mentah ke ffmpeg.
- **Codec**: wajib H.264 `yuv420p` + `+faststart`; tanpa itu portal vendor menolak.
- **Concat**: normalisasi fps tiap segmen sebelum concat; segmen tanpa audio pakai `-an`.
- **Build lama ikut terkirim**: pindahkan ke `superseded/`; satu versi saja, tanpa framing "v2"/"koreksi" bila belum submit.
- **Teks ekstra di frame**: render ulang kartu dengan PIL, diff ke frame MP4 (noise H.264 ~0.05%); cek juga skrip build.
- **Durasi/fps meleset**: jalankan `scripts/verify_video_timeline.py` sebelum menyerahkan.

## Environment this was built on

Present: `ffmpeg` 9.0 (WinGet), Python `playwright` with Chromium installed, `cv2`, `Pillow`,
`PyMuPDF`. Absent: `asciinema`, `agg`, `ImageMagick`, `gifski`. So render terminal frames with PIL and
pipe raw RGB into ffmpeg — do not plan a pipeline around asciinema.

## Supporting files

- `references/ffmpeg-video-pipeline.md` — concrete filter graphs and commands: segment encode from
  PIL frames, the address-bar overlay graph, fps-normalised concat, ffprobe checks.
- `scripts/verify_video_timeline.py` — deterministic post-build verification: per-segment
  duration/fps table plus timestamped frame classification of the final MP4.

## Sumber

- https://ffmpeg.org/ffmpeg.html — filter graph, concat, encode.
- https://trac.ffmpeg.org/wiki/Encode/H.264 — `libx264`, `-pix_fmt yuv420p`, `+faststart`.
- https://playwright.dev/docs/videos — rekaman video browser untuk segmen UI.
- https://pillow.readthedocs.io/en/stable/ — render frame terminal/kartu dan diff piksel.

## Verifikasi

- Jalankan `scripts/verify_video_timeline.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/pitfalls-each-one-cost-real-time-in-the-sess.md` — Pitfalls (each one cost real time in the session)
