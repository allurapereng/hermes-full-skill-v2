---
name: ascii-art
description: "Use when making ASCII banners, art or image-to-text."
vendor: impor
version: 1.0.0
author: kurasi-hermes
license: MIT
metadata:
  hermes:
    category: creative
---

# ASCII Art Skill

## Pemicu (When to Use)

- Butuh banner teks besar untuk terminal/README (`pyfiglet`), atau pesan dibungkus karakter (`cowsay`).
- Butuh bingkai/dekorasi (`boxes`), atau gambar PNG/JPG diubah jadi ASCII (`ascii-image-converter`, `jp2a`).
- Butuh ASCII lucu cepat: QR code (`qrenco.de`) atau cuaca/bulan (`wttr.in`).

**Bukan untuk:** mengolah gambar bitmap (crop/upscale/inpaint) -> `image-edit-arsenal`; video ASCII berwarna -> `ascii-video`; ilustrasi SVG -> `illustration-arsenal`.

## Alur kerja

1. Pilih alat sesuai kebutuhan (lihat Decision Flow): banner -> `pyfiglet`; pesan -> `cowsay`; bingkai -> `boxes`; gambar -> `ascii-image-converter`/`jp2a`.
2. Cek alat ada; kalau belum, pasang (`pip install pyfiglet --break-system-packages -q`, `sudo apt install jp2a -y`, `go install ...`).
3. Render ke stdout dulu untuk melihat lebar; batasi <=60 kolom agar tidak patah di terminal.
4. Simpan ke berkas (`ascii-image-converter image.png --save-txt out` atau redirect) lalu cek ulang baris terpanjang.
5. Kalau alat tidak ada dan tidak bisa dipasang: pakai palet Unicode (box drawing/block) dengan aturan lebar <=60, tinggi <=15.

## Perintah nyata

```bash
pip install pyfiglet --break-system-packages -q
python3 -m pyfiglet "YOUR TEXT" -f slant
python3 -m pyfiglet "TEXT" -f doom -w 80
python3 -m pyfiglet --list_fonts | head
ascii-image-converter image.png -d 60,30
ascii-image-converter image.png -C --save-txt out
jp2a --width=80 image.jpg
curl -s "qrenco.de/Hello+World"
curl -s "wttr.in/London" | head -20
```

## Jebakan

- `pyfiglet` tidak terpasang di mesin ini (`ModuleNotFoundError`) — pasang dulu atau pakai cadangan curl/Unicode; jangan mengklaim berhasil sebelum keluaran terlihat.
- Font detail (`doom`, `block`) pada teks panjang -> pecah baris; font kompak (`small`) untuk teks panjang.
- Lebih dari 60 kolom -> patah di terminal sempit; ukur lebar baris terpanjang.
- `jp2a` hanya JPEG; PNG pakai `ascii-image-converter`.
- Layanan curl (`qrenco.de`, `wttr.in`) butuh jaringan; gagal jaringan -> turun ke palet Unicode, bukan output kosong.
- Karakter Unicode butuh font monospace yang mendukung box drawing; jangan campur lebar penuh.

## Tool 1: Text Banners (pyfiglet — local)

Render text as large ASCII art banners. 571 built-in fonts.

### Setup

```bash
pip install pyfiglet --break-system-packages -q
```

### Usage

```bash
python -m pyfiglet "YOUR TEXT" -f slant
python -m pyfiglet "TEXT" -f doom -w 80    # Set width
python -m pyfiglet --list_fonts             # List all 571 fonts
```

### Recommended fonts

| Style | Font | Best for |
|-------|------|----------|
| Clean & modern | `slant` | Project names, headers |
| Bold & blocky | `doom` | Titles, logos |
| Big & readable | `big` | Banners |
| Classic banner | `banner3` | Wide displays |
| Compact | `small` | Subtitles |
| Cyberpunk | `cyberlarge` | Tech themes |
| 3D effect | `3-d` | Splash screens |
| Gothic | `gothic` | Dramatic text |

### Tips

- Preview 2-3 fonts and let the user pick their favorite
- Short text (1-8 chars) works best with detailed fonts like `doom` or `block`
- Long text works better with compact fonts like `small` or `mini`

