# Profile workers & model routing (single-door provider)

## 1. Run a profile as a worker

```bash
hermes --profile <name> -m "<model-id>" -z "<task>" --yolo
```

- `--profile` selects the isolated instance (own config, skills, memory, `state.db`).
- `-m` overrides the model for that run only; omit it to use the global default.
- Verified: the process prints the answer and exits; a timeout means it is still
  running (kill by PID, never by pattern — the pattern also matches your own shell).

## 2. Why a panel shows "0 working"

Every profile has its own store: `~/.hermes/profiles/<name>/state.db`.
The gateway and any UI that reads `session.list` / `~/.hermes/state.db` see only the
**default** profile. So an office panel can display zero active agents while ten
profiles are working in the background.

Consequences:

- Do not "fix" it by running all work under the default profile — that collapses the
  command chain and the per-role SOUL.
- Do not conclude the agents are broken. Check the orchestrator's own log/status first.
- Fix the display: publish a status file the UI reads, or have the bridge emit events
  from it.

## 3. Orchestrator pattern (N profiles per job)

- One job id (UTC `YYYYmmdd-HHMMSS`), one log file per agent, one summary JSON.
- 4 workers in parallel is safe; each worker is an independent `hermes` process.
- Write shared status atomically (`tmp` + `os.replace`) so a reader never sees half a file.
- Expose it on loopback with a tiny stdlib server:
  `POST /kerja {tugas, agents}` → `202 {job}` · `GET /status` → current workers ·
  `GET /riwayat` → last N summaries. Put it behind the same gate as the panel.
- Only the summary goes to the owner's chat; full transcripts stay on disk.
- Route per role (cheapest sufficient model), not one model for every agent.

Verify a job actually worked by reading the per-agent log and the artifact the agent
was told to write — a "done" summary without an artifact is a self-report, not a result.

## 4. Model routing (river.ai, the single door)

`GET /v1/models` (same key as `config.yaml`) is the source of truth — never route from
memory. Verified ids:

| id | use | quirk |
|---|---|---|
| `deepseek-ai/DeepSeek-V4.1-Flash` | default: execution, code, tool use | also live as `...-Flash-1017`; set the one the owner named |
| `GLM-5.3` | deep reasoning, audits, long reports | reasoning consumes the budget: with small `max_tokens` the `content` comes back **empty**. Budget ≥2000. Slow (60–120 s) |
| `zai-org/GLM-5.3-Flash` | cheap fast checks | the Flash variant DOES need the `zai-org/` prefix |
| `Qwen/Qwen3.8-27B-FP8` | classification, short summaries, routing | keep prompts short |
| `moonshotai/Kimi-K3.1-Pro` | long-context research, corpora | slowest |
| `nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-NVFP4` | vision: screenshots, UI, images | weak on long text |

Name traps: `zai-org/GLM-5.3` answers `Model not found` — the plain id is `GLM-5.3`.
An "empty answer" from GLM is a token-budget symptom, not a dead model: retry with a
larger budget and read `reasoning_content` to confirm it ran.

Rule: pick the cheapest model that is sufficient; escalate to GLM/Kimi only for deep
reasoning or long context; use the VL model for pixels and never for text-heavy work.

## 5. Commands

```bash
hermes config get model                        # default model + provider + base_url
hermes config set model.default "<id>"         # change default via CLI
hermes -m "<id>" -z "Jawab: OK"               # per-run override; proves the id works
hermes fallback list                           # must be empty under a one-provider policy
printf 'y\n' | hermes fallback clear          # non-interactive confirm
```

Prefer `hermes model` / `hermes config get model` over pasting keys into a shell: the
key belongs in `config.yaml`/`.env`, never in argv, logs, or chat.
