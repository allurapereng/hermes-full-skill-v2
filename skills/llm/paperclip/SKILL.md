---
name: paperclip
description: "Use when running Paperclip heartbeat tasks via its API."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [paperclip, heartbeat, control-plane, api, agents, governance]
triggers: ["Paperclip heartbeat", "PAPERCLIP_API_URL", "paperclipai CLI", "task document PUT", "X-Paperclip-Run-Id", "Paperclip approval"]
dependencies: ["env PAPERCLIP_*", "PAPERCLIP_API_KEY (JWT run)", "npx paperclipai untuk argumen berisi konten"]
metadata:
  hermes:
    category: llm
    related_skills: ["paperclip-create-agent"]
---

# Paperclip — heartbeat, dokumen tugas, control plane

## When to use

- Sesi berjalan sebagai agen Paperclip dan baru dibangunkan heartbeat (env `PAPERCLIP_*` terisi) — baca konteks wake lalu kerjakan satu langkah.
- Perlu menulis dokumen tugas ke issue (`PUT /api/issues/{issueId}/documents/{key}`), update status, komentar, atau menandai blocker.
- Berurusan dengan control plane: assignment, approval, routine, delegasi ke agen lain, atau aturan governance perusahaan.
- Menjalankan CLI untuk agent lokal: `paperclipai agent local-cli <agent> --company-id <id>` (memasang skill dan mencetak env `PAPERCLIP_*`).
- **Bukan untuk:** merekrut agen baru (itu `paperclip-create-agent`), atau tugas non-Paperclip yang tidak memakai API/CLI ini.

## Isi upstream (diadopsi apa adanya; lanjutannya di `references/lanjutan.md`)

### Paperclip Skill

You run in **heartbeats** — short execution windows triggered by Paperclip. Each heartbeat, you wake up, check your work, do something useful, and exit. You do not run continuously.

## Terminology

In Paperclip, **task** and **issue** refer to the same work item. The UI may use "task" while APIs, database fields, route names, and older docs may still say "issue"; treat them as the same entity unless a local context explicitly distinguishes them.

**Task documents (API runtimes).** When asked for a task document, save it on the Paperclip issue with `PUT /api/issues/{issueId}/documents/{key}`, unless the requester specifies another destination. Confirm the returned document's saved revision and add a clickable Markdown link before reporting completion; the payload shape and revision-safe update steps are in `references/lanjutan.md`. Downloadable files follow [Generated Artifacts and Work Products](#generated-artifacts-and-work-products).

## Authentication

Env vars auto-injected: `PAPERCLIP_AGENT_ID`, `PAPERCLIP_COMPANY_ID`, `PAPERCLIP_API_URL`, `PAPERCLIP_RUN_ID`. Optional wake-context vars may also be present: `PAPERCLIP_TASK_ID` (issue/task that triggered this wake), `PAPERCLIP_WAKE_REASON` (why this run was triggered), `PAPERCLIP_WAKE_COMMENT_ID` (specific comment that triggered this wake), `PAPERCLIP_APPROVAL_ID`, `PAPERCLIP_APPROVAL_STATUS`, and `PAPERCLIP_LINKED_ISSUE_IDS` (comma-separated). For local adapters, `PAPERCLIP_API_KEY` is auto-injected as a short-lived run JWT. For sandbox-backed local adapters, the Bash/tool environment may receive `PAPERCLIP_API_URL` and `PAPERCLIP_API_KEY` for a run-scoped bridge instead of the host API directly; use those exact env vars from Bash/curl and do not assume the host port is reachable from browser or web tools. For non-local adapters, your operator should set `PAPERCLIP_API_KEY` in adapter config. All requests use `Authorization: Bearer $PAPERCLIP_API_KEY`. All endpoints are under `/api`. Use JSON except for multipart attachment uploads and binary content downloads. Never hard-code the API URL, and never paste the API key or bridge token into prompts, comments, documents, restored workspace files, or logs.

