# Add to your Spotify (personal, optional)

## Add to your Spotify (personal, optional)
When the user explicitly asks to put a generated episode on their Spotify, use
`podcast-helper save-to-spotify` to add it to the user's **own** Spotify account. This is a personal
save to the user's own Spotify library/show — it is NOT the public/subscribable RSS feed publishing
described above, and does not use `podcast-helper --publish`. Only do this on an explicit request; do
not offer it proactively.

Run the upload through `podcast-helper` (not the raw `save-to-spotify` CLI): the helper uploads via the
bundled `save-to-spotify` CLI **and** records the resulting Spotify show link into the podcast catalog so
it shows up on the library podcasts page. See `references/save-to-spotify.md` for the underlying CLI,
the connect flow, and rules.

1. **List shows / check connection:** run `save-to-spotify --json shows` — it lists existing shows and
   confirms Spotify is connected. If it fails with a token / "not connected" error, tell the user to
   connect Spotify in **Settings → Connections → Spotify** (the shared Spotify connection), then retry.
   This tool has no `auth` subcommands or connect link. Ask the user whether to reuse an existing show
   or create a new one; don't silently pick.
2. **Upload + record** with `podcast-helper` (confirm title, target show, and summary with the user
   first — this writes to their account). The helper reads the audio/title/cover from the podcast catalog by
   slug; pass a cover only to override (must be JPEG/PNG ≤ 1 MB — convert `.webp`/other formats first):
   ```sh
   podcast-helper save-to-spotify \
     --slug {slug} \
     [--show-id <id> | --new-show "<show title>"] \
     [--title "{title}"] [--summary "{description}"] [--image {cover}]
   ```
   Returns JSON with `episode_id`, `episode_uri`, `spotify_show_id`, and `spotify_show_url`.
3. **Wait for readiness:** `save-to-spotify --json episodes status <episode-id> --wait` (use the
   `episode_id` from step 2). Processing is server-side and takes a few minutes; a returned
   `episode_uri` means it was accepted. If it stalls in `NOT_READY` (Spotify occasionally 503s), it's a
   Spotify-side delay — tell the user it's processing and retry later rather than polling indefinitely.
4. Tell the user it's on their Spotify and may take a few minutes to appear in the app. Because the show
   link is now recorded, the Spotify option on the podcasts library page will link to their show. Refer
   to the show and episodes by title and summarize readiness in plain language. Spotify show IDs,
   episode IDs, and `spotify:show:` / `spotify:episode:` URIs are internal CLI handles: use them for
   subsequent commands, but never include them in a user-facing response.

For deletion, use the raw `save-to-spotify` CLI, not `podcast-helper`, `spotify-api`,
`podcasters.spotify.com`, or `creators.spotify.com`. Start with `save-to-spotify --json shows`, resolve
the requested show by title, and inspect it with `shows get <show-id>`. Use
`episodes --show-id <show-id>` followed by `episodes delete <episode-id>` to remove one episode. To
remove the entire show, confirm that all its episodes will be deleted and run `shows delete <show-id>`;
that command removes the episodes too. Treat `{"status":"deleted"}` as accepted, then poll the relevant
`shows` or `episodes --show-id` inventory for up to 60 seconds. Confirm deletion only after the item is
absent; otherwise tell the user Spotify is still propagating the accepted deletion and do not repeat it.
Deleting the Spotify copy does not delete local audio or an RSS feed. See
`references/save-to-spotify.md` for the full command flow.

