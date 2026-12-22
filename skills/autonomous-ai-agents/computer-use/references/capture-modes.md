## Capture modes

| `mode` | Returns | Best for |
|---|---|---|
| `som` (default) | Screenshot + indexed element list | Vision models; preferred default |
| `vision` | Plain screenshot, no elements | When you only need pixels (then click by `coordinate=`) |
| `ax` | Element list only, no image | Text-only models, or when you don't need to see pixels |

Current drivers always return the screenshot AND the tree in one call;
`mode` decides what Hermes hands back to you, not what the driver does.
There is no numbered overlay burned into the screenshot — the index list is
the map; ground on both and cross-check (the tree lies on some surfaces).

**No vision model?** If your main model can't read images (or the provider
rejects image tool results), Hermes routes the screenshot through the
auxiliary vision model and you get a text description instead of pixels.
Configure `auxiliary.vision` in `config.yaml` to pick that model, or use
`mode="ax"` and drive by element index without a screenshot at all.

