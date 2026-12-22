# Pitfalls (top of mind — full list in references/pitfalls.md)

## Pitfalls (top of mind — full list in references/pitfalls.md)

- **Start order matters.** Editor + server up first, then the Hermes
  session. Missing `mcp_unreal_engine_*` tools = wrong order.
- **One call at a time.** Serial game thread; no batching, no overlap.
- **The editor UI freezes during each call.** That's by design (game-thread
  execution). Warn the user during long operations; keep calls small.
- **Modal dialogs block everything.** A tool call that opens (or collides
  with) a modal editor dialog stalls until a human dismisses it. If a call
  hangs indefinitely, tell the user to check the editor for a dialog.
- **Timeouts on long operations.** Hermes' per-call default is 120 s; asset
  imports, big level saves, and renders can exceed it. Raise
  `mcp_servers.unreal-engine.timeout` in `~/.hermes/config.yaml` for
  render/import-heavy sessions.
- **Stale tool schemas.** After authoring/hot-reloading toolsets or enabling
  a plugin, run `ModelContextProtocol.RefreshTools` in the editor console
  and re-`list_toolsets`. New C++ `UFUNCTION`s need a full editor restart —
  Live Coding won't surface them.
- **Experimental plugin.** APIs and tool shapes can change between engine
  versions; trust `describe_toolset` over memory, including this skill's
  examples. When docs and the live schema disagree, the live schema wins.
- **Don't expose the server beyond localhost.** Loopback-only, no auth, by
  design. Never suggest binding it wider.
- **Licensing note.** The server logs on start: data transmitted via the
  plugin to a connected LLM service is Licensed Technology under the UE
  EULA (§6(e)) — the user is responsible for ensuring their LLM provider
  doesn't train on it. Surface this if the user asks about data handling.

