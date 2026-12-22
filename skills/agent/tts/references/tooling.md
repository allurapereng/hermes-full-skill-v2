# Tooling

## Tooling

### `tts speak` — Single-shot synthesis

Synthesize a text string directly:

```sh
tts speak --text "Hello world" --output /tmp/hello.mp3

tts speak --text "Welcome back." --voice avocado_v2:briggs --output /tmp/welcome.mp3

tts speak \
  --text "Speaker 1: Welcome back. Speaker 2: Thanks, good to be here." \
  --voice avocado_v2:chip \
  --voice2 avocado_v2:rumi \
  --voice-prefix "Speaker 1: " \
  --voice-prefix2 "Speaker 2: " \
  --output /tmp/dialogue.mp3
```

#### Core flags
- `--text <TEXT>` — required input text
- `--output <PATH>` — required output audio path
- `--voice <VOICE_ID>` — primary voice ID copied exactly from an authoritative source,
  default `avocado_v2:MAI_03` (Smooth)
- `--voice2 <VOICE_ID>` — optional secondary voice ID
- `--voice-prefix <PREFIX>` — optional primary speaker prefix
- `--voice-prefix2 <PREFIX>` — optional secondary speaker prefix
- `--language <CODE>` — language code, default `en` (e.g. `es`, `pt`, `fr`; locale forms like `pt_BR` also accepted). Non-English quality varies; see [Language](#language).
- `--format <FMT>` — output format, default `mp3`
- `--speed <N>` — speaking speed, default `100`
- `--timeout-secs <N>` — HTTP timeout, default `120`

### `tts synthesize-script` — Multi-speaker script synthesis

Synthesize a script file with automatic text preparation, chunking, synthesis, and concatenation. Supports any number of speakers.

```sh
tts synthesize-script \
  --script /path/to/script.txt \
  --speaker Alex=avocado_v2:briggs \
  --speaker Jordan=avocado_v2:rumi \
  --output /tmp/episode.mp3
```

Three-speaker example:

```sh
tts synthesize-script \
  --script /path/to/script.txt \
  --speaker Alex=avocado_v2:briggs \
  --speaker Jordan=avocado_v2:rumi \
  --speaker Sam=avocado_v2:chip \
  --output /tmp/episode.mp3
```

#### Script file format

Plain text with speaker labels at the start of each turn:

```
Alex: Welcome to the show. Today we're diving into async Rust.
Jordan: Great topic. Let's start with why async matters.
Alex: The big advantage is zero-cost abstractions.
```

#### What it does automatically
- **Chunking**: splits the script into chunks at sentence boundaries, ensuring each chunk has at most 2 speakers (API limit). Configurable via `--chunk-size` (default 1200 chars).
- **Synthesis**: renders chunks sequentially, one backend request at a time. Configurable via `--concurrency` (default 1).
- **Concatenation**: combines all chunk audio into a single output file.
- **Speaker validation**: errors if the script contains speaker labels without a matching `--speaker` mapping.

**Important**: The script text is sent to the TTS model as-is. Write all text in spoken form — spell out numbers ("forty-two" not "42"), abbreviations ("A P I" not "API"), times ("three thirty P M" not "3:30 PM"), and URLs ("example dot com" not "https://example.com"). Do not include stage directions, markup, or visual formatting.

#### Core flags
- `--script <PATH>` — required script file path
- `--speaker <Name=voice_id>` — required, repeat for each speaker
- `--output <PATH>` — required output audio path
- `--language <CODE>` — language code, default `en` (e.g. `es`, `pt`, `fr`; locale forms like `pt_BR` also accepted). Non-English quality varies; see [Language](#language).
- `--chunk-size <N>` — max characters per chunk, default `1200`
- `--concurrency <N>` — simultaneous backend requests per render, default `1` (sequential)
- `--format <FMT>` — output format, default `mp3`
- `--speed <N>` — speaking speed, default `100`
- `--timeout-secs <N>` — HTTP timeout per chunk, default `300`