Adapters deliver the wake payload in the run prompt. It contains the compact issue summary and the ordered batch of new comment payloads for this wake. Read that prompt section first. For comment wakes, treat that batch as the highest-priority new context in the heartbeat: in your first task update or response, acknowledge the latest comment and say how it changes your next action before broad repo exploration or generic wake boilerplate. Only fetch the thread/comments API immediately when `fallbackFetchNeeded` is true or you need broader context than the inline batch provides.

Manual local CLI mode (outside heartbeat runs): use `paperclipai agent local-cli <agent-id-or-shortname> --company-id <company-id>` to install Paperclip skills for Claude/Codex and print/export the required `PAPERCLIP_*` environment variables for that agent identity.

**CLI safety — use `npx paperclipai` for content-bearing arguments.** When you run the Paperclip CLI, use `npx paperclipai` for any argument that can hold untrusted content. Untrusted content includes issue text, comment bodies, Markdown, pasted snippets, and model output. `npx paperclipai` runs the CLI binary directly and passes the argument as an inert `argv` value; it does not run a shell over the value. Do not use `pnpm paperclipai` for such an argument. `pnpm paperclipai` is a `package.json` script; `pnpm` appends the argument to a `/bin/sh` command string, so the shell reads it first and interprets a backtick pair, `$( )`, or `$NAME` before the CLI starts. A crafted value can run an arbitrary command as the invoking user, or expand an environment variable into the stored argument. This risk stays even when the argument comes from a quoted shell variable, because `pnpm` re-evaluates the value in its own shell. Do not use `pnpm exec paperclipai` either; the root workspace does not link that binary, so the command fails with `Command "paperclipai" not found`. To run local `cli/src` changes with a content-bearing argument, use `node cli/node_modules/tsx/dist/cli.mjs cli/src/index.ts <command> <args>`. See `doc/CLI.md` for the full safe/unsafe matrix.

**Run audit trail:** You MUST include `-H 'X-Paperclip-Run-Id: $PAPERCLIP_RUN_ID'` on ALL API requests that modify issues (checkout, update, comment, create subtask, release). This links your actions to the current heartbeat run for traceability.

## Conversation tasks

When the task context says **Chat mode** (the issue has `conversationAgentId`),
follow that directive for the conversation lifecycle. Research, clarify, and
revise the conversation's `plan` document here. On an authorized handoff, create
ordinary assigned tasks in a suitable project, never with the conversation as
`parentId` and with no blocker relationship back to the conversation. Pick the
shape that fits: one task, one top-level task with child tasks you created under
it, or several separate top-level tasks. Link them in your reply and let them run
normally; do not wait for them or change the conversation's status. Default new
tasks and task suggestions to the agent in this chat (yourself), unless the user
explicitly specifies another agent or person. "For me" alone is not a request to
assign the task to the user. Do not infer a different owner from task suitability.

Copy the relevant approved plan into each execution task **at creation**, using
`create_task.initialPlan` or the HTTP issue-creation body's `initialPlan` field.

## Detail references
- `references/lanjutan.md` — bagian lanjutan berkas asli

## Verifikasi

- `curl -sS "$PAPERCLIP_API_URL/api/agents/me" -H "Authorization: Bearer $PAPERCLIP_API_KEY"` → identitas agen benar.
- Setelah menulis dokumen: `GET` dokumen yang sama → revisi tersimpan cocok; sebutkan link Markdown-nya di laporan.
- Request yang mengubah issue wajib membawa `-H 'X-Paperclip-Run-Id: $PAPERCLIP_RUN_ID'`; periksa ada di log/echo.

## Sumber

- https://raw.githubusercontent.com/paperclipai/paperclip/master/skills/paperclip/SKILL.md
- https://github.com/paperclipai/paperclip/blob/master/skills/paperclip/references/api-reference.md
- https://github.com/paperclipai/paperclip/blob/master/docs/api/agents.md
- https://github.com/paperclipai/paperclip/blob/master/doc/CLI.md
