---
name: teams-meeting-pipeline
description: 'Use when summarizing Teams meetings and Graph jobs.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: productivity
---

# Teams Meeting Pipeline

Use this skill whenever the user asks about Microsoft Teams meeting summaries, transcripts, recordings, action items, Graph subscriptions, or any operational question about the Teams meeting pipeline. Works in any language — the triggers below are examples, not an exhaustive list.

Everything operator-facing is a `hermes teams-pipeline` subcommand run via the terminal tool. There are no new model tools for this pipeline — the CLI is the surface.

## When to use this skill

The user is asking to:
- summarize a Teams meeting / extract action items / pull meeting notes
- check pipeline status, inspect a stored meeting job, or see recent meetings
- replay / re-run a stored job that failed or needs a fresh summary
- validate Microsoft Graph setup after changing env or config
- troubleshoot "meeting summary never arrived" or "no new meetings are ingesting"
- manage Graph webhook subscriptions (create, renew, delete, inspect)
- set up automated subscription renewal (see pitfall below)

Multilingual trigger examples (not exhaustive):
- English: "summarize the Teams meeting", "pipeline status", "replay job X"
- Turkish: "Teams meeting özetle", "action item çıkar", "toplantı notu", "pipeline durumu", "replay job"

- Bukan untuk: rapat Zoom/Google Meet, transkripsi audio lokal (pakai `whisper`), atau mengirim pesan Teams biasa (pakai connector Teams).

## Prerequisites

The `hermes teams-pipeline` CLI comes from the official `teams-pipeline` catalog plugin, which is opt-in and not installed by default. If `hermes teams-pipeline --help` fails with an unknown command, install it (profiles that had the old bundled `teams_pipeline` plugin enabled get it automatically on `hermes update`):

```bash
hermes plugins install teams-pipeline --enable
```

Then verify these are set in `${HERMES_HOME:-~/.hermes}/.env`:

```bash
MSGRAPH_TENANT_ID=...
MSGRAPH_CLIENT_ID=...
MSGRAPH_CLIENT_SECRET=...
```

If any are missing, direct the user to the Azure app registration guide at `/docs/guides/microsoft-graph-app-registration` — they need an Azure AD app registration with admin-consented Graph application permissions before the pipeline will work.

## Decision tree for common asks

- User asks "why didn't I get a summary for today's meeting?" → start with `list --status failed`, then `show <job-id>` on the relevant row. If the job doesn't exist at all, check `subscriptions` — the webhook may have expired (see pitfall below).
- User asks "is setup working?" → `validate`, then `token-health`, then `subscriptions`. If all three pass, request a test meeting and check `list` for a fresh row.
- User asks "re-run summary for meeting X" → `list` to find the job ID, `run <job-id>` to re-summarize (it does not re-send the summary: read it with `show <job-id>` and deliver it yourself). If it fails again, `show <job-id>` to inspect the error and `fetch --meeting-id` to dry-run the artifact resolution.
- User asks "add meeting X to the pipeline" → usually you don't — the pipeline is subscription-driven, not per-meeting. If they want a specific past meeting summarized, use `fetch` to pull transcript + `run` after a job is created.

## Critical pitfall: Graph subscriptions expire in 72 hours

Microsoft Graph caps webhook subscriptions at 72 hours and **will not auto-renew them**. If `maintain-subscriptions` is not scheduled, meeting notifications silently stop arriving 3 days after any manual subscription creation.

When the user reports "the pipeline worked yesterday but nothing is arriving today":
1. Run `hermes teams-pipeline subscriptions` — if it's empty or all entries show `expirationDateTime` in the past, that's the cause.
2. Recreate with `subscribe` as shown above.
3. **Set up automated renewal immediately** via `hermes cron add`, a systemd timer, or plain crontab. The operator runbook at `/docs/guides/operate-teams-meeting-pipeline#automating-subscription-renewal-required-for-production` has all three options. 12-hour interval is safe (6x headroom against the 72h limit).

## Other pitfalls

