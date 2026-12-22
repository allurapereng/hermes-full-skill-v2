---
name: honcho
description: "Use when configuring Honcho memory for Hermes profiles."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [honcho, memory, hermes, plugin, peers, profiles]
triggers: ["Honcho memory", "hermes-plugin-honcho", "hermes honcho setup", "peer per profil", "dialectic depth", "session summary"]
dependencies: ["plugin hermes-plugin-honcho", "API key app.honcho.dev atau base URL self-hosted", "akses ~/.hermes/profiles"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["hermes-agent", "hermes-model-panel"]
---

# Honcho Memory for Hermes

Honcho provides AI-native cross-session user modeling. It learns who the user is across conversations and gives every Hermes profile its own peer identity while sharing a unified view of the user.

## When to use

- Memasang Honcho sebagai memory provider Hermes (cloud `app.honcho.dev` atau self-hosted) lalu memverifikasi `hermes honcho status`.
- Troubleshooting memori tidak tersimpan, peer tidak sinkron, atau profil tidak punya peer sendiri.
- Multi-profil: tiap profil Hermes punya peer Honcho sendiri (host block `hermes.<profil>`) sementara workspace user dipakai bersama.
- Menyetel observasi, recall, dialectic depth, frekuensi tulis, budget konteks, atau ringkasan sesi.
- **Bukan untuk:** memori bawaan Hermes non-Honcho, atau mengubah panel/provider model (pakai `hermes-model-panel`).

## Ringkas dari sumber

- Honcho adalah plugin memory provider (`hermes-plugin-honcho`); tiap chat Hermes = satu sesi Honcho, profil user dimuat di awal sesi dan pengetahuannya disuntikkan tiap turn.
- Model datanya berjenjang: Workspace → peer (user/agen) → session; observasi dan kesimpulan persistent tersimpan per peer.
- Agen bisa bertanya, mencari, dan menyimpan lewat empat tool Honcho (lihat `references/tools.md`).

## Setup

### Cloud (app.honcho.dev)

```bash
hermes memory setup honcho
# select "cloud", paste API key from https://app.honcho.dev
```

### Self-hosted

```bash
hermes memory setup honcho
# select "local", enter base URL (e.g. http://localhost:8000)
```

See: https://docs.honcho.dev/v3/guides/integrations/hermes#running-honcho-locally-with-hermes

## Multi-Profile Setup

Each Hermes profile gets its own Honcho AI peer while sharing the same workspace (user context). This means:

- All profiles see the same user representation
- Each profile builds its own AI identity and observations
- Conclusions written by one profile are visible to others via the shared workspace

### Create a profile with Honcho peer

```bash
hermes profile create coder --clone
# creates host block hermes.coder, AI peer "coder", inherits config from default
```

What `--clone` does for Honcho:
1. Creates a `hermes.coder` host block in `honcho.json`
2. Sets `aiPeer: "coder"` (the profile name)
3. Inherits `workspace`, `peerName`, `writeFrequency`, `recallMode`, etc. from default
4. Eagerly creates the peer in Honcho so it exists before first message

### Backfill existing profiles

```bash
hermes honcho sync    # creates host blocks for all profiles that don't have one yet
```

### Per-profile config

Override any setting in the host block:

```json
{
  "hosts": {
    "hermes.coder": {
      "aiPeer": "coder",
      "recallMode": "tools",
      "dialecticDepth": 2,
      "observation": {
        "user": { "observeMe": true, "observeOthers": false },
        "ai": { "observeMe": true, "observeOthers": true }
      }
```

## Troubleshooting

### "Honcho not configured"
Run `hermes honcho setup`. Ensure `memory.provider: honcho` is in `~/.hermes/config.yaml`.

### Memory not persisting across sessions
Check `hermes honcho status` -- verify `saveMessages: true` and `writeFrequency` isn't `session` (which only writes on exit).

### Profile not getting its own peer
Use `--clone` when creating: `hermes profile create <name> --clone`. For existing profiles: `hermes honcho sync`.

### Observation changes in dashboard not reflected
Observation config is synced from the server on each session init. Start a new session after changing settings in the Honcho UI.

### Messages truncated
Messages over `messageMaxChars` (default 25k) are automatically chunked with `[continued]` markers. If you're hitting this often, check if tool results or skill content is inflating message size.

### Context injection too large
If you see warnings about context budget exceeded, lower `contextTokens` or reduce `dialecticDepth`. The session summary is trimmed first when the budget is tight.

### Session summary missing
Session summary requires at least one prior turn in the current Honcho session. On cold start (new session, no history), the summary is omitted and Honcho uses the cold-start prompt strategy instead.

## CLI Commands

| Command | Description |
|---------|-------------|
| `hermes honcho setup` | Interactive setup wizard (cloud/local, identity, observation, recall, sessions) |
| `hermes honcho status` | Show resolved config, connection test, peer info for active profile |
| `hermes honcho enable` | Enable Honcho for the active profile (creates host block if needed) |
| `hermes honcho disable` | Disable Honcho for the active profile |
| `hermes honcho peer` | Show or update peer names (`--user <name>`, `--ai <name>`, `--reasoning <level>`) |
| `hermes honcho peers` | Show peer identities across all profiles |
| `hermes honcho mode` | Show or set recall mode (`hybrid`, `context`, `tools`) |
| `hermes honcho tokens` | Show or set token budgets (`--context <N>`, `--dialectic <N>`) |
| `hermes honcho sessions` | List known directory-to-session-name mappings |
| `hermes honcho map <name>` | Map current working directory to a Honcho session name |
| `hermes honcho identity` | Seed AI peer identity or show both peer representations |
| `hermes honcho sync` | Create host blocks for all Hermes profiles that don't have one yet |
| `hermes honcho migrate` | Step-by-step migration guide from OpenClaw native memory to Hermes + Honcho |
| `hermes memory setup` | Generic memory provider picker (selecting "honcho" runs the same wizard) |
| `hermes memory status` | Show active memory provider and config |
| `hermes memory off` | Disable external memory provider |

## Detail references
- `references/architecture.md` — Architecture
- `references/tools.md` — Tools
- `references/three-orthogonal-knobs.md` — Three Orthogonal Knobs
- `references/config-reference.md` — Config Reference
- `references/agent-usage-patterns.md` — Agent Usage Patterns

## Verifikasi

- `hermes honcho status` → config teresolusi, tes koneksi, dan info peer tampil.
- Kirim dua pesan berbeda sesi lalu tanya nama user → jawaban memuat fakta dari sesi sebelumnya.
- `hermes memory status` → provider aktif = honcho; `hermes memory off` mematikannya tanpa error.

## Sumber

- https://honcho.dev/docs/v3/guides/integrations/hermes
- https://hermes-agent.nousresearch.com/docs/plugins/honcho
- https://honcho.dev/docs/v3/documentation/core-concepts/architecture
- https://github.com/NousResearch/hermes-agent/blob/main/plugins/memory/honcho/README.md
