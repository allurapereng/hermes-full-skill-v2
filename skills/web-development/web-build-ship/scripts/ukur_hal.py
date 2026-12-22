#!/usr/bin/env python3
"""Ukur performa satu halaman di browser nyata (Playwright + Chrome sistem).

Pakai:  python3 ukur_hal.py <url> [lebar] [tinggi]
Keluaran JSON: wall_ms, nav{ttfb,dcl,load,transfer,encoded,fcp}, lcp_ms, requests, bytes_transfer.

Butuh interpreter yang punya playwright. Jalur Chrome bisa ditimpa: CHROME=/path/to/chrome.
"""
import json
import os
import sys
import time

from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8080/'
LEBAR = int(sys.argv[2]) if len(sys.argv) > 2 else 1366
TINGGI = int(sys.argv[3]) if len(sys.argv) > 3 else 900
CHROME = os.environ.get('CHROME') or '/opt/google/chrome/chrome'

with sync_playwright() as p:
    kwargs = {'headless': True, 'args': ['--no-sandbox']}
    if os.path.exists(CHROME):
        kwargs['executable_path'] = CHROME
    b = p.chromium.launch(**kwargs)
    c = b.new_context(viewport={'width': LEBAR, 'height': TINGGI})
    pg = c.new_page()
    reqs = []
    pg.on('response', lambda r: reqs.append((r.url, r.status, r.headers.get('content-length'))))
    t0 = time.time()
    pg.goto(URL, wait_until='networkidle', timeout=60000)
    wall = (time.time() - t0) * 1000
    nav = pg.evaluate("""() => {
      const n = performance.getEntriesByType('navigation')[0] || {};
      const fcp = (performance.getEntriesByName('first-contentful-paint')[0] || {}).startTime || null;
      return {ttfb: n.responseStart, dcl: n.domContentLoadedEventEnd, load: n.loadEventEnd,
              transfer: n.transferSize, encoded: n.encodedBodySize, fcp};
    }""")
    lcp = pg.evaluate("""() => new Promise(r => {
      let v = null;
      new PerformanceObserver(l => { const e = l.getEntries(); v = e[e.length - 1].startTime; })
        .observe({type: 'largest-contentful-paint', buffered: true});
      setTimeout(() => r(v), 800);
    })""")
    print(json.dumps({'wall_ms': round(wall), 'nav': nav, 'lcp_ms': lcp, 'requests': len(reqs),
                      'bytes_transfer': sum(int(x[2] or 0) for x in reqs)}, indent=1))
    b.close()
