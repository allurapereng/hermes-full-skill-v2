# Headless-Chrome screenshot of a live endpoint (use BEFORE Pillow when a real capture is possible)

## Headless-Chrome screenshot of a live endpoint (use BEFORE Pillow when a real capture is possible)

For a genuine visual of an HTTP response (metrics page, JSON body, error page) you do not need a
browser tab or a base64 round-trip through the conversation — write the PNG straight to disk:

```bash
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --no-sandbox \
  --hide-scrollbars --user-data-dir="D:/.../hl-shot" --user-agent="$UA" \
  --window-size=1280,1000 --screenshot="D:/.../evidence/metrics_screenshot.png" "https://host/metrics"
```

Then **verify it before embedding** — a blank or error-page screenshot inside a PDF is the fastest
way to lose triager trust. Two checks, neither of which needs a vision model:

```bash
# ink check: unique==1 or min==max ⇒ blank ⇒ throw it away
python3 -c "from PIL import Image;px=list(Image.open('metrics_screenshot.png').convert('L').getdata());print('unique',len(set(px)),'min',min(px),'max',max(px))"
# content check: prints the rendered DOM (for text/plain Chrome wraps it in <pre>)
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --dump-dom --user-data-dir="D:/.../hl2" "$URL" | head -c 400
```

Embed with `--dump-dom` output quoted in the PDF caption as the machine-readable counterpart, so the
artifact proves both what the endpoint emitted and how it rendered. Note `--headless=new` still
returns the real page for a WAF-free endpoint; if the shot comes back as a challenge/error page, say
so rather than shipping it.



