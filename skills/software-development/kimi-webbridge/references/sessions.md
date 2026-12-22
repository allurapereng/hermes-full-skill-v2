# Sessions

## Sessions

**One task = one session, at most one working group.** Reading an existing page creates no group. The first new work page creates it; later new pages reuse it. A `session` collects every tab the task opens into one tab group, so the user sees a single group for "what the agent is doing right now". Pass it as a **top-level field** of the request body (not inside `args`).

- **Pick one session name at the task's start, put it on every command, and never switch mid-task — even across different sites.** Switching session names per site is the #1 cause of fragmented tab groups.
- When invoking platform CLIs within this task, set `KIMI_WEBBRIDGE_SESSION` to the same session name. It overrides platform defaults; nested commands leave cleanup to you. Standalone one-shot commands use their own session and clean only on success when lifecycle support exists.
- Name it after the **task**, not the site (`camping-research`, `phone-compare`). Use multiple sessions only for genuinely unrelated parallel tasks.
- `group_title` is the human-readable group label — write it in the user's language, on the **first** `navigate` of the task.
- Keep startup updates about the user's task; defer tab cleanup decisions to [Task completion](#task-completion), without an opening reminder about closing the group.

```bash
# First tab: set session + a human label (in the user's language)
curl -s -X POST http://127.0.0.1:10086/command \
  -d '{"action":"navigate","args":{"url":"https://www.kimi.com","newTab":true,"group_title":"K2.6 feature research"},"session":"k26-research"}'
# Another site, same task → same session → joins the same group automatically
curl -s -X POST http://127.0.0.1:10086/command \
  -d '{"action":"navigate","args":{"url":"https://www.moonshot.cn","newTab":true},"session":"k26-research"}'
```

### Task completion

Read `/status` at task start and again after a runtime upgrade or reconnect. New lifecycle tools are available only when `capabilities.tab_lifecycle` equals `1` (both daemon and extension support it). Ordinary tools remain available when the capability is absent.

With lifecycle support:

1. Keep the `workId` returned by browser tools for the current segment. All parallel workers share the session, but each must keep its own target tabId and pass it on page operations; the session current-page cursor is not worker-local. Platform CLI browser clients do this automatically. Only the coordinator finishes the segment after every worker has settled. If a CLI returned only business data, call `list_tabs` in that session after all workers settle to obtain the current `workId`.
2. Record findings and source URLs before finishing research. Use `mark_tab` with `keep:"deliverable"` when the live page is useful to the user (an application, form, editor, or requested page), and `keep:"handoff"` before waiting for login, confirmation, or a manual step. Users need not ask for these technical distinctions.
3. When research succeeds, call `finish_browser_work` with that segment's `workId`. It closes ordinary task-created pages, preserves existing user pages and handoffs, and releases foreground/deliverable pages from cleanup. Use `keep_group:true` only when the user requests the whole group. A later browser segment gets a new `workId`.
4. On stop, error, disconnect, or incomplete work, retain pages for recovery. Actual reuse resumes a handoff page; unrelated messages do not consume it.
5. An explicit user request to close the task's remaining temporary pages uses `close_session` with `mode:"explicit"`. It still excludes existing user pages. To close a specific user page, use `close_tab` only when that action is requested.

Check `success` and `failedTabs`; failed pages remain recorded for retry. A stale work ID closes nothing. Report actual closure counts. Finishing browser work does not end the chat.

Without the capability, keep the existing browser tools usable and leave pages open after ordinary completion. Do not send new lifecycle calls or use legacy `close_session` for automatic cleanup. For an explicit request to close task pages, legacy `close_session` remains available; verify remaining pages with `list_browser_tabs` because older extensions return only a count. Mention an upgrade only when needed to explain unavailable automatic cleanup.