## Tool 6: Image to ASCII Art

Convert images (PNG, JPEG, GIF, WEBP) to ASCII art.

### Option A: ascii-image-converter (recommended, modern)

```bash
# Install
sudo snap install ascii-image-converter
# OR: go install github.com/TheZoraiz/ascii-image-converter@latest
```

```bash
ascii-image-converter image.png                  # Basic
ascii-image-converter image.png -C               # Color output
ascii-image-converter image.png -d 60,30         # Set dimensions
ascii-image-converter image.png -b               # Braille characters
ascii-image-converter image.png -n               # Negative/inverted
ascii-image-converter https://url/image.jpg      # Direct URL
ascii-image-converter image.png --save-txt out   # Save as text
```

### Option B: jp2a (lightweight, JPEG only)

```bash
sudo apt install jp2a -y
jp2a --width=80 image.jpg
jp2a --colors image.jpg              # Colorized
```

## Tool 8: Fun ASCII Utilities (via curl)

These free services return ASCII art directly — great for fun extras.

### QR Codes as ASCII Art

```bash
curl -s "qrenco.de/Hello+World"
curl -s "qrenco.de/https://example.com"
```

### Weather as ASCII Art

```bash
curl -s "wttr.in/London"          # Full weather report with ASCII graphics
curl -s "wttr.in/Moon"            # Moon phase in ASCII art
curl -s "v2.wttr.in/London"       # Detailed version
```

## Tool 9: LLM-Generated Custom Art (Fallback)

When tools above don't have what's needed, generate ASCII art directly using these Unicode characters:

### Character Palette

**Box Drawing:** `╔ ╗ ╚ ╝ ║ ═ ╠ ╣ ╦ ╩ ╬ ┌ ┐ └ ┘ │ ─ ├ ┤ ┬ ┴ ┼ ╭ ╮ ╰ ╯`

**Block Elements:** `░ ▒ ▓ █ ▄ ▀ ▌ ▐ ▖ ▗ ▘ ▝ ▚ ▞`

**Geometric & Symbols:** `◆ ◇ ◈ ● ○ ◉ ■ □ ▲ △ ▼ ▽ ★ ☆ ✦ ✧ ◀ ▶ ◁ ▷ ⬡ ⬢ ⌂`

### Rules

- Max width: 60 characters per line (terminal-safe)
- Max height: 15 lines for banners, 25 for scenes
- Monospace only: output must render correctly in fixed-width fonts

## Decision Flow

1. **Text as a banner** → pyfiglet if installed, otherwise asciified API via curl
2. **Wrap a message in fun character art** → cowsay
3. **Add decorative border/frame** → boxes (can combine with pyfiglet/asciified)
4. **Art of a specific thing** (cat, rocket, dragon) → ascii.co.uk via curl + parsing
5. **Convert an image to ASCII** → ascii-image-converter or jp2a
6. **QR code** → qrenco.de via curl
7. **Weather/moon art** → wttr.in via curl
8. **Something custom/creative** → LLM generation with Unicode palette
9. **Any tool not installed** → install it, or fall back to next option

## Verifikasi

- Jalankan ulang perintah kunci 2×; hasil harus sama (stabil), bukan sekali jalan.
- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.

## Detail references
- `references/tool-7-search-pre-made-ascii-art.md` — Tool 7: Search Pre-Made ASCII Art

## Rujukan lanjutan

- `references/tool-3-cowsay-message-art.md`
- `references/tool-2-text-banners-asciified-api-remote-no-.md`
- `references/tool-4-boxes-decorative-borders.md`
- `references/tool-5-toilet-colored-text-art.md`

## Sumber

- https://github.com/pwaller/pyfiglet — font, opsi `-f`/`-w`, pemakaian `python -m pyfiglet`
- https://github.com/TheZoraiz/ascii-image-converter — opsi `-C`, `-d`, `-b`, `--save-txt`
- https://github.com/chubin/wttr.in — parameter layanan cuaca ASCII
- https://github.com/cowsay-org/cowsay — cowsay dan file .cow
