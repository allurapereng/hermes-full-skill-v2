# Pitfalls (SYMPTOM → FIX)

## Pitfalls (SYMPTOM → FIX)

- **`lint` error `missing_timeline_registry` on a static composition** → the producer polls `window.__timelines` for 45 s. FIX: either register the timeline (`window.__timelines["<id>"] = tl;`, created **paused**) or add `data-no-timeline` to the root element for a non-animated composition.
- **Warning `missing_data_no_timeline`** → same cause as above. FIX: add `data-no-timeline` to the root `data-composition-id` element.
- **Render says "Chrome Not downloaded yet: render downloads chrome-headless-shell"** → it wants to fetch a browser bundle. FIX on a GPU-less VPS: point it at system Chrome with `HYPERFRAMES_BROWSER_PATH=/opt/google/chrome/chrome` (tested; render succeeded in screenshot capture + software GPU mode).
- **Warning `nested_structure_needs_subcomposition`** → a `class="clip"` element contains nested timed elements. FIX: move the inner content into its own file and mount it with `data-composition-src`; the root's timeline shows one row per top-level element.
- **Rendered video length is wrong / shorter than expected** → FIX: put an explicit `data-duration` and `data-fps` on the root `data-composition-id` element instead of letting HyperFrames infer them.
- **`@hf-progress {…}` JSON floods a piped render log** → FIX: use quiet / batch JSON mode, or consume only the single `@hf-result` line after success.
- **OpenMontage `pytest` collection error: `No module named 'requests'` / `'websockets'`** → missing optional deps, not a repo bug. FIX: `pip install pyyaml pydantic jsonschema python-dotenv pytest requests websockets numpy Pillow` in the venv; contracts then pass.
- **`calesthio/OpenMontage` returns HTTP 301** → it is **renamed**, not gone. FIX: follow the redirect — the live repo is `OpenMontageInc/OpenMontage`. Never conclude "repo tidak ada" from a 301.

