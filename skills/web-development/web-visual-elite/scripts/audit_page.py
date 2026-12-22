#!/usr/bin/env python3
"""audit_page.py — ukur halaman web headless, jangan mengklaim.

Pemakaian:
    python3 audit_page.py http://127.0.0.1:8811/ [--shot /tmp/page.png]

Yang dicetak (JSON): jumlah node per selector, overflow desktop & mobile, error konsol/pageerror,
kontras minimum semua node teks (WCAG AA = 4,5:1), dan elemen terburuk.

Catatan: Chrome di VPS ini ada di /opt/google/chrome/chrome (playwright bundled browser tidak dipasang);
argumen swiftshader diperlukan bila halaman memakai WebGL.
"""
import argparse
import json
import sys

from playwright.sync_api import sync_playwright

CHROME = "/opt/google/chrome/chrome"
ARGS = ["--no-sandbox", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
KONTRAS_JS = """() => {
  const lum = (c) => {
    const m = String(c).match(/[\\d.]+/g);
    if (!m || m.length < 3) return null;
    const [r, g, b] = m.slice(0, 3).map(Number).map(v => {
      v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const bgOf = (n) => {
    let e = n;
    while (e) {
      const c = getComputedStyle(e).backgroundColor;
      if (c && c !== 'rgba(0, 0, 0, 0)' && c !== 'transparent') return c;
      e = e.parentElement;
    }
    return 'rgb(255, 255, 255)';
  };
  const rows = [];
  document.querySelectorAll('p,span,b,li,h1,h2,h3,h4,small,dt,dd,i,a,button,td').forEach(n => {
    if (!n.textContent.trim() || n.children.length) return;
    const st = getComputedStyle(n);
    if (st.visibility === 'hidden' || st.display === 'none' || Number(st.opacity) < 0.5) return;
    const l1 = lum(st.color), l2 = lum(bgOf(n));
    if (l1 === null || l2 === null) return;
    const r = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    if (r < 4.5) rows.push({ ratio: +r.toFixed(2), tag: n.tagName, cls: n.className,
                             text: n.textContent.trim().slice(0, 30), size: st.fontSize });
  });
  return rows.sort((a, b) => a.ratio - b.ratio).slice(0, 8);
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--shot", default="/tmp/page.png")
    a = ap.parse_args()

    out = {"url": a.url}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=ARGS)
        pg = b.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=2)
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:160]))
        pg.on("console", lambda m: errs.append("console: " + m.text[:160]) if m.type == "error" else None)
        pg.goto(a.url, wait_until="networkidle")
        pg.wait_for_timeout(900)

        out["title"] = pg.title()
        out["counts"] = pg.evaluate("""() => {
          const s = {cards: '.card', briefs: '.briefs li', numbers: '.numbers__list li', rows: 'tbody tr',
                     pins: '#map svg circle', stats: 'dd'};
          const o = {}; for (const k in s) o[k] = document.querySelectorAll(s[k]).length; return o;
        }""")
        out["overflow_desktop"] = pg.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1")
        pg.screenshot(path=a.shot, full_page=False)

        pg.set_viewport_size({"width": 390, "height": 844})
        pg.wait_for_timeout(600)
        out["overflow_mobile"] = pg.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1")
        pg.screenshot(path=a.shot.replace(".png", "-mobile.png"), full_page=False)

        out["contrast_failures"] = pg.evaluate(KONTRAS_JS)
        out["min_contrast"] = out["contrast_failures"][0]["ratio"] if out["contrast_failures"] else None
        out["errors"] = errs[:6]
        b.close()

    print(json.dumps(out, ensure_ascii=False, indent=1))
    gagal = out["overflow_desktop"] or out["overflow_mobile"] or out["errors"] or out["contrast_failures"]
    sys.exit(0 if not gagal else 1)


if __name__ == "__main__":
    main()
