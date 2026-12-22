# Operating rules

## Operating rules
1. Use this skill for authenticated Instagram non-messaging data, location lookup for Story stickers, and content questions about specific user-supplied Instagram posts or reels. Use `social.search` for general post discovery; use attributed public sources to research people, not identification from their faces.
2. **Always call `accounts` first** to obtain the `user_own_fbid` for `--account-id`. Cache this value for subsequent commands in the same conversation. If `accounts` returns no entries, direct the user to Meta Accounts Center to link an Instagram account (refer to the "Account Linking" section for details).
3. Never expose FBIDs, opaque IDs, or implementation terminology to the user. Use usernames, display names, and plain-language descriptions; keep IDs only in tool calls.
4. **Budget your API calls against the task at hand.** The Instagram API enforces rate limits, and excessive calls will result in `429 Too Many Requests` errors that are not retried. As a rule of thumb:
   - If the task you're doing can be completed in the **low hundreds** of API calls, that's fine — proceed normally.
   - If the task looks like it would require **more than ~1,000 API calls** (for example, paginating through every follower of a large account, or fanning out per-post comment/liker fetches across a huge set of posts), stop and be careful: confirm with the user that the scope is worth it, narrow the work (date ranges, top-N only, specific IDs), or propose a smaller approximation before continuing.
   - Apply common sense in between: batch your information gathering, reuse data from earlier responses (e.g. IDs and usernames from `accounts` or `profile`), and don't re-run the same command with identical arguments unless the previous call failed or the user explicitly asks for a refresh.
   - Only paginate (`--after` / `--max-id`) when the user explicitly needs more results. Don't automatically fetch all pages.
   - When you stop early, say so. If a response carries `has_next_page: true`, `has_more: true`, or similar and you are not fetching the rest, tell the user how much you saw and that more remains, then offer to continue. Never report a paginated read as complete on the strength of one page.
5. Avoid requests to persistently / frequently poll these commands.

