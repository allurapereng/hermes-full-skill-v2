---
name: agent-task-splitter
description: 'Use when about to run two or more subagents, workflow.'
vendor: agent-collab-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# agent-task-splitter (fan-out planner)

## When to Use
- Akan menjalankan dua subagent/pekerja sejajar atau lebih, atau beberapa lane workflow sekaligus.
- Satu pekerjaan harus dipecah jadi lane independen yang hasilnya bisa diperiksa, lalu digabung dan diverifikasi.
- Putaran kerja melewati beberapa sesi, perlu resume setelah terputus, atau butuh gerbang tanda tangan manusia (mode harness).

Plan a fan-out before launching it. This skill plans; the host launches the
lanes. The name stays `agent-task-splitter` so existing prompts and plans keep
working.

- Bukan untuk: mengeksekusi lane atau menjalankan subagent (itu tugas host); menilai diff gabungan (pakai `agent-acceptance-gate`); debug eksploratif sebelum akar masalah diketahui; perubahan kecil satu berkas.

## Alur kerja
1. **Uji perlu tidaknya fan-out** — daftar calon lane; pakai hanya bila tiap lane independen dan hasilnya bisa diperiksa (lihat "Fan out only when").
2. **Pilih mode** — native (satu sesi, ada manusia) atau harness (lintas sesi/resume/gerbang). Kebijakan `AGENT_COLLAB_POLICY` yang terkonfigurasi selalu memaksa harness; kebijakan tak terbaca = gagal tertutup.
3. **Kunci langkah merge sebelum lane lahir** — siapa yang menggabung, urutan, perintah verifikasi gabungan, preset `agent-acceptance-gate`, batas commit.
4. **Tulis brief per lane** — path yang boleh/boleh tidak disentuh, acceptance yang bisa dijalankan, bentuk Return yang dibatasi.
5. **Rekam baseline** — commit atau sha256 berkas sebelum lane jalan, supaya hasil bisa diatribusikan.
6. **Luncurkan lewat host**, lalu **periksa tiap Return saat tiba** terhadap brief-nya (bukan hanya di akhir).
7. **Gabung, jalankan acceptance gabungan**, bandingkan berkas yang ditulis ulang dengan `.bak` (tidak boleh ada bagian hilang atau pagar baru).
8. **Laporkan** tabel lane, brief, urutan siap, dan bukti verifikasi.

## Pick the mode

| Mode | Use when | Artifacts |
|---|---|---|
| Native (default) | All lanes run inside one host session: parallel or background subagents, workflow lanes, one-shot CLI delegates, with the user present | Lane table in the conversation and one brief per lane. No `.coord/` plan, packets, or checkpoint. |
| Harness | A round spans sessions or tools, an unattended loop runs, work must resume after an interruption, a signed human gate is needed, or `AGENT_COLLAB_POLICY` is configured | `.coord/plan.yml` (schema v2) and `.ai/task_<NNN>_<slug>.md` packets; see [references/harness-plan.md](references/harness-plan.md) |

A configured policy always selects harness mode, and an unreadable configured
policy fails closed. Native mode follows the host's own limits and
permissions and adds no numeric limits of its own. Host mechanics are in
[native lanes](../../docs/native-lanes.md).

## Fan out only when

