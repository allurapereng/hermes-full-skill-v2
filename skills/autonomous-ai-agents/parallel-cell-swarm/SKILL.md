---
name: parallel-cell-swarm
description: "Use when fanning out N isolated worker cells in parallel."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [agents, swarm, docker, parallelism, orchestration]
triggers: ["N isolated worker cells", "conductor cell swarm", "parallel docker cells", "port allocation flock", "out/result.json registry", "parallel-cell-swarm"]
dependencies: ["docker", "python3 (asyncio)", "flock/port lock", "work dir absolut"]
metadata:
  hermes:
    category: autonomous-ai-agents
    related_skills: ["agent-context-budget", "agent-task-splitter", "agent-bridge-queue"]
---

# Parallel cell swarm (conductor + isolated cells)

## When to use

- Pekerjaan terpecah jadi banyak unit independen yang masing-masing butuh state sendiri — satu target x satu metode, satu modul x satu cek, satu host x satu probe — dan menjalankannya dalam satu proses akan mencampur cookie, port, berkas temp, atau konteks model.
- Doktrin operator (bila ada di `~/.hermes/HERMES_SWARM.md`) adalah otoritas arsitekturnya; skill ini adalah prosedur kerja + jebakan yang benar-benar memakan waktu.
- Butuh hasil per sel yang bisa diaudit (`out/result.json`, `out/report.md`, `out/leads.json`, `poc/`, `logs/run.log`).
- Butuh isolasi penuh sehingga satu sel tidak bisa merusak sel lain (port, temp, cookie, model context).
- **Bukan untuk:** pekerjaan penalaran berurutan, batch `delegate_task` biasa yang muat dalam satu proses, atau fan-out tanpa isolasi state (pakai `agent-task-splitter`).


## Contract (what makes a swarm instead of a mess)

- **Conductor routes, never works.** It expands work items, holds a semaphore, collects
  `exit` + `out/result.json` + `out/leads.json`, enqueues leads up to the depth cap, writes
  `registry.json` atomically (`.tmp` + `os.replace`). It never parses a response body.
- **One cell = one method.** A cell that finds something else writes it to `out/leads.json` and
  exits. Pivoting mid-run produces two half-reports and no owner.
- **A cell always writes**: `out/result.json`, `out/report.md`, `out/leads.json`, `poc/`, `logs/run.log`.
  An empty cell is a data point; a silent cell is a mystery and must be quarantined.
