# Source Patches (Re-apply After Upgrades)

## Source Patches (Re-apply After Upgrades)

Two patches to 9router source that are NOT in upstream. After `git pull` + `npm run build`, re-check and re-apply these:

1. **Provider test endpoint** (`src/app/api/providers/[id]/test/testUtils.js`): Add `case "codebuddy-cn"` to the switch statement in `testApiKeyConnection()`. Without it, dashboard shows red "Provider test not supported" for CodeBuddy CN connections even though they work fine. Patch: add stream:true request to `copilot.tencent.com/v2/chat/completions`, accept any non-401/403 as valid. See `references/codebuddy-cn-patches.md` for exact patch.

2. **Google Fonts** (`src/app/layout.js`): Build fails with `Failed to fetch Inter from Google Fonts` when VPS can't reach `fonts.googleapis.com`. Fix: replace `import { Inter } from "next/font/google"` + `Inter({...})` with system font mock: `const inter = { variable: "--font-inter", className: "" };`. See `references/codebuddy-cn-patches.md` for exact patch.

### 🔴 After `git stash` + `git pull` + `npm install`
- `git stash` will store these patches. After pull, run `git stash pop` to re-apply.
- If stash conflicts: re-apply manually from `references/codebuddy-cn-patches.md`.
- If build fails with Google Fonts error: the layout.js patch was lost. Re-apply.

### 🔴 Git stash-pop CONFLICT resolution (learned the hard way, Aug 14 2026)

When upstream adds NEW `case` blocks to the SAME switch you patched (e.g. v0.5.55 added `llm7` + `kimchi` right where our `codebuddy-cn` case lives), `git stash pop` leaves the file in `UU` (unmerged) state with `<<<<<<< Updated upstream` / `=======` / `>>>>>>> Stashed changes` markers. Resolve by **merging BOTH sides** — never drop either side:

1. Keep every upstream-added `case` block (the new feature).
2. Keep your local `case "codebuddy-cn"` block (the patch).
3. Delete the conflict markers and any duplicated closing braces.

**CRITICAL pitfall — extra `}` that `node --check` still passes:** the naive merge often leaves a doubled `}` between the last case and `default:`. `node --check` will report OK because the braces are still balanced, but the extra `}` closes the `switch` early and `default:` lands OUTSIDE it (silently broken behavior, not a syntax error). Detection: after resolving, visually confirm exactly ONE `}` between the final `case` block and `default:`; compare against `git show HEAD:<file>` (upstream version) which has `case ... }` then `default:` with no extra brace. A brace-count over the switch region returning non-zero also flags it, but the cleanest check is diffing the resolved region against upstream's structure.

---

