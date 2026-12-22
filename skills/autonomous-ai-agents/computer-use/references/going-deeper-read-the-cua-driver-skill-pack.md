## Going deeper — read the cua-driver skill pack

Hermes intentionally keeps THIS skill focused on the Hermes-side
`computer_use` action vocabulary. The platform-specific deep dives
(macOS no-foreground contract, Windows UIA + Session 0, Linux AT-SPI +
X11/Wayland nuances, recording trajectory + video, browser-page
interaction, etc.) live in cua-driver's skill pack — same content the
cua-driver team ships and maintains for every other agent harness.

```
cua-driver skills install
```

links the pack into `~/.hermes/skills/cua-driver` (Hermes is a detected
agent; `cua-driver skills status` shows the link state). You'll then have:

- `SKILL.md` — the cross-platform core (snapshot invariant, no-
  foreground contract, click dispatch, AX tree mechanics)
- `MACOS.md` — macOS specifics (no-foreground contract, AXMenuBar
  navigation, SkyLight click dispatch, Apple Events JS bridge)
- `WINDOWS.md` — Windows specifics (UIA tree, UWP / ApplicationFrameHost
  hosting, Session 0 isolation, autostart pattern for SSH)
- `LINUX.md` — Linux specifics (AT-SPI tree, X11 / Wayland, terminal
  emulator detection)
- `RECORDING.md` — trajectory + video recording semantics
- `WEB_APPS.md` — browser page interaction tips
- `TESTS.md` — replay-by-trajectory workflow

Those files describe the driver's OWN MCP tools (`get_window_state`,
`element_token`, `snapshot_id`, …). Read them for platform context; keep
calling the Hermes actions from this file — the wrapper does the translation.

