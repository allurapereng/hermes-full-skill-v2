# Handling Failures

## Handling Failures
The `tts` CLI already retries transient backend errors internally, so a failure that
reaches you has either exhausted those retries or is a permanent error the tool won't
retry. Most reaching-you failures are still transient (backend timeouts/capacity). When
a `tts` command fails:
- **Retry the exact same command later** — do not change anything about the request.
- **Do not switch to a different voice**, and **do not switch to a different TTS
  engine or endpoint.** A voice copied from either authoritative source was
  valid; a failure is not a reason to pick another voice or synthesizer.
- Back off across a **bounded** ladder: retry after ~5 minutes, then ~10 minutes, then
  ~30 minutes, then ~1 hour. Schedule each retry (a delayed wakeup or a short cron)
  instead of blocking, and tell the user you'll deliver the audio once synthesis
  recovers.
- **If it is still failing after the ~1-hour retry, stop.** Cancel any retry you
  scheduled, report the actual error to the user, and suggest they try again later. Do
  not keep rescheduling past the ladder.

Some errors will **not** clear on retry — report them to the user right away instead of
running the ladder:
- Auth failures and clear request errors (an unsupported `--language`/`--format`, an
  over-long request) — fix the request or tell the user; retrying won't help.

One failure needs you to decide which case it is:
- `HTTP 500 Internal Server Error: ---THERE WAS AN ERROR---` is the backend's opaque
  failure and it never states a reason. The CLI does not retry it internally, because
  nothing in the response separates the two causes. **Check the voice ids first**:
  open both authoritative files (see [Voice Sources](#voice-sources)) and confirm
  that every id in the failed command — `--voice`, `--voice2`, and the `voice_id`
  half of each `--speaker Name=voice_id` — matches either a system entry's `id` or
  a saved entry's `voice_id` character-for-character. If the user supplied an
  outside id absent from both sources, treat this response as a permanent
  rejection and do not retry it. An id you retyped,
  abbreviated, reshaped, or recalled from memory will not match. Correct a
  mismatch from its source and resend. Only when every id matches one of the two
  sources exactly is the backend itself at fault — then run the ladder above with
  the request completely unchanged.

