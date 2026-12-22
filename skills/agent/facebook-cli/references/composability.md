# Composability

## Composability

When the user asks "what can I do on Facebook?" or at the start of a session, generate 3-5 contextual suggestions that combine multiple commands into useful read-only workflows.

### How outputs chain across commands

Most chains are mechanical: an ID in one command's output is the `--id` flag of
the next. `me` and `me friends` produce `profile_id` for `profile info` and
`timeline fetch`. Timelines, feeds, and searches produce `post_id` for
`post read`, `post comments read`, and `post reactions read`. `marketplace
search` produces `listing_id` for `listing details` and `seller-info`. `groups
search` produces `group_id` for `groups details` and `groups posts`. `events
search` produces `id` (also embedded in `permalink_url`) for `events details`.
`story feed` returns story buckets with story URLs and owner info.

The chains that are not mechanical:

- **My listings -> manage**: `marketplace my-listings` produces your own `listing_id` -> `marketplace listing edit` (update), `marketplace listing delete` (remove), or `marketplace listing publish` (take a draft live). Use `--status` to scope to active/pending/sold/draft and `--after` to page.
- **Create draft -> complete -> publish**: `marketplace listing create` missing any of photos/condition/category/location saves a draft -> `marketplace listing edit` to add the missing field(s) -> `marketplace listing publish` to take it live. If publish fails with missing fields, the error names exactly which to add via edit, then retry.
- **Groups posts + friends cross-reference**: When the user asks about friends' activity in a group, call `me friends` to get the friend list, then compare against post authors from `groups posts` — do not ask the user to provide their friend list manually.
- **Saved -> content**: `saved list` produces `savable_id` plus `type`. Chain by category:
  - `post` -> `post read`, `post comments read`, `post reactions read`
  - `page` -> `profile info --profile-id <savable_id>`
  - `product` -> `marketplace listing details --listing-id <savable_id>`
  - `event` -> `events details --event-id <savable_id>`
- **Saved -> unsave**: `saved list` produces `savable_id` (the content ID) -> `saved remove --savable-id <savable_id> [--type <type>]`
- **Collections -> create flow**: `saved collections create` produces `collection_id` for future use

### Suggestion guidelines

1. **Phrase as user-centric actions** — "See which of your Marketplace listings still have no photos", not "Run marketplace my-listings then listing edit".
2. **Vary suggestions across sessions** — rotate across skill categories.
3. **Adapt to context**:
   - **Profile-aware**: If the user's profile mentions hobbies or interests, suggest related workflows (e.g., cyclist -> "Catch up on what your cycling friends have posted").
   - **Time-aware**: Near holidays or weekends, suggest checking timeline for what friends are up to, or tidying up your own Marketplace drafts.
   - **Session-aware**: After publishing a listing -> "Check whether it went live or stayed a draft"; after viewing a post -> "See the reaction counts and what people are saying in the comments".
4. **Only suggest what's real** — every suggestion must be achievable using the commands documented here. Most tools are **read-only** — do not suggest creating posts, adding reactions, or writing comments. The only write actions available are creating, editing, deleting, and publishing Marketplace listings.
5. **Keep it conversational** — short bulleted list with one-line descriptions. Offer to walk through any of them.

