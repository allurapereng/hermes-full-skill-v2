---
name: bug-report-delivery
description: 'Use when delivering a PDF bug report with evidence.'
vendor: impor
version: 1.1.0
author: kurasi-hermes
license: MIT
tags: [reportlab, pdf, evidence, delivery, screenshots]
triggers:
  - "user asks for a PDF bug report / laporan temuan"
  - "findings need screenshots embedded and a file to download"
  - "report must be delivered as an attachment, not chat text"
  - "PDF must pass the reportability gate before building"
dependencies: [reportlab-security-pdf, evidence-hygiene, pdf, report-writing]
metadata:
  hermes:
    category: business
---

# Bug Report Delivery — laporan PDF siap kirim

## When to Use

- User meminta: PDF bug report, exploit results PDF, security finding report, laporan temuan,
  laporan PDF.
- File temuan harus dikirim sebagai lampiran dengan screenshot tertanam.
- **Applies globally** — dari mana pun permintaan datang (Telegram DM, topic, WhatsApp), kapan pun.

Bukan untuk: laporan platform teks (pakai `report-writing`), deliverable red-team klien
(`redteam-report-template`), atau PDF yang isinya belum lolos verifikasi (pakai
`triage-validation` dulu). Untuk komponen PDF umum, lihat `pdf`.

## Alur wajib (gate → build → kirim)

1. **Gate**: `passed-findings.json` hanya berisi temuan yang sudah lolos impact gate. Setiap
   record wajib punya `probe`, `observed` (≥40 char, mentah), `reverify` (`status: CONFIRMED`,
   `count >= 3`), dan `impact` yang menyatakan bukti, bukan "potential".
2. **Cek** tanpa menulis apa pun:
   ```bash
   python3 scripts/final-deliverable.py check <target_dir>
   ```
   Exit non-zero = ada temuan gagal; perbaiki record, jangan paksa build.
3. **Build** PDF per temuan:
   ```bash
   python3 scripts/final-deliverable.py build <target_dir> --to <vendor> --from <me>
   ```
   Keluaran: `<target_dir>/poc-pdfs/<slug>.pdf`.
4. **Embed screenshot** dengan flowable di bawah (KeepTogether + konversi RGB).
5. **Kirim sebagai file** (lampiran), bukan output teks. Sebutkan path persisnya.

## Embedding Screenshots in PDFs (reportlab Image)

```python
from reportlab.platypus import Image, KeepTogether
from reportlab.lib.units import inch

def screenshot_flowable(filepath, caption_text, max_width=460, max_height=340):
    """Embed a screenshot image with caption, auto-scaled to fit."""
    if not os.path.exists(filepath):
        return Paragraph(f"[Screenshot not found: {os.path.basename(filepath)}]", caption_style)
    img = Image(filepath)
    aspect = img.imageWidth / img.imageHeight
    w = max_width
    h = w / aspect
    if h > max_height:
        h = max_height
        w = h * aspect
    img.drawWidth = w
    img.drawHeight = h
    img.hAlign = 'CENTER'
    caption = Paragraph(f"<i>{caption_text}</i>", caption_style)
    return KeepTogether([img, caption])

# Usage in story:
story.append(screenshot_flowable("evidence/01-swagger-overview.png",
    "Figure 1: API Swagger UI — no auth required"))
story.append(screenshot_flowable("evidence/02-mint-jwt-vuln.png",
    "Figure 2: JWT minted WITHOUT authentication"))
```

**Key rules:**

- Always use `KeepTogether` to prevent page breaks between image and caption
- Scale to fit A4 margins (max_width ≈ page_width - margins)
- Use `img.hAlign = 'CENTER'` for consistent placement
- Save screenshots as PNG (reportlab supports PNG and JPEG natively)
- File size matters: 8 screenshots ≈ 600-700KB total PDF. Keep individual PNGs under 200KB

### Pillow RGBA Color Mode Pitfall (CRITICAL)

Pillow's `Image.new('RGB', ...)` creates RGB images, but certain operations (transparency,
compositing, alpha channels) silently convert to RGBA mode. When reportlab tries to embed an
RGBA PNG in PDF, it crashes:

```
OSError: cannot save mode RGBA as PDF
```

**The fix — convert to RGB BEFORE saving to PNG:**

