# References

## References
- `references/combo-api-reference.md` — Full endpoint reference with curl examples, source code locations, and strategy internals
- `references/multi-provider-combo-setup.md` — Multi-provider combo setup: adding multiple providers, cross-provider combos, budget strategy
- `references/combo-llm-feature.md` — Combo LLM dashboard feature: auto-detect models from any OpenAI-compatible endpoint and assign to workflow roles. File layout, API endpoints, TS→JS conversion requirement, build workflow.
- `references/codebuddy-cn-patches.md` — Source patches for CodeBuddy CN: testUtils.js test endpoint fix + layout.js Google Fonts build fix. Re-apply after upgrades. Includes cbcn vs cbai comparison.
- `references/qoder-provider.md` — Qoder credential types (Access Key vs PAT), VERIFIED 9router integration via PAT (create/test/quota), LIVE catalog verification (15 models) + model-name corrections (gm51model=GLM-5.2, gmodel=GLM-5.3, cmodel is phantom), static-registry patch (3 files), /v1 invoke pitfalls, and the user constraint to NOT burn trial quota on test calls.
- `references/multi-connection-routing.md` — Multi-PAT / multi-key connection routing: fill-first vs round-robin, priority ordering, per-connection quota semantics, and the "merge or separate?" answer.
- `templates/friend-agent-9router-setup-prompt.md` — Self-contained, copy-paste delegation prompt (Indonesian) to hand to a friend's AI agent so it can install Qoder PATs + combos on ITS OWN 9router instance without your session history. Includes the operator's preferred combo family (`coder-*` + `combo-coder-plus`), round-robin/fill-first strategy, and the no-CLI-test rule.
- `references/codebuddy-cn-quota-semantics.md` — CodeBuddy CN Monthly vs Bonus Pack quota semantics (refill vs one-shot), why there is no bonus-first toggle, and options for the user.
- `references/codebuddy-intl-troubleshooting.md` — CodeBuddy INTL: "API key required" is a downstream-unreachable symptom (VPS HTTP 000 to api.codebuddy.ai), how to inspect keys read-only from SQLite, delete dead providers, and what would make INTL reachable.
- `references/model-health-testing.md` — Auditing every provider/model and rebuilding combos from the survivors: live catalog per connection, Cookie+Bearer test harness, result classification (empty-content ≠ dead for reasoning models), fallback ordering, safe provider pruning, quota discipline.
