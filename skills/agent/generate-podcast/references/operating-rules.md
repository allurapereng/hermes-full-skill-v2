# Operating Rules

## Operating Rules
1. Use voices from `/opt/hatch/skills/voice-selector/voice_source.json`, referenced by their catalog `id`. Default to the Meta AI voices (catalog ids `MAI_01` and `MAI_03`) most of the time, but pick another catalog voice when the topic, tone, or user request steers that way. Never say "MAI" to the user — call them the Meta AI voices or use display names.
2. If a chunk fails, `tts synthesize-script` stops — do not deliver a partial episode. Most failures are transient backend issues: **retry the same generation later** on a bounded backoff (~5m, ~10m, ~30m, ~1h), keeping the **same speaker voices**. Never swap in a different voice or a different TTS engine to work around a failure. Schedule the retry (a delayed wakeup or short cron) rather than blocking, and tell the user you'll deliver the episode once synthesis recovers. **If it still fails after the ~1h retry, stop** — cancel the scheduled retry, report the error, and suggest they try again later. (A `... not allowed to use voiceID ...` error won't clear on retry — that voice id isn't permitted for this client; pick another from `voice_source.json` and regenerate. Auth or clear request errors likewise need a fix, not a retry.)
3. On first episode in a new feed, help the user subscribe. On subsequent episodes, skip.
4. **Cron runs:** Follow whatever the cron task description says. If it says to publish, publish without confirmation.
5. **Never** present a published `https://` feed or episode URL as a bare or clickable link — always as copyable code (wrapped in backticks). Only `sandbox://` listen links and podcast-app protocol links (`podcast://`, `overcast://`, `pktc://`) may be clickable.

