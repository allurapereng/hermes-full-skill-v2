# Operating Loop

## Operating Loop

Every Unreal task follows the same loop:

1. **Inspect first.** List toolsets, then query the scene/level state before
   touching anything. Never assume an empty or default level. In an
   unfamiliar project, also check for project-registered Agent Skills
   (`call_tool` → `AgentSkillToolset.ListSkills`): a matching project skill's
   instructions override this skill's generic defaults.
2. **Act in small, single-purpose calls.** One logical step per `call_tool`.
   The server executes tools **serially on the game thread** — a big
   monolithic operation freezes the editor UI until it finishes and risks
   client timeouts. Exception: for loops over 5+ homogeneous operations,
   ONE `ProgrammaticToolset.execute_tool_script` call batches them
   server-side without breaking the serial rule
   (`references/advanced-workflows.md`).
3. **NEVER issue overlapping calls.** Do not batch multiple
   `mcp_unreal_engine_*` calls in one turn — Hermes runs batched calls
   concurrently, and parallel calls against the game thread deadlock or
   fail. Strictly one call, await result, next call. This overrides the
   general parallel-tool-calls guidance.
4. **Read every result.** Many tools (Blueprint compiles, material edits,
   widget creation) report success/failure in the response body with no
   protocol-level exception. Anything that isn't an explicit success is a
   stop-and-diagnose, not a shrug. After property writes, read the value
   back — several write paths silently no-op (see pitfalls).
5. **Verify visually and structurally.** After each milestone, confirm state
   by querying the actors/properties you changed, and capture a viewport
   screenshot when composition matters (see `references/tool-surface.md` for
   the capture options; `vision_analyze` the image — you are the art
   director, judge it).
6. **Save often.** Editor edits are in-memory until packages/levels are
   saved; an editor crash loses everything since the last save, and MCP
   edits are not reliably undoable. Save before AND after any bulk change,
   and after every milestone.
7. **Report concretely.** Actor labels, asset paths (`/Game/...`), file
   locations of captures/renders.

Rules of the world while you work:

- Units are **centimeters**; axes are **Z-up**, X-forward; rotations are
  degrees (Rotator: Roll around X, Pitch around Y, Yaw around Z). Human eye
  height ≈ 165 cm; a door ≈ 210×90 cm. Full tables in
  `references/scene-craft.md`.
- Content paths use long package names: `/Game/Folder/Asset.Asset` for
  project content, `/Engine/BasicShapes/Cube.Cube` for engine primitives.
- Actor **labels** (what you see in the Outliner, settable, non-unique) are
  not actor **names** (internal, unique). Prefer resolving actors by
  label/class queries, then hold on to whatever handle the tool returns.
- Prefer physically-plausible lighting values (lux/candela/Kelvin) over
  arbitrary brightness numbers — but FIRST read the existing sun's
  intensity to learn the scene's calibration convention; template worlds
  are often calibrated around `intensity: 10`, and physical values blow
  them out (`references/scene-craft.md` has the numbers,
  `references/pitfalls.md` #12b has the calibration rule).

