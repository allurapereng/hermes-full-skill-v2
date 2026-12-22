---
name: liuguang-banlan-ui
description: 'Use when building 流光溢彩白/五彩斑斓黑 shader UI.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [ui, shader, oklch, design-system, theme, webgl]
triggers: [流光溢彩白, 五彩斑斓黑, opal obsidian theme, spectral shader ui]
dependencies: [python3, pillow, numpy]
metadata:
  hermes:
    category: software-development
    tags: [ui, shader, oklch, design-system, theme, webgl]
    related_skills: [spacious, awesome-design-skills-codex, web-motion-arsenal]
---

# Liuguang banlan ui

Satu skill dengan dua mode tema eksplisit: **`opal` (流光溢彩白)** dan **`obsidian` (五彩斑斓黑)**.
Keduanya memakai satu implementasi field spektral yang sama; yang berbeda hanya manifest parameter.

## When to use

- User menyebut 流光溢彩白 atau 五彩斑斓黑, minta satu skill terpadu untuk keduanya, atau butuh starter berparameter yang bisa dipakai ulang.
- Membangun workbench/panel padat informasi yang butuh aksen warna di field spektral tanpa mewarnai teks dan kontrol.
- Laporan akhir harus memuat total intensitas warna, intensitas tiap warna, nilai OKLCH, dan pengukuran screenshot.
- User minta dua tema sekaligus: satu implementasi bersama, dua manifest (`opal`, `obsidian`).

Bukan untuk: tugas di luar cakupan skill ini; pakai skill domain yang lebih tepat.
Bukan untuk: pustaka token tema generik atau mockup visual tanpa parameterisasi (`spacious`, `awesome-design-skills-codex`), atau situs marketing yang butuh ilustrasi dekoratif.

## Alur

1. **Klasifikasi permintaan** — `opal`, `obsidian`, atau `both`. Petakan “流光溢彩白” → `opal`, “五彩斑斓黑” → `obsidian`.
2. **Gerbang verifikasi visual** — pastikan model yang mengeksekusi bisa memeriksa gambar langsung; kalau tidak, tandai `visual-unverified`.
3. **Scene & struktur** — pilih domain workbench netral dan padat (riset lapangan, inventaris, monitoring, operasi). Tiga pane koheren: navigasi, daftar/antrean, detail + metadata + satu band observasi.
4. **Kontrak parameter** — tulis `theme-config.js` (lihat skema di bawah) sebelum menulis shader.
5. **Field spektral** — fBm/domain-warp prosedural, `pointer-events: none`, deterministik (seed, `staticTime`, phase tetap).
6. **Interaksi & aksesibilitas** — slider intensitas global + tiap warna, reset, ekspor JSON, salin.
7. **Validasi & lapor** — jalankan validator manifest dan pengukur piksel; laporkan angka.

```bash
# scaffold proyek contoh (opal | obsidian | both) -> demo/opal/theme-config.js
python3 scripts/scaffold_template.py --output ./demo --variant both

# validasi manifest tanpa JS parser
python3 scripts/validate_manifest.py ./demo/opal/theme-config.js
# {"status":"valid","mode":"opal","preset":"opal-fieldnote-v2","colors":6}

# preview lokal
python3 scripts/serve_preview.py ./demo --port 8000 --bind 127.0.0.1

# ukur screenshot terhadap manifest (butuh Pillow + numpy)
python3 -m pip install -r scripts/requirements.txt
python3 scripts/measure_preview.py --image ./shot.png --config ./demo/opal/theme-config.js --block 8
```

## Aturan kerja

- Do not use for a generic theme-token library or an unparameterized visual mockup.
- Map “流光溢彩白” to `opal` and “五彩斑斓黑” to `obsidian`.
- If both are requested, keep one shared implementation and two explicit theme manifests.
- Inspect the existing project, framework, route, build system, and uncommitted work before copying starter assets.
- Use the smallest appropriate change surface; do not replace an existing design system without authorization.
- Confirm that the executing model can directly inspect images before taking a screenshot-based visual claim.
- Record `modelVision`, `screenshotCapture`, `deterministicPixelMetrics`, and `visualVerificationMode` in the final report.
- Choose a neutral, information-dense workbench domain such as field research, inventory, monitoring, or operations.
- Use a continuous three-pane or similarly coherent workspace: navigation, queue/list, detail, metadata, and one signature observation band.
- Keep color in the field, map markers, and state accents. Keep the logo, avatar, rules, text, controls, boundaries, and semantic hierarchy neutral; do not paint them with palette gradients.
- Order `colors` by hue. The renderer draws one stop per configured hue around a loop and mixes each color with its array neighbors; near-complementary neighbors mix toward gray.
- `luminanceCap` applies only in `obsidian`. `ditherStrength` is the dither amplitude in output codes; `1` enables full-amplitude dither; verify actual bias on the target renderer.
- Use OKLCH as the authoring space and provide an sRGB fallback for non-OKLCH contexts.
- Keep the seed, static frame, phases, and field scales deterministic; do not use random per render.
- Expose sliders for the global intensity and every configured color. Make reset, JSON export, and copy actions available.
- Use a procedural fBm/domain-warp field or an equivalent continuous field; keep it behind the interface with `pointer-events: none`.

