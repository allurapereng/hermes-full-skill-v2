---
name: local-llm-provider-setup
description: "Point Hermes at a local or remote Ollama model."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [autonomous-ai-agents, ollama, provider, hermes, context-length]
triggers: ["local model", "ollama", "custom provider", "model alias", "11434"]
dependencies: ["hermes CLI", "curl", "ssh", "Ollama server"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["hermes-model-panel", "hermes-agent"]
---

# Connecting Hermes to a Local/Remote LLM Backend

## When to use

- Pointing Hermes at a self-hosted Ollama model (local or on a user's PC) as a model alias.
- A configured alias still routes to the cloud provider, or context length is silently truncated.
- Setting up a secure network path to a remote Ollama backend.

Bukan untuk: cloud provider setup (OpenRouter/Anthropic/etc.), fine-tuning, or installing Ollama on a machine where the user has not granted access.

## Langkah kerja

Debug in order: **server listens → network path → Hermes provider config → context-length alignment**.

1. **Verify the backend serves and knows its model.**
   - `curl http://<host>:11434/api/version` and `/api/tags`.
   - Ollama registry names carry vendor prefixes that differ from HF repo names — check the registry manifest (HTTP 200) before pulling; e.g. abliterated models live under `huihui_ai/`. A 404 on pull is almost always the name, not the network.
2. **Establish the network path.**
   - Hermes refuses plaintext HTTP to non-loopback hosts. For a remote LAN/Tailscale backend use an SSH tunnel: `ssh -N -L 11434:127.0.0.1:11434 user@host`, then point Hermes at `http://127.0.0.1:11434/v1`.
   - Tunnel lifetime = session lifetime; tell the user the alias dies when the tunnel does. Re-establish on "model not reachable" instead of re-debugging config.
   - Do not trust `setx OLLAMA_HOST 0.0.0.0` alone — confirm with `ss`/`netstat`; restart the process to pick up env changes.
3. **Configure Hermes via `custom_providers`, not a bare `model_alias`.**
   - Entry fields: `name`, `base_url` (loopback URL), dummy `api_key` (local servers still want a non-empty bearer), and a `models` map with per-model `context_length`.
   - Create the alias pointing at that provider/model. Per-model `context_length` inside `custom_providers` is the only path that reliably reaches the runtime; a global `model.context_length` gets scoped to the default cloud model and ignored for the alias.
4. **Align context length on both sides.**
   - Hermes enforces a ~64K minimum context floor (rejected below unless provider is `lmstudio`/`custom`). For a 128K-capable 8B model, set both sides to 65536.
   - Ollama truncates silently at its own default `num_ctx` (often 2K–32K). Set `OLLAMA_CONTEXT_LENGTH=65536` for the serve process or pass `num_ctx` per request. Some Ollama builds have shown effective prompt truncation at roughly `num_ctx/2 + 2` — validate with a long prompt if truncation is suspected.
5. **End-to-end test with a deterministic prompt.**
   - `hermes chat -q "Balas PERSIS satu kata: AKTIF" --model <alias>`.
   - Success proof: reply plus model-specific reasoning style (e.g. Qwen3 reasoning block) confirms the local model, not a fallback. If output smells like the default cloud model, re-check route resolution before touching prompts/keys.
   - Thinking-mode models can burn the budget on reasoning; use a bigger token budget or a no-think flag.

## Contoh

```bash
curl -s http://127.0.0.1:11434/api/tags
ssh -N -L 11434:127.0.0.1:11434 user@host &
hermes chat -q "Balas PERSIS satu kata: AKTIF" --model <alias>
```

## Edge case

- `model_aliases` entries with a custom provider may not appear in the interactive `/model` picker; select the alias explicitly by name.
- Tunnel drops → alias dies silently; re-open the tunnel rather than editing config.
- Windows shell: prefer cmd-compatible one-liners; elevation errors mean a non-admin terminal.
- Windows OpenSSH admin key auth checks `C:\ProgramData\ssh\administrators_authorized_keys`; fix ACLs or sshd ignores the key.
- Windows autostart: register CLI `ollama.exe serve` via `schtasks /sc onlogon /rl highest`; the tray app fails in non-interactive contexts.

## Guardrail

- Do not expose Ollama to `0.0.0.0` on an untrusted network; use loopback + tunnel/Tailscale.
- Never put a real secret in the dummy `api_key`.
- Do not edit the default cloud model config when the task is only an alias.

## Kriteria selesai

- `/api/tags` and the deterministic chat reply both succeed through the alias.
- Route confirmed to the local provider (not a cloud fallback).
- Context length set and verified on both sides; tunnel lifetime explained to the user.
