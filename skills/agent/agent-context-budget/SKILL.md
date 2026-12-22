---
name: agent-context-budget
description: Use when launching parallel subagents or hitting caps.
vendor: agent-collab-skills
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: agent
---

# agent-context-budget

Keep the primary session small while lanes do the reading and writing. There
is no second budget source: native mode follows the host's limits and the caps
written into each brief; harness mode takes every number from the policy
referenced by the current `TaskCheckpoint`. The "roughly 2 KB" in the
description says when to use this skill; it is not a limit.

Do not use this skill to summarize away unresolved failures, human decisions,
raw scientific evidence, or security findings.

## When to use

- Launching parallel or background subagents, or a round that will span sessions/tools or must resume.
- Primary session context is filling (many file reads, long logs, big diffs) and you need a smaller packet plus a fresh-session primer.
- You need to decide model tiers, return caps, and how many lanes may be in flight under a recorded policy.
- Bukan untuk: pekerjaan satu perintah tunggal yang bisa dijalankan langsung di terminal, atau merangkum kegagalan/keputusan manusia/bukti keamanan supaya "muat" — itu dilarang.

## Alur Kerja

1. Cek mode: `AGENT_COLLAB_POLICY` diset (harness) atau host-native. Harness → validasi policy + checkpoint sebelum spawn apa pun.
2. Tulis setiap brief dengan **batas balasan** (status, ringkasan pendek, berkas, cek, risiko, blocker); keluaran panjang ke berkas, lane mengembalikan path.
3. Pilih tier model sebelum launch: murah untuk lane mekanis, kuat untuk review/verdict/akar masalah/keamanan. Jangan tukar diam-diam setelah gagal.
4. Sebelum spawn & sesudah tiap hasil: `policy evaluate`; patuhi `continue`/`checkpoint`/`stop` dan `spawn_allowed`.
5. Saat checkpoint: tulis `.coord/context_<NNN>.md`, `.coord/session_primer.md`, dan checkpoint; jangan spawn selama gate tertunda.
6. Untuk tindak lanjut, lanjutkan lane yang sudah memegang konteks; jangan mulai lane baru.
7. Sebelum konteks habis: primer sesi baru berisi goal, state, keputusan + siapa, pertanyaan terbuka, path bukti, langkah berikut.

## Before launching lanes

- Put a return cap in every brief: status, short summary, files changed,
  checks run, risks, blockers. Long output goes to a file and the lane returns
  the path. Raw logs, transcripts, and full diffs never come back inline.
- Reading lanes return conclusions with `file:line` references, not file
  dumps. Name exact files and line ranges in the brief.
- Choose model tiers before launch: a cheap tier for mechanical lanes (pattern
  edits, scaffolds, bulk reads), a strong tier for review, verdicts,
  root-cause analysis, security, and governance. Never switch a lane's model
  silently after a failure.
- Background lanes notify on completion. Keep working and read the result
  then; do not poll.
- For a follow-up, continue the lane that already holds the context instead
  of starting a fresh one.

Host mechanics (parallel calls, background runs, per-lane model, return
schemas) are in [native lanes](../../docs/native-lanes.md).

## What goes into a brief

Only decision-relevant material:

- goal and acceptance contract;
- explicit files and tools in scope;
- direct evidence paths;
- current recorded human decisions;
- relevant interfaces or schemas.

Keep raw logs and complete artifacts at their paths. Include a short failure
excerpt only when the next action needs it.

## Before context runs out

Write a fresh-session primer: goal, current state, decisions and who made
them, open questions, evidence paths, next step. Keep unresolved failures,
human decisions, and security findings visible. Compaction changes the active
context, not cumulative usage or failure history.

## Durable decisions (formerly agent-shared-memory)

Memory output is proposal-only. Repository state, current evidence, and
recorded human decisions outrank memory; recall systems are optional caches.
Native mode may write a proposal file and nothing else under `.coord/`;
applying an approved proposal needs the signed approval of harness mode.

- Write a proposal to `.coord/memory-proposals/<proposal-id>.json` with an
  immutable `action` (operation, target_ref, summary, evidence_refs).
- Supersede, archive, and delete need a specific `target_ref`. A proposal
  with no evidence refs stays pending.
- Only an explicit human approval, recorded with actor, decision, timestamp,
  rationale, affected action hash, and trusted-host HMAC authorization, lets a
  proposal be applied. Decline, timeout, and revise are not approval.
- Applying appends one new event to `.coord/memory.yml`.
  It never edits an existing event; a resolution, correction, or
  supersession is a new append-only event.
- Never report an unapproved proposal as a canonical decision. Delegated
  executors never receive the signing key.

Full schema and apply rules:
[references/coord_memory_schema.md](references/coord_memory_schema.md).

## Perintah Nyata