- **Exit codes are part of the contract**: 0 clean/dead/confirmed/**likely**, 1 unreachable,
  2 auth failed, 3 tool error, 4 gate failed (report written, tagged UNVERIFIED). Treat `likely` as a
  success — mapping it to 4 turns ordinary clean runs into "failed" totals.

## Procedure

1. Build the cell image (base tools + runner). Keep the runner's env contract tiny and stable:
   `CELL_ID, CELL_TARGET, CELL_CLASS, CELL_METHOD, CELL_ENTRYPOINT, CELL_PORTS, CELL_WORK, CELL_TMP`.
2. Create the network once (`docker network create <net>`) and give containers
   `--add-host host.docker.internal:host-gateway` when they must reach host-side listeners.
3. Allocate ports **before** the semaphore, and register the block under `flock` so two conductors on
   one host cannot hand out the same block:
   ```python
   lo = 9000 + index * 40          # index from enumeration, not from acquire order
   with open("/run/<svc>/ports.lock", "a+") as fh:
       fcntl.flock(fh, fcntl.LOCK_EX); ...; fcntl.flock(fh, fcntl.LOCK_UN)
   ```
4. Run: `--rm --network <net> --cpus 1 --memory 1g -v <abs>/work:/cell -v <abs>/tmp:/tmp`.
5. Verify by reading the cells' files, never by the docker exit alone: `registry.json` totals,
   each `out/result.json` status/confidence, and `poc/` non-empty for anything claimed.
6. Stop: kill by container-name filter (`docker ps --filter name=cell-`), never `pkill`/`pgrep -f` on a
   shared box.

## Pitfalls (each one burned a run)

- **`-v` needs absolute host paths.** A relative path is parsed as a named volume and docker exits 125
  with `includes invalid characters for a local volume name`. Resolve the run dir with `.resolve()`.
- **The conductor's own `logs/` dir is not created by making `work/logs`.** Open the stdout/stderr file
  only after `mkdir -p <cell>/logs`, or `FileNotFoundError` aborts the whole gather before any cell runs.
- **`asyncio.gather` without return_exceptions hides nothing but also reports nothing** — wrap each cell
  so one crash cannot take the batch down, and count failures instead of raising.
- **OOB attribution needs two addresses, not one.** A listener on the host is reached by the *container*
  at `host.docker.internal:<port>`, but the payload you plant in the target must point at an address the
  *target* can reach (e.g. `http://127.0.0.1:<port>` for a host-side service, or the public IP). Keep
  them as separate env vars (`OOB_HOST` for querying hits, `OOB_PAYLOAD_BASE` for building payloads) and
  rewrite the model/plan output to the payload base. One address for both = zero callbacks while the
  listener is provably up.
- **Tag every callback with the cell.** Prefix the path/token with `hx<cell_id>-`; a listener that cannot
  tell you which cell fired is an allocation bug, not a listener bug.
- **LLM workers hit provider rate limits when spawned together.** Retry 429/5xx up to 5× honouring
  `Retry-After` (else exponential 4/8/16/32 s), and stagger spawns (`HERMES_LLM_STAGGER`). Read the
  first failure's JSON body — it is usually `429 Too Many Requests`, not a prompt bug.
- **Never execute a model-written path/URL unchecked.** Strip control characters, require a leading `/`,
  and drop any probe whose host differs from the target host. The model will occasionally emit newlines
  in a URL and the client fails with a URL-control-character error that looks like a target failure.
- **One shared FILE = one writer, or the edits silently revert.** Parallel sessions pointed at the same
  directory (not isolated cells) will each rewrite `server.py`/`app.js` from their in-memory copy, so an
  edit that verified green ten minutes ago is gone. Symptom: your insert is absent from the file, or the
  service keeps returning the old count while the source looks patched. Two habits prevent it: (a) before
  writing a shared file, list peer writer PIDs (`pgrep -f "<session-tag>"`, excluding your own) and wait
  until empty; (b) never trust "I patched it" — read the field back from the running service (`curl /api/...`),
  not from the file. When several agents must contribute to one file, hand each an idempotent installer
  (`if marker not in src: insert; backup; compile(src); restart; verify via API; exit 2 if the count is wrong`)
  and run them sequentially, never concurrently.
- **A hardcoded allow-list silently eats new entries.** A service that filters rows against a constant
  (`KODE_SAH = ["A","B",...]`) will drop anything inserted later and still answer `200` with the old
  length — the insertion looks like a no-op. Grep for the allow-list before concluding the write failed,
  and add the new key there as part of the same patch.
- **Static (repo) cells**: mount the tree `ro`, run with `--network none`, and give each cell one module.
  Pattern hits are leads for manual review, not findings — weight them (e.g. unchecked errors, denom from
  caller, native state changes) and only emit leads above the weight threshold.

## References

- `references/cell-patterns.md` — runner/result schema, OOB listener shape, LLM plan→execute→verdict
  prompts, and the port/registry table format that survives a re-run.

## Contoh

```bash
# 1) siapkan jaringan + hak volume absolut
docker network create cellnet
# 2) satu sel = satu container, port dialokasikan sebelum semaphore
docker run --rm --network cellnet --cpus 1 --memory 1g \
  -v "$PWD/work:/cell" -v "$PWD/tmp:/tmp" \
  -e CELL_ID=7 -e CELL_TARGET=10.0.0.9 -e CELL_METHOD=tls-probe \
  cellimage:latest
# 3) baca hasil, bukan exit code saja
python3 -c "import json;r=json.load(open('registry.json'));print(r['totals'])"
cat work/cell-7/out/result.json
```

Isi minimal `out/result.json`:

```json
{"cell_id": 7, "status": "confirmed", "confidence": 0.8, "evidence": ["logs/run.log"], "leads": []}
```

## Edge case

- Port block bentrok antar dua conductor di satu host -> kunci alokasi dengan `flock` pada berkas lock bersama sebelum acquire semaphore.
- `asyncio.gather` tanpa `return_exceptions` -> satu sel crash mematikan batch; bungkus per sel dan hitung kegagalan.
- `docker run` exit 125 dengan `includes invalid characters for a local volume name` -> path `-v` relatif; resolve ke absolut.
- Sel menganggur tanpa berkas keluaran = masalah (quarantine), bukan sukses.
- Rate limit penyedia LLM saat banyak sel spawn bersamaan -> retry 429/5xx dengan `Retry-After`, stagger spawn.
- Callback OOB tidak masuk padahal listener hidup -> alamat payload dan alamat listener tertukar; pisahkan `OOB_HOST` dan `OOB_PAYLOAD_BASE`.

## Kriteria selesai

- `registry.json` memuat total, status, dan keyakinan tiap sel; tidak ada sel tanpa berkas keluaran tanpa tanda quarantine.
- Setiap temuan `confirmed` punya bukti di `poc/` atau `logs/run.log`.
- Kontainer dihentikan lewat filter nama (`docker ps --filter name=cell-`), bukan `pkill`/`pgrep -f`.

## Sumber

- https://ma.ttias.be/docker-bridge-network-host-port-races/
- https://conductor-oss.github.io/conductor/devguide/ai/cookbook/agent-scatter-gather.html
- https://www.union.ai/blog-post/scale-ai-agents-workflows-across-containers-using-asyncio
