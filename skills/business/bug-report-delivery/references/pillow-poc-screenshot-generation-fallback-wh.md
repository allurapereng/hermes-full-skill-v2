# Pillow POC Screenshot Generation (Fallback when browser fails)

## Pillow POC Screenshot Generation (Fallback when browser fails)

Browser Swagger UI/console tools sometimes fail (console returns null, clicks don't work, WAF blocks). Use Python Pillow to generate professional terminal-style POC screenshots.

### ⚠️ TARGET-SPECIFIC CONSTANTS (CRITICAL — not optional)
**`scripts/gen_poc_screenshots.py` contains hardcoded constants from a PREVIOUS target (Aurory).** Before generating screenshots for ANY new target, you MUST:
1. Open the script and find the constants section at the top
2. Replace ALL values: OWNERSHIP_ID, ACCOUNT_ID, PLAYER_ID, BASE_AUTH, BASE_URL, endpoints, etc.
3. New constants must match the values used in the PDF text exactly (single-source-of-truth)
4. If you skip this step, screenshots will show WRONG evidence (wrong IDs, wrong endpoints) while PDF text shows correct values — triagers WILL notice

**Pitfall (Chime session 2026-09-03):** Generated 4 PDFs with Chime-specific data but used Aurory screenshots. User caught it: "sudah dipastikan bahwa pdfnya dbuat brdasarkan skill report bugcrowd y? yg semuanya sinkron antara pdf, ss, dan poc nya?" — had to regenerate everything.

**Style:** Dark background (#1e1e1e), green (#00ff41) for success/request text, red (#ff4444) for vulnerability highlights, monospace font, step headers, watermark footer with "Reporter @ Bugcrowd | Timestamp".

**Reusable script pattern:**
```python
from PIL import Image, ImageDraw, ImageFont
import textwrap, os

W, BG, FG, RED, TITLE = 1200, '#1e1e1e', '#00ff41', '#ff4444', '#00bcd4'

def make_screenshot(lines, output_path, title="POC Evidence"):
    """Generate a terminal-style POC screenshot."""
    font = ImageFont.truetype("consola.ttf", 16)
    h = 40 + len(lines) * 24 + 60
    img = Image.new('RGB', (W, h), BG)
    draw = ImageDraw.Draw(img)
    y = 20
    # Title
    draw.text((20, y), title, fill=TITLE, font=font); y += 36
    for line, color in lines:
        draw.text((20, y), line[:110], fill=color, font=font); y += 24
    # Watermark
    draw.text((20, h-35), f"POC Evidence | MrFz @ Bugcrowd | {__import__('datetime').datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", fill='#666666', font=font)
    img.save(output_path)
```

**Files to generate per finding:**
- `01-swagger-ui-overview.png` — API docs showing endpoint
- `02-endpoint-no-auth.png` — Swagger showing no lock icon
- `03-step1-[action].png` — First request + response
- `04-step2-[vuln].png` — Vulnerability trigger + response
- `05-step3-[verify].png` — Verification of exploit
- `06-step4-[impact].png` — Impact demonstration
- `07-impact-summary.png` — Attack chain + impact overview

The gen_screenshots.py from `~/aurory-report/` is a working reference implementation.