## Perintah kunci

```js
// window.SPECTRAL_THEME — bentuk nyata dari scaffold_template.py (opal)
window.SPECTRAL_THEME = {
  schemaVersion: "1.1",
  mode: "opal",                       // "opal" | "obsidian"
  label: "流光溢彩白",                  // "五彩斑斓黑" untuk obsidian
  preset: "opal-fieldnote-v2",
  seed: 48173,
  overallColorIntensity: 0.82,
  base: { oklch: { l: 0.982, c: 0.004, h: 94 } },
  colors: [{
    id: "cyan", label: "海玻璃青",
    oklch: { l: 0.928, c: 0.043, h: 201 },
    srgbFallback: "#dceff0",
    intensity: 0.62, peakOpacity: 0.078,
    fieldScale: 0.94, phase: [0.78, 0.21],
    measuredCoverage: null, effectiveShare: null
  }],
  field: {
    scale: 1.08, octaves: 4, warpStrength: 0.32,
    motionSpeed: 0.015, staticTime: 1.73, ditherStrength: 1
    // obsidian menambah: luminanceCap: 0.165
  },
  output: { colorSpace: "srgb", reducedMotion: "frozen-calibrated-frame" }
};
```

Validator `scripts/validate_manifest.py` menolak `overallColorIntensity` di luar [0,1], `schemaVersion` yang bukan string `"1.1"`, dan bentuk `phase` yang bukan array 2 angka (`errors: [...]`, exit 1). `measuredCoverage`/`effectiveShare` boleh `null` sampai `measure_preview.py` mengisi; jangan mengarang angkanya. Jalankan validator setelah setiap edit manual.

```css
/* fallback sRGB + hormati prefers-reduced-motion */
.field {
  background-color: #f7f5f0;              /* fallback non-OKLCH */
  background-image: radial-gradient(120% 90% at 30% 20%, #5fd0e6 0%, transparent 60%);
  pointer-events: none;
}
@media (prefers-reduced-motion: reduce) { .field { animation: none; } }
```

## Jebakan

- If native image inspection is unavailable, continue with code and deterministic pixel checks but mark the result `visual-unverified`; never infer visual quality from DOM or CSS alone.
- Prefer restrained surfaces and weak fills. Avoid turning every region into a floating card.
- **`colors` tidak urut hue** → warna bertetangga mendekati komplementer dan campurannya jadi abu-abu. Urutkan berdasarkan sudut hue sebelum render.
- **`measuredCoverage` dianggap energi shader** → salah. Nilai terukur adalah atribusi piksel per warna pada screenshot; energi shader tidak dapat didekomposisi persis dari situ. Laporkan sebagai dua angka berbeda.
- **`ditherStrength` terlalu tinggi di layar 1x** → grain terlihat dan kontras teks turun; ukur ulang dengan `--block 8`.
- **`luminanceCap` dipakai di `opal`** → tidak berlaku; hanya `obsidian`. Mengabaikannya membuat tema terang tampak kotor.
- **`prefers-reduced-motion` dilupakan** → field tetap beranimasi; set `motionSpeed: 0`/`staticTime` dan CSS `animation: none`.
- **Manifest di-parse dengan `eval`** → validator ini sengaja tidak memakai parser JS; pertahankan bentuk literal objek yang didukung `manifest_parser.py`.
- **Kontras teks di atas field** → minimal 4.5:1 untuk teks normal; field harus redup di bawah area teks, bukan sebaliknya.

## Rujukan

- references/asli.md
- references/style-contract.md
- references/verification.md
- scripts/manifest_parser.py
- scripts/measure_preview.py
- scripts/requirements.txt
- scripts/scaffold_template.py
- scripts/serve_preview.py
- scripts/validate_manifest.py

## Verifikasi

- Jalankan `python3 scripts/validate_manifest.py <config>` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- `measure_preview.py` mengembalikan `deterministicPixelMetrics: true`; jalankan 2× pada gambar sama dan angka harus identik.
- Uji satu manifest sengaja salah (mis. `overallColorIntensity: 2`) dan pastikan validator menolak.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://developer.mozilla.org/en-US/docs/Web/CSS/color_value/oklch — sintaks OKLCH `L C H`, ruang warna persepsi, dan fallback `rgb()`.
- https://bottosson.github.io/posts/oklab/ — definisi OKLab/OKLCH dan alasan pemakaiannya untuk campuran warna yang tidak kotor.
- https://www.w3.org/TR/WCAG22/ — ambang kontras 4.5:1 / 3:1 yang dipakai untuk teks di atas field.
- https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion — cara mematikan animasi field untuk pengguna yang meminta gerak dikurangi.
