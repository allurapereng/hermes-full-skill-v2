# Reading pages

## Reading pages

Start with `snapshot` for structure and actionable `@e` refs. Copy refs as opaque strings: they stay bound to the same DOM nodes, not to a replacement with the same name. Refresh the snapshot after navigation or a stale-ref error. Use `find(query)` then `snapshot(ref)` to narrow a large page.

For bounded text, call `snapshot` with `format:"aria"` and `max_chars` (1–60000, default 60000). If `truncated:true`, pass `next_cursor` as `cursor` with `format:"aria"` and without `ref`; concatenate `tree_text` chunks without extra separators. Continuations read the saved observation, not later page edits. Restart the snapshot if the cursor expires.

Use `read_page({})` for the main document's text; omit `frame`. The main document may be an empty shell around an embedded document, so inspect `snapshot.frames` when the expected content is absent. A `complete:false` result is partial, not proof the rest of the document is empty. Follow its `note`; when `nextStart` is supplied, pass it as `start` to continue. Dynamic pages may change between scans; do not keep scanning an endless feed to try to finish it.

**Embedded documents:** top-page refs and DOM actions do not reach into iframes. Use a `frame` handle from `snapshot.frames` with `read_page`, e.g. `{"frame":"#f1"}`. `wait` with `{"frame":"any"}` waits for a large readable embedded document; use the snapshot for smaller frames. Frame reads must echo `frame` in the response; if absent, the extension is older and returned the top page. Ask the user to update it. Acting inside frames is not supported by these DOM tools; a frame URL may work as a separate page, but authenticated previews often do not.