```python
# WRONG — may produce RGBA PNG that crashes reportlab
img = Image.new('RGB', (W, h), BG)
# ... draw stuff ...
img.save(output_path, 'PNG')  # Could be RGBA if any alpha operation occurred

# CORRECT — force RGB before save
img = Image.new('RGB', (W, h), BG)
# ... draw stuff ...
if img.mode == 'RGBA':
    img = img.convert('RGB')
img.save(output_path, 'PNG')
```

**Even better — guard in the screenshot function itself:**

```python
def make_screenshot(lines, output_path, title="POC Evidence"):
    img = Image.new('RGB', (W, h), BG)
    # ... draw ...
    # SAFETY: always convert before save
    img = img.convert('RGB')
    img.save(output_path, 'PNG')
```

**When embedding in reportlab PDF, also guard:**

```python
from reportlab.platypus import Image as RLImage

def safe_screenshot_flowable(filepath, caption_text, max_width=460, max_height=340):
    if not os.path.exists(filepath):
        return Paragraph(f"[Screenshot not found]", styles['CaptionStyle'])
    # Force RGB for reportlab compatibility
    pil_img = Image.open(filepath)
    if pil_img.mode != 'RGB':
        pil_img = pil_img.convert('RGB')
        pil_img.save(filepath, 'PNG')  # Overwrite with RGB version
    img = RLImage(filepath)
    # ... rest of flowable ...
```

**Root cause:** Pillow `Image.new('RGB', ...)` is RGB, but `.paste()` with transparency,
`Image.alpha_composite()`, or font rendering with antialiasing can silently promote to RGBA.
Always verify `.mode` before save.

### Pillow Screenshot Generation → reportlab Embedding Pipeline

Full pipeline for when browser fails:

1. Generate screenshots with Pillow (see `gen_poc_screenshots.py`)
2. Embed them in reportlab PDF via `Image()` flowable (above)
3. Final PDF is self-contained — no external file dependencies

### Menggabungkan PDF temuan

Kalau laporan utama dan lampiran adalah PDF terpisah, gabung dengan `pypdf` dan pertahankan
bookmark: `writer.append(reader)` lalu `writer.add_outline_item(title, page_number)` per bagian.
`pdf_merge.py` di skill `pdf` melakukan hal yang sama tanpa outline kustom.

## Why This Rule Exists

User was frustrated that:

- Reports were text-only, not clickable files
- Reports were sent as text output, not actual file attachments
- Reports lacked screenshots/POC evidence
- Files were saved but user didn't know where to find them
- Reports used wrong format (not skill-based)

## Jebakan / pitfalls

- **Lupa gate**: PDF berisi temuan tanpa `observed` mentah → ditolak reviewer; jalankan `check` dulu.
- **Gambar hilang tanpa suara**: `screenshot_flowable` mengembalikan Paragraph pengganti bila file
  tidak ada — baca output dan pastikan tidak ada `[Screenshot not found]`.
- **Path relatif**: script dijalankan dari direktori skill; kirim path absolut ke `--to`.
- **Screenshot >200KB**: PDF membengkak; kompres sebelum embed.
- **Kirim teks alih-alih file**: selalu lampirkan file dan sebutkan path.

## Guardrail

- Jangan pernah membangun PDF dari temuan yang belum `CONFIRMED` ≥3×.
- Jangan sertakan cookie, token, atau PII tanpa redaksi (`evidence-hygiene`).
- Jangan mengklaim file terkirim sebelum membaca kembali isi PDF dan memeriksa ukurannya.

## Kriteria selesai

- [ ] `final-deliverable.py check` exit 0 untuk semua temuan
- [ ] PDF ada di `poc-pdfs/`, ukuran >0, semua caption gambar muncul
- [ ] File dikirim sebagai lampiran dan path disebut ke user

## Verifikasi

- Jalankan `scripts/final-deliverable.py` pada satu contoh, cek exit code 0 dan keluarannya nyata.
- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Sumber

- https://docs.reportlab.com/reportlab/userguide/ch5_platypus/ — Flowables (Image, Paragraph, Table) dan KeepTogether.
- https://stackoverflow.com/questions/66311997/why-do-i-get-cannot-save-mode-rgba-error-when-using-pil — error "cannot save mode RGBA" dan konversi ke RGB.
- https://dev.to/huntpdf/merging-pdfs-in-python-without-losing-the-bookmarks-pypdf-tested-3in6 — merge pypdf + bookmark/outline.

## Detail references

- `references/kontrak-integrasi-wajib-dibaca-sebelum-pakai.md` — ⛔ KONTRAK INTEGRASI (WAJIB DIBACA SEBELUM PAKAI SKILL INI)
- `references/detail-references.md` — Detail references
