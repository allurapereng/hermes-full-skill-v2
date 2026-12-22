---
name: swiftui-expert-skill
description: 'Use when writing, reviewing, or refactoring SwiftUI code.'
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: software-development
---

# Swiftui expert skill

## When to use

- Use when writing new SwiftUI views, state, navigation, or animations.
- Use when reviewing existing SwiftUI code for deprecated APIs, performance, or
  accessibility gaps.
- Use when refactoring hot paths, extracting subviews, or diagnosing a slow
  SwiftUI screen from an Instruments trace.
- Use when a project asks for Liquid Glass, charts, focus, or macOS scenes.
- Bukan untuk: UIKit/AppKit-only code tanpa SwiftUI (tidak ada topik yang
  relevan), atau optimasi jaringan/backend yang tidak menyentuh view.

## Alur

- **Confirm target** — attach to a running app, launch an app, or record all
  processes? If the user didn't say, ask. List connected devices when useful:
  `python3 "${SKILL_DIR}/scripts/record_trace.py" --list-devices`
- **Start the recording**. For agent-driven sessions where the user says
  "I'll tell you when I'm done", start in the background and use a stop-file.
- **Analyse** the resulting trace (flow into "Trace-driven improvement").
- **Scope the analysis.** Ask yourself: does the user want the whole trace, or
  a slice?
- **Resolve a window (only if the user scoped).** The parser exposes two
  discovery modes: `--list-logs` and `--list-signposts`.
- **Run the main analysis** (with or without `--window`).
- **Interpret with `references/trace-analysis.md`** — key diagnostics.
- **When a specific view shows as expensive, ask who's invalidating it.** Use
  `--fanin-for "<view name>"` to get the ranked list of source nodes driving
  the updates.
- Only edit code if the user asked for edits.
- Review path: read the code, flag deprecated APIs, run the Topic Router per
  topic, validate `#available` gating, replace with modern equivalents.

## Aturan kerja

- Prefer native SwiftUI APIs over UIKit/AppKit bridging unless bridging is necessary
- Focus on correctness and performance; do not enforce specific architectures (MVVM, VIPER, etc.)
- Encourage separating business logic from views for testability without mandating how
- Follow Apple's Human Interface Guidelines and API design patterns
- Only adopt Liquid Glass when explicitly requested by the user (see `references/liquid-glass.md`)
- Present performance optimizations as suggestions, not requirements
- Use `#available` gating with sensible fallbacks for version-specific APIs
- Read the code under review and identify which topics apply
- Flag deprecated APIs (compare against `references/latest-apis.md`)
- Run the Topic Router below for each relevant topic
- Validate `#available` gating and fallback paths for iOS 26+ features
- Audit current implementation against the Topic Router topics
- Replace deprecated APIs with modern equivalents from `references/latest-apis.md`
- Refactor hot paths to reduce unnecessary state updates
- Extract complex view bodies into separate subviews
- Suggest image downsampling when `UIImage(data:)` is encountered (optional optimization, see `references/image-optimization.md`)

## Perintah kunci

```bash
python3 "${SKILL_DIR}/scripts/record_trace.py" --list-devices

python3 "${SKILL_DIR}/scripts/record_trace.py" \
    --device "<name|udid>" --attach "<AppName>" \
    --stop-file "$TRACE_RUN_DIR/stop" --output ~/Desktop/session.trace

# Find a log that marks the start/end of the region of interest:
python3 "${SKILL_DIR}/scripts/analyze_trace.py" --trace <path> \
    --list-logs --log-message-contains "loaded feed" --log-limit 5
# Or list os_signpost intervals (paired begin/end), filterable by name:
python3 "${SKILL_DIR}/scripts/analyze_trace.py" --trace <path> \
    --list-signposts --signpost-name-contains "ImageDecode"

# Window + fan-in of a view that updates too often
python3 "${SKILL_DIR}/scripts/analyze_trace.py" --trace <path> \
    --window <start>..<end> --fanin-for "FeedRow" --output /tmp/feed
```

## Jebakan

- Consult `references/latest-apis.md` at the start of every task to avoid deprecated APIs.
- [ ] `ForEach` uses identity appropriate to the collection; avoid positional IDs for insertable/reorderable model items.
- `references/soft-deprecation.md` — How to behave with soft-deprecated APIs (when to migrate, scoping rule, don't migrate during unrelated edits).
- Jangan mengadopsi Liquid Glass tanpa permintaan eksplisit.
- `SKILL_DIR` harus di-set ke folder skill (`~/.hermes/skills/software-development/swiftui-expert-skill`)
  sebelum memanggil skrip; kalau kosong, path `${SKILL_DIR}` rusak.
- Rekaman trace butuh perangkat/macOS + Instruments; di VPS Linux tanpa Xcode
  skrip tidak bisa merekam. Jangan mengklaim hasil trace yang tidak ada.

## Verifikasi

- `python3 scripts/analyze_trace.py --help` harus jalan (terukur di VPS ini) dan
  menunjukkan `--list-logs`, `--list-signposts`, `--fanin-for`.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil).
- Uji satu trace sah dan satu path tidak ada; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://github.com/AvdLee/SwiftUI-Agent-Skill
- https://developer.apple.com/documentation/swiftui
- https://developer.apple.com/design/human-interface-guidelines
- https://developer.apple.com/documentation/swiftui/foreach

## Rujukan

- references/accessibility-patterns.md
- references/animation-advanced.md
- references/animation-basics.md
- references/animation-transitions.md
- references/asli.md
- references/charts-accessibility.md
- references/charts.md
- references/focus-patterns.md
- scripts/analyze_trace.py
- scripts/instruments_parser
- scripts/record_trace.py
