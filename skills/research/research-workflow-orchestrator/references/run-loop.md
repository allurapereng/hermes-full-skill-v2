## Run loop

1. **Load** `.research/workflow_state.yml` and validate the fields used by the
   current run. If absent, initialize from the schema; do not invent completed
   decisions or artifacts.
2. **Orient** with `research-project-orienter`, or create a previewed local
   manifest using `research-context-compressor` after presenting the initial
   plan. This reversible project-local initialization needs no separate gate;
   freezing its research question or scope still needs `scope_commitment`.
3. **Plan** the smallest next stage. Name inputs, expected artifacts, tool
   adapter, validation, risk class, and any gate.
4. **Decide**:
   - no gate: execute and validate;
   - gate: show the decision packet and wait;
   - missing capability: use the documented fallback or report a blocker.
5. **Record** stage, action, hashes/provenance, validation result, and decision.
   Write state atomically; never record success before validation passes.
6. **Advance** only when exit criteria in the workflow contract pass. Otherwise
   retry within the declared bound or stop with a concrete blocker.
7. **Resume** from the recorded pending action. Never rerun a costly or external
   action merely because a new chat/session started.