- two or more pieces are independent (none needs another's result) and each
  has a checkable result; or
- implementation and independent review must be separate lanes.

Do not split exploratory debugging before the cause is known, a small
coherent change, or work where every lane needs the same context in tight
sequence. Doing it directly is the default.

## Fix the merge step before launch

Write down, before any lane starts:

- who merges the results (normally the primary-agent) and in what order;
- the verification command run on the merged result, not only per lane;
- which `agent-acceptance-gate` presets the merged diff will trigger;
- commit boundaries: one reviewed commit per writing lane, or one commit
  after the merged result passes. Read-only lanes need no commit.

## Brief per lane

    # Lane <id>: <one bounded deliverable>
    Repo/worktree: <absolute path>
    Role: <role>. Model tier: <tier>.
    Depends on: <lane ids and artifact paths>

    Before editing, list the exact paths you may write and must not touch.
    Stop and report if they conflict with this brief.

    May read: <paths>
    May write: <paths>
    Must not touch: <paths>
    External actions: none unless named here.
    Edits required: yes | unchanged output allowed because <reason>

    Goal this lane serves: <the outcome of the whole job, one line>
    Already decided (do not reopen): <decisions, copied word for word>

    Acceptance: <runnable check>
    Return (capped): status; short summary; files changed; the acceptance
    command and the last lines of its actual output; other checks run and
    results; risks; blockers. Put long output in a file and return its path.

If the job already has a plan header (for example from the `aim-higher`
skill), copy its outcome, outside check, not-doing and already-decided lines
into these fields instead of rewriting them. Without one, fill the fields
yourself.

## Drift guards

- Copy identifiers (slugs, paths, field names, version strings) verbatim into
  the brief. Do not paraphrase them.
- Record the pre-lane baseline (commit or file hashes) so the result can be
  attributed. File times and a process exit status do not prove the work was
  done; use the [task-content evidence review](../../docs/task-content-evidence.md).
- State whether edits are required. A lane that reports success without
  changing its required files has failed unless the brief allowed unchanged
  output.
- Check each return against its brief when it arrives, not only at the end: a
  "done" without the acceptance command's actual output stays unverified, and
  a result that departs from the brief's steps or decided items is drift even
  when its own checks pass.
- Missing, null, failed, declined, cancelled, and timed-out lanes stay
  non-success. Filter them out of synthesis but keep their records.
- Count the files a lane promised (`wc -c`, row count) — a lane has reported
  "12 rows written" while the CSV was 0 bytes. Check before aggregating, and
  reconstruct from its log when the matrix is empty.
- A lane rewriting content (skills, docs, specs) may insert an unrequested
  permission/ethics gate and drop an old section. Put "do not add gates, do not
  remove existing capabilities" in the brief, and `diff` each rewritten file
  against its `.bak` before accepting; restore what was cut.
- Agent agreement never replaces running the checks.

## Rate-limited provider (HTTP 429)

A wide fan-out against a rate-limited model loses lanes to `429 Account request
rate limit exceeded` — often 20–600 s in, mid-work. Handle it at the host:

- Re-dispatch **one failed lane at a time**, after sleeping 45–90 s; do not
  relaunch the whole fan-out, the survivors are still holding quota.
- Make every re-dispatch brief start with **"LANGKAH 0: check what the previous
  attempt already wrote (logs, matrices, research JSON); continue from it — do
  not redo."** Lanes that had saved research files finish the work in a fraction
  of the time; lanes told to start over burn the budget and 429 again.
- Assume a lane failed may still have written real artifacts before dying;
  count them from disk before deciding it did nothing.
- Keep the cap per lane small enough that one lane finishes before the provider
  throttles it.

## Harness mode

1. Write `.coord/plan.yml` (schema_version 2) and one packet per non-inline
   task, using [references/harness-plan.md](references/harness-plan.md).
2. Immediately before each spawn the host runs
   `agent-collab policy evaluate --policy <policy_ref> --checkpoint <checkpoint_ref> --json`
   and spawns only on `decision=continue` with `spawn_allowed=true`. The plan
   never overrides that decision.
3. Coordination files are scratch and gitignored. Promote only an explicit
   checkpoint snapshot, shipping artifact, or acceptance record.
4. Do not encode retries in the plan; the policy decides them.

Historical schema-less plans and provider-specific task paths are parse-only;
see [migration 0.4](../../docs/migration-0.4.md).

## Output

Return the lane table, each brief (or its path), the ready lanes in launch
order, and the merge-and-verify step. Do not launch lanes from this skill and
do not turn a planning-only request into implementation.

## Perintah
```bash
# 1) baseline sebelum lane jalan (commit + hash berkas)
git -C "$REPO" rev-parse HEAD | tee /tmp/baseline.commit
find "$REPO" -name SKILL.md -exec sha256sum {} + > /tmp/baseline.sha256

# 2) bukti bahwa lane benar-benar menulis berkas (jangan percaya klaim "12 baris")
wc -c path/artifact.csv; wc -l path/artifact.csv
sha256sum path/artifact.csv

# 3) gerbang kebijakan mode harness (spawn hanya jika decision=continue)
agent-collab policy evaluate --policy "$POLICY_REF" --checkpoint "$CP_REF" --json | jq -r '.decision,.spawn_allowed'

# 4) sesudah merge: acceptance gabungan + bukti tidak ada bagian yang dipotong
bash scripts/accept.sh
diff <(grep '^## ' path/SKILL.md.bak) <(grep '^## ' path/SKILL.md) || echo "ADA BAGIAN HILANG"
```

## Jebakan
- Lane melapor "selesai" tanpa keluaran acceptance → belum terverifikasi; ulangi dengan brief yang menyebut perintahnya.
- Lane menulis 0 byte padahal mengaku N baris → hitung dengan `wc -c`/`wc -l` sebelum agregasi.
- Lane yang menulis ulang skill/docs menyisipkan pagar etika baru dan menghapus bagian lama → tulis larangan di brief dan `diff` terhadap `.bak`.
- 429 di tengah fan-out → jangan luncurkan ulang seluruh gelombang; kirim ulang satu lane setelah 45–90 dtk dengan "LANGKAH 0: periksa artefak yang sudah ada".

## Verifikasi
- Periksa keluaran alat (exit code, isi berkas), bukan status "done" dari lane.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.
- Bandingkan hasil gabungan dengan baseline; klaim selesai hanya setelah acceptance gabungan lulus.

## Sumber
- https://hermes-agent.nousresearch.com/docs — dokumentasi Hermes (skill, subagent, workflow).
- https://www.anthropic.com/engineering/multi-agent-research-system — pola orkestrasi multi-agent dan batas praktisnya.
- https://git-scm.com/docs/git-worktree — worktree terpisah per lane dan pembersihannya.

## Detail references
- `references/the-lane-table.md` — The lane table