```bash
# 0. Mode + sumber angka (harness hanya kalau env diset)
echo "policy=${AGENT_COLLAB_POLICY:-<none: native mode>}"

# 1. Harness: validasi lalu evaluasi sebelum spawn
agent-collab policy validate --policy "$AGENT_COLLAB_POLICY" --json
agent-collab checkpoint validate --checkpoint .coord/checkpoint.json --json
agent-collab policy evaluate --policy "$AGENT_COLLAB_POLICY" \
  --checkpoint .coord/checkpoint.json --json \
  | jq '{decision, spawn_allowed, checkpoint_required, reasons}'

# 2. Ukur ukuran packet/prompt yang akan dikirim (bytes, bukan perkiraan)
wc -c .coord/packets/*.md .coord/session_primer.md 2>/dev/null
du -sh .coord

# 3. Cek apakah hasil lane kebesaran sebelum masuk konteks utama
wc -l logs/lane-*.log | sort -n | tail -5
head -3 logs/lane-*.log        # ringkasan saja; sisanya tetap di path

# 4. Tulis primer baru sebelum konteks habis (5 bagian wajib)
ls -la .coord/context_*.md .coord/session_primer.md 2>/dev/null

# 5. Proposal memori tanpa approval = pending, jangan diterapkan
ls .coord/memory-proposals/*.json 2>/dev/null && \
  jq -r '.status // "pending"' .coord/memory-proposals/*.json
```

## Harness mode

Applies when `AGENT_COLLAB_POLICY` is configured, or a round spans sessions or
tools, runs unattended, or must resume.

1. Validate:

       agent-collab policy validate --policy <policy-ref> --json
       agent-collab checkpoint validate --checkpoint <checkpoint-ref> --json

2. Record the observed metrics in the checkpoint. Never estimate a lower
   number to fit the policy.
3. Before each child spawn and after each returned result, run:

       agent-collab policy evaluate \
         --policy <policy-ref> \
         --checkpoint <checkpoint-ref> \
         --json

4. Obey the decision:
   - `continue` with `spawn_allowed=true`: build the bounded packet.
   - `checkpoint`: write the checkpoint and primer. A v2 slice with
     auto_continue advances atomically under the same goal; v1 returns
     control. For a v2 action-scope `context_compaction_required`, do local
     context maintenance without asking for renewed approval: keep full
     artifacts, acceptance evidence, failures, and authorization; build a
     smaller linked packet or use native compaction; record measured sizes;
     re-evaluate. Do not spawn or advance a slice while this gate is pending.
   - `stop` or `spawn_allowed=false`: do not spawn. Respect the v2 scope; an
     exhausted action still allows safe primary-agent diagnosis.
5. A configured but unreadable policy stops the run. If the harness package is
   unavailable, do not start an autonomous loop; prepare packets for
   human-controlled execution instead.

Multi-cycle loop rules (retry counting, failure identity, no-progress cycles)
are in [references/harness-loop.md](references/harness-loop.md).

Outputs (scratch by default): `.coord/context_<NNN>.md` (shape in
[references/harness-loop.md](references/harness-loop.md)),
`.coord/session_primer.md`, and the updated checkpoint. Promote a checkpoint
snapshot only when the repository needs it for resume, shipping, or
acceptance evidence. Agent boundaries do not imply commits.

## Jebakan

- **Spawn tanpa evaluasi policy.** Satu `policy evaluate` sebelum spawn dan sesudah tiap hasil; `spawn_allowed=false` berarti jangan spawn — bukan "sekali lagi saja".
- **Menaksir metrik rendah agar muat policy.** Metrik yang tercatat harus terukur; policy yang tak terbaca menghentikan run (fail-closed).
- **Batch barrier / polling.** Lane latar mengabari saat selesai; lanjut kerja, jangan pingsan menunggu.
- **Mengirim isi berkas/log/diff utuh ke konteks utama.** Batas balasan berlaku di tiap brief; detail tetap di path, lane mengembalikan `file:line`.
- **Menukar tier model diam-diam setelah gagal** atau mengulang retry tanpa jejak.
- **Memangkas kegagalan, keputusan manusia, temuan keamanan** supaya "ringkas". Itu tepat hal yang harus tetap terlihat.
- **Melanjutkan dengan lane baru** padahal lane lama masih pegang konteks — membuang konteks dan menambah beban.
- **Menerapkan proposal memori tanpa approval bertanda tangan** atau melaporkannya sebagai keputusan kanonik.
- **Menganggap kompaksi mengubah riwayat pemakaian.** Kompaksi hanya mengubah konteks aktif; total pemakaian & kegagalan tetap terhitung.

## Invariants

- Policy values have one machine-readable source; the stricter of the policy
  and the host's native limit wins.
- Reserve capacity for required independent review.
- No silent retry, model switch, context discard, or result truncation. A
  capped return that points to the full output is not truncation.
- Missing evidence is reported as missing. A decline, cancellation, timeout,
  error, or `null` result remains non-success.
- Recall systems may suggest context; they never override repository state or
  recorded human decisions.

## Verifikasi

- Bandingkan ukuran packet sebelum/sesudah dengan `wc -c`; klaim "lebih kecil" harus angka.
- Uji satu kasus salah: set `spawn_allowed=false` (atau policy tak terbaca) → tidak boleh ada spawn dan alasannya tercatat.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/WenyuChiou/agent-collab-skills — upstream skill + harness `agent-collab` (policy/checkpoint/decision).
- https://github.com/WenyuChiou/agent-collab-skills/blob/main/docs/public-harness-contract.md — kontrak policy, `PolicyDecision`, mode native vs harness.
- https://docs.anthropic.com/en/docs/build-with-claude/context-windows — perilaku context window & kompaksi pada host.
- https://www.anthropic.com/engineering/building-effective-agents — pola orkestrasi/percabangan subagent yang hemat konteks.