- **Transcript not available yet.** Teams takes some time after a meeting ends to generate the transcript artifact. `fetch --meeting-id` on a just-ended meeting may return empty. Wait 2-5 minutes and retry, or let the Graph webhook drive ingestion naturally.
- **Delivery mode mismatch.** If summaries are produced (`list` shows success) but nothing lands in Teams, check `platforms.teams.extra.delivery_mode` and the matching target config (`incoming_webhook_url` OR `chat_id` OR `team_id`+`channel_id`). The writer reads these from config.yaml or `TEAMS_*` env vars.
- **Graph app permissions.** A token acquires cleanly (`token-health` passes) but Graph API calls return 401/403 when permissions were added but admin consent wasn't re-granted. Have the user revisit the app registration in the Azure portal and click "Grant admin consent" again.

## Jebakan

- Subscription Graph mati setelah 72 jam dan tidak diperpanjang otomatis; gejala: "kemarin jalan, hari ini sepi".
- `run <job-id>` hanya meringkas ulang; tidak mengirim ke Teams — kirim sendiri hasil `show`.
- Transcript belum tersedia 2–5 menit setelah meeting; `fetch --meeting-id` bisa kosong.
- `token-health` lolos tetapi Graph 401/403 = admin consent belum diberikan ulang.
- `--notification-url` harus HTTPS publik; `client-state` harus sama dengan yang didaftarkan.
- Ringkasan sukses di `list` tetapi tidak sampai ke Teams = `delivery_mode` dan target (`incoming_webhook_url` / `chat_id` / `team_id`+`channel_id`) tidak cocok.
- `list` hanya menampilkan job tersimpan; meeting yang tidak pernah masuk pipeline tidak akan muncul.

## Alur kerja

1. Pastikan plugin aktif: `hermes teams-pipeline --help`; jika tidak dikenal, `hermes plugins install teams-pipeline --enable`.
2. `validate` → `token-health` → `subscriptions` → `list`. Hentikan di langkah pertama yang gagal dan perbaiki penyebabnya.
3. Job gagal: `list --status failed` → `show <job-id>` → `fetch --meeting-id <id>` (dry-run) → `run <job-id>`.
4. `run` tidak mengirim ringkasan; baca dengan `show <job-id>` lalu kirim sendiri ke kanal yang diminta.
5. Subscription: buat ulang dengan `subscribe`, lalu pasang `maintain-subscriptions` tiap 12 jam lewat cron/systemd.
6. Setelah perubahan env/permission, ulangi `validate` + `token-health` dan kirim satu meeting uji.

## Perintah nyata

```bash
hermes plugins install teams-pipeline --enable
hermes teams-pipeline validate
hermes teams-pipeline token-health
hermes teams-pipeline token-health --force-refresh
hermes teams-pipeline subscriptions
hermes teams-pipeline list --status failed
hermes teams-pipeline show <job-id>
hermes teams-pipeline fetch --meeting-id <id>
hermes teams-pipeline run <job-id>
hermes teams-pipeline subscribe \
  --resource communications/onlineMeetings/getAllTranscripts \
  --notification-url https://<your-public-host>/msgraph/webhook \
  --client-state "$MSGRAPH_WEBHOOK_CLIENT_STATE"
hermes teams-pipeline maintain-subscriptions --dry-run
hermes teams-pipeline renew-subscription <sub-id> --expiration <iso-8601>
```

## Related docs

Point the user to these when they need more depth than this skill covers:
- Azure app registration walkthrough: `/docs/guides/microsoft-graph-app-registration`
- Full pipeline setup: `/docs/user-guide/messaging/teams-meetings`
- Operator runbook (renewal automation, troubleshooting, go-live checklist): `/docs/guides/operate-teams-meeting-pipeline`
- Webhook listener setup: `/docs/user-guide/messaging/msgraph-webhook`

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/command-reference.md` — Command reference

## Sumber

- https://learn.microsoft.com/en-us/graph/change-notifications-overview — cara kerja webhook Graph dan batas 72 jam.
- https://learn.microsoft.com/en-us/graph/api/resources/subscription?view=graph-rest-1.0 — field `subscription` dan `expirationDateTime`.
- https://hermes-agent.nousresearch.com/docs/user-guide/messaging/teams-meetings — setup pipeline Teams di Hermes.
- https://hermes-agent.nousresearch.com/docs/guides/operate-teams-meeting-pipeline — runbook operator dan perpanjangan subscription.
