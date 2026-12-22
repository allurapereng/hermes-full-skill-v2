#!/usr/bin/env python3
"""Gerbang rupa satu halaman: galat konsol, luber, teks terpotong, kontras, LCP.

Pakai:
  python3 cek_visual_ketat.py <url> [--lebar 1440,390] [--tunggu 300] [--json]

Butuh Playwright + Chrome sistem. Set CHROME=/path/ke/chrome bila bukan
/opt/google/chrome/chrome. Keluar 1 bila ada kegagalan (cocok untuk CI/manusia).

Yang diperiksa per lebar:
  - pageerror + console error  (harus 0)
  - luber dokumen              scrollWidth - innerWidth (harus 0)
  - teks terpotong             elemen dengan scrollWidth > clientWidth+2 (kecuali di dalam <pre>)
  - kontras                    rasio < 4,5:1 untuk teks normal (<24px; <18.66px bold)
  - LCP, TTFB, requests, byte
"""
import argparse
import json
import os
import sys

from playwright.sync_api import sync_playwright

CHROME = os.environ.get('CHROME', '/opt/google/chrome/chrome')

JS_CLIP = """() => {
  const out = [];
  document.querySelectorAll('body *').forEach(el => {
    if (el.closest('pre')) return;
    const cs = getComputedStyle(el);
    if (cs.display === 'inline' || cs.visibility === 'hidden') return;
    if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 2)
      out.push({tag: el.tagName, cls: (el.className || '').toString().slice(0, 40),
                sw: el.scrollWidth, cw: el.clientWidth,
                txt: (el.textContent || '').trim().slice(0, 40)});
  });
  return out.slice(0, 15);
}"""

JS_KONTRAS = """() => {
  const parse = s => {
    const m = s.match(/rgba?\\(([^)]+)\\)/);
    if (!m) return null;
    const p = m[1].split(',').map(x => parseFloat(x));
    if (p.length > 3 && p[3] < 0.5) return null;   // latar transparan -> naik ke induk
    return p.slice(0, 3);
  };
  const bgOf = el => {
    let n = el;
    while (n) {
      const p = parse(getComputedStyle(n).backgroundColor);
      if (p) return p;
      n = n.parentElement;
    }
    return [255, 255, 255];
  };
  const out = [];
  document.querySelectorAll('p,span,b,small,h1,h2,h3,h4,code,a,li,summary,td,th,button,label').forEach(el => {
    const txt = (el.textContent || '').trim();
    if (!txt) return;
    if (el.children.length > 0 && el.tagName !== 'A' && el.tagName !== 'BUTTON') return;
    const cs = getComputedStyle(el);
    const fg = parse(cs.color);
    if (!fg) return;
    out.push({t: txt.slice(0, 30), fg, bg: bgOf(el),
              size: parseFloat(cs.fontSize), weight: cs.fontWeight});
  });
  return out;
}"""


def lum(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def rasio(fg, bg):
    a, b = lum(fg), lum(bg)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def periksa(pg, url, tunggu):
    errs = []
    pg.on('console', lambda m: errs.append('console: ' + m.text[:110]) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:110]))
    reqs = []
    pg.on('response', lambda r: reqs.append((r.url, r.status)))
    pg.goto(url, wait_until='networkidle', timeout=60000)
    if tunggu:
        pg.wait_for_timeout(tunggu)
    nav = pg.evaluate("""() => {const n = performance.getEntriesByType('navigation')[0] || {};
        return {ttfb: n.responseStart, dcl: n.domContentLoadedEventEnd, load: n.loadEventEnd,
                transfer: n.transferSize, reqs: performance.getEntriesByType('resource').length};}""")
    lcp = pg.evaluate("""() => new Promise(r => {let v = 0;
        new PerformanceObserver(l => {const e = l.getEntries(); v = e[e.length - 1].startTime;})
          .observe({type: 'largest-contentful-paint', buffered: true});
        setTimeout(() => r(Math.round(v)), 700);})""")
    ovf = pg.evaluate('() => document.documentElement.scrollWidth - window.innerWidth')
    potong = pg.evaluate(JS_CLIP)
    simpul = pg.evaluate(JS_KONTRAS)
    kontras = []
    for x in simpul:
        r = rasio(x['fg'], x['bg'])
        besar = x['size'] >= 24 or (x['size'] >= 18.66 and int(x['weight']) >= 700)
        if r < (3.0 if besar else 4.5):
            kontras.append({'rasio': round(r, 2), 'teks': x['t'], 'fg': x['fg'], 'bg': x['bg'], 'px': x['size']})
    gagal = bool(errs) or ovf > 0 or potong or kontras or [r for r in reqs if r[1] >= 400]
    return {'url': url, 'errs': errs, 'overflow_px': ovf, 'terpotong': potong,
            'kontras_gagal': kontras[:10], 'kontras_gagal_n': len(kontras),
            'lcp_ms': lcp, 'nav': nav, 'http_4xx_5xx': [r for r in reqs if r[1] >= 400],
            'LULUS': not gagal}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('url')
    ap.add_argument('--lebar', default='1440,390')
    ap.add_argument('--tunggu', type=int, default=0, help='ms tambahan setelah networkidle')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    lebar = [int(x) for x in a.lebar.split(',') if x.strip()]
    hasil = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, headless=True,
                              args=['--no-sandbox', '--disable-dev-shm-usage'])
        for w in lebar:
            pg = b.new_page(viewport={'width': w, 'height': 900})
            try:
                hasil.append(periksa(pg, a.url, a.tunggu))
            finally:
                pg.close()
        b.close()
    if a.json:
        print(json.dumps(hasil, indent=1))
    else:
        for h in hasil:
            print('  %s  %s' % (h['url'], 'LULUS' if h['LULUS'] else 'GAGAL'))
            print('    galat konsol %d · luber %d px · terpotong %d · kontras gagal %d · LCP %s ms'
                  % (len(h['errs']), h['overflow_px'], len(h['terpotong']),
                     h['kontras_gagal_n'], h['lcp_ms']))
            for k in h['errs'][:3]:
                print('      !', k)
            for t in h['terpotong'][:3]:
                print('      potong:', t)
            for k in h['kontras_gagal'][:3]:
                print('      kontras:', k)
    sys.exit(0 if all(h['LULUS'] for h in hasil) else 1)


if __name__ == '__main__':
    main()
