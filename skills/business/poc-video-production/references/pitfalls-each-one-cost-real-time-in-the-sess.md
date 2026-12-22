# Pitfalls (each one cost real time in the session)

## Pitfalls (each one cost real time in the session)

1. **Playwright's video records the VIEWPORT ONLY — no address bar, no browser chrome.** If the whole
   point is "the URL stayed on the legitimate domain", you must composite the address bar back in
   (PIL-rendered PNG + `ffmpeg overlay`). Take the URL from `page.url()` / the redirect chain so the
   bar carries the truth.
2. **`ffmpeg` 9.x removed `-vsync`.** Use `-fps_mode cfr`. `Unrecognized option 'vsync'` means 9.x.
3. **Mixing frame rates in a concat silently truncates a segment.** A 25 fps Playwright recording
   concatenated with 30 fps segments collapsed from 15 s to ~8 s while the following card grew to
   absorb the difference — the total duration still looked correct, so nothing errored. Force
   `fps=30` inside every segment's filter chain AND pass `-r 30 -fps_mode cfr` at concat, then verify
   the timeline.
4. **Verify the finished file by sampling it, never by trusting the build log.** Extract frames at
   fixed timestamps and classify them by pixel composition (title bar present? address bar bright?
   caption strip populated?). That is what caught the truncated segment, a missing address bar, and
   pillarboxing. `scripts/verify_video_timeline.py` does exactly this.
5. **`force_original_aspect_ratio=decrease` + `pad` pillarboxes the page** — a 16:9 recording in a
   2.24:1 frame left 21 % dead bars. Use `increase` + `crop` to fill.
6. **Do not use an auxiliary vision model to QA the frames.** In this setup it could not see the image
   at all, and the reportlab skill records an unrelated case where it confidently described a
   different document. Use DOM text (`page.inner_text('body')`), `page.title()`, and pixel statistics.
7. **State your colour scale when bucketing.** A "suspiciously flat, mostly black" verdict was wrong:
   after integer division by 32 the bucket `(7,7,7)` is **white (224-255)**, not black. Print the
   actual light / dark / edge-density fractions instead of a verdict derived from a bucket label.
8. **`-t <seconds>` on a short input does not extend it.** With `-loop 1` stills it pads, but check the
   real source duration — a Playwright recording's length is the whole context lifetime, not just the
   part you wanted.
9. **`MemoryError` mid-render: never accumulate frames in a list.** A 1920x1080 RGB frame is ~6.2 MB,
   so a few hundred held frames exhaust a 6 GB box. Make the renderer a **generator** (`yield` one
   frame), write each into ffmpeg's stdin, then `del f`. The first build worked only because the
   machine happened to have RAM at the time; the rerun died with `MemoryError` at the same code.
10. **The operator asking for "comments in the video" means commentary on EVERY segment**, not just a
    closing card. Put a commentary band (dark strip + one bold sentence of plain English, optionally a
    status badge like `NO AUTH REQUIRED`) at the bottom of every segment, including the terminal ones.
    Verify with pixels that the band is populated in every sampled frame.

