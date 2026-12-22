#!/usr/bin/env python3
"""page_audit.py — audit satu halaman seperti yang dilihat pengguna.

Mengukur (bukan menebak):
  · galat konsol + pageerror + request gagal
  · luber horizontal di 1440 dan 390 px (scrollWidth > clientWidth)
  · kontras teks terukur (WCAG 4,5:1 normal, 3:1 teks besar)
  · byte HTML/CSS/JS/gambar (dari request sizes Playwright, bukan tebakan)
  · LCP & CLS dari PerformanceObserver (perkiraan di localhost, bukan angka jaringan)
  · jumlah elemen DOM

Pemakaian:
  page_audit.py http://127.0.0.1:8080/mikrotik/
  page_audit.py https://situs/ --lebar 1440,1024,390 --json
  page_audit.py https://situs/ --ketat        # exit 1 bila gerbang dilanggar
  page_audit.py https://situs/ --tunggu 1500  # tunggu tambahan (ms) sebelum ukur

Butuh playwright (terpasang di VPS ini). Browser: /opt/google/chrome/chrome
(dapat diganti lewat env CHROME_BIN).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

CHROME = os.environ.get("CHROME_BIN") or "/opt/google/chrome/chrome"

# Gerbang byte milik kita (dipilih dari basis ukur halaman sendiri, bukan selera):
BUDGET = {
    "html_kb": 120,      # dokumen HTML tunggal
    "css_kb": 60,        # semua CSS
    "js_kb": 200,        # semua JS first-party
    "img_kb": 1200,      # semua gambar
    "img_satu_kb": 300,  # satu gambar terbesar
}

INIT_LCP = """
window.__lcp = 0; window.__cls = 0;
try {
  new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = Math.max(window.__lcp, e.startTime); })
    .observe({type: 'largest-contentful-paint', buffered: true});
  new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; })
    .observe({type: 'layout-shift', buffered: true});
} catch (e) {}
window.__kontras = () => {
  const px = (s) => parseFloat(s) || 0;
  const rgb = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null;
    const p = m[1].split(',').map(x => parseFloat(x)); return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}; };
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); };
    return 0.2126*f(c.r) + 0.7152*f(c.g) + 0.0722*f(c.b); };
  const ratio = (a, b) => { const l1 = lum(a), l2 = lum(b);
    return (Math.max(l1,l2) + 0.05) / (Math.min(l1,l2) + 0.05); };
  // Latar hanya sah bila berwarna solid: gradien/gambar di jalur induk membuat
  // rasio tak bisa dihitung -> dihitung "tak terukur", bukan gagal.
  const latar = (el) => { let e = el;
    while (e) { const st2 = getComputedStyle(e);
      const c = rgb(st2.backgroundColor);
      if (c && c.a > 0.5) {
        if (st2.backgroundImage && st2.backgroundImage !== 'none' && c.a < 1) return null;
        return c;
      }
      if (st2.backgroundImage && st2.backgroundImage !== 'none') return null;
      e = e.parentElement; }
    return {r:255,g:255,b:255,a:1}; };
  const gagal = []; let dicek = 0, tak_terukur = 0;
  for (const el of document.querySelectorAll('body *')) {
    const st = getComputedStyle(el);
    if (st.visibility === 'hidden' || st.display === 'none' || parseFloat(st.opacity) < 0.2) continue;
    const teks = Array.from(el.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').trim();
    if (!teks || el.children.length > 0) continue;      // hanya simpul teks langsung
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) continue;
    const fg = rgb(st.color); if (!fg) continue;
    const bg = latar(el);
    if (!bg) { tak_terukur++; continue; }
    const ukuran = px(st.fontSize), tebal = parseInt(st.fontWeight) || 400;
    const besar = ukuran >= 24 || (ukuran >= 18.66 && tebal >= 700);
    const perlu = besar ? 3.0 : 4.5;
    const c = ratio(fg, bg); dicek++;
    if (c + 1e-6 < perlu) gagal.push({teks: teks.slice(0, 60), rasio: Math.round(c*100)/100,
                                     perlu, ukuran, tag: el.tagName.toLowerCase()});
  }
  return {dicek, tak_terukur, gagal: gagal.slice(0, 40), jumlah_gagal: gagal.length};
};
window.__luber = () => ({
  scrollWidth: document.documentElement.scrollWidth,
  clientWidth: document.documentElement.clientWidth,
  luber: document.documentElement.scrollWidth - document.documentElement.clientWidth,
  pelaku: Array.from(document.querySelectorAll('body *'))
    .filter(e => e.getBoundingClientRect().right > window.innerWidth + 1)
    .slice(0, 8).map(e => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '')
      + (e.className && typeof e.className === 'string' ? '.' + e.className.split(' ')[0] : '')))
});
"""


def ukur(url: str, lebar_daftar: list[int], tunggu: int) -> dict:
    from playwright.sync_api import sync_playwright

    keluaran = {"url": url, "lebar": {}, "budget": BUDGET}
    with sync_playwright() as p:
        args = {} if not os.path.exists(CHROME) else {"executable_path": CHROME}
        browser = p.chromium.launch(headless=True, args=["--no-sandbox",
                                                          "--disable-dev-shm-usage"], **args)
        for lebar in lebar_daftar:
            ctx = browser.new_context(viewport={"width": lebar, "height": 900},
                                      device_scale_factor=1)
            page = ctx.new_page()
            galat, ditolak, ukuran, buruk = [], [], [], []

            def _konsol(m):
                # "Failed to load resource" sudah dilacak lewat status respons
                # (dan /favicon.ico 404 bukan bug) -> jangan dihitung dua kali.
                if m.type == "error" and not m.text.startswith("Failed to load resource"):
                    galat.append(m.text[:200])

            def _respons(r):
                if r.status >= 400 and "favicon.ico" not in r.url:
                    buruk.append(f"{r.status} {r.request.resource_type} {r.url[:120]}")

            page.on("console", _konsol)
            page.on("response", _respons)
            page.on("pageerror", lambda e: galat.append("pageerror: " + str(e)[:200]))
            page.on("requestfailed", lambda r: ditolak.append(r.url[:160]))
            page.on("requestfinished", lambda r: ukuran.append(r))
            page.add_init_script(INIT_LCP)
            page.goto(url, wait_until="load", timeout=45000)
            if tunggu:
                page.wait_for_timeout(tunggu)
            kontras = page.evaluate("window.__kontras()")
            luber = page.evaluate("window.__luber()")
            dom = page.evaluate("document.querySelectorAll('*').length")
            lcp = page.evaluate("window.__lcp")
            cls = page.evaluate("window.__cls")
            byte = {"html": 0, "css": 0, "js": 0, "img": 0, "img_maks": 0, "lain": 0}
            for r in ukuran:
                try:
                    s = r.sizes()
                except Exception:
                    continue
                n = s.get("responseBodySize", 0) or 0
                t = r.resource_type
                if t == "document":
                    byte["html"] += n
                elif t == "stylesheet":
                    byte["css"] += n
                elif t == "script":
                    byte["js"] += n
                elif t == "image":
                    byte["img"] += n
                    byte["img_maks"] = max(byte["img_maks"], n)
                else:
                    byte["lain"] += n
            keluaran["lebar"][str(lebar)] = {
                "galat_konsol": galat[:8], "jumlah_galat": len(galat),
                "respons_buruk": buruk[:8], "jumlah_respons_buruk": len(buruk),
                "request_gagal": ditolak[:8],
                "luber_px": luber["luber"], "pelaku_luber": luber["pelaku"],
                "kontras": kontras, "dom_elemen": dom,
                "lcp_ms": round(lcp or 0, 1), "cls": round(cls or 0, 4),
                "kb": {k: round(v / 1024, 1) for k, v in byte.items()},
            }
            ctx.close()
        browser.close()
    return keluaran


def nilai_gerbang(h: dict) -> list[str]:
    m = []
    for lebar, d in h["lebar"].items():
        if d["jumlah_galat"]:
            m.append(f"[{lebar}px] {d['jumlah_galat']} galat konsol: {d['galat_konsol'][0][:80]}")
        if d.get("jumlah_respons_buruk"):
            m.append(f"[{lebar}px] {d['jumlah_respons_buruk']} respons >=400: {d['respons_buruk'][0]}")
        if d["luber_px"] > 0:
            m.append(f"[{lebar}px] luber horizontal {d['luber_px']}px ({', '.join(d['pelaku_luber'][:3])})")
        if d["kontras"]["jumlah_gagal"]:
            g = d["kontras"]["gagal"][0]
            m.append(f"[{lebar}px] {d['kontras']['jumlah_gagal']} teks kontras < ambang "
                     f"(mis. '{g['teks'][:40]}' {g['rasio']} < {g['perlu']})")
        kb = d["kb"]
        if kb["html"] > BUDGET["html_kb"]:
            m.append(f"[{lebar}px] HTML {kb['html']} KB > {BUDGET['html_kb']} KB")
        if kb["css"] > BUDGET["css_kb"]:
            m.append(f"[{lebar}px] CSS {kb['css']} KB > {BUDGET['css_kb']} KB")
        if kb["js"] > BUDGET["js_kb"]:
            m.append(f"[{lebar}px] JS {kb['js']} KB > {BUDGET['js_kb']} KB")
        if kb["img"] > BUDGET["img_kb"]:
            m.append(f"[{lebar}px] gambar {kb['img']} KB > {BUDGET['img_kb']} KB")
        if kb["img_maks"] > BUDGET["img_satu_kb"]:
            m.append(f"[{lebar}px] satu gambar {kb['img_maks']} KB > {BUDGET['img_satu_kb']} KB")
    return m


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit halaman (Playwright, headless).")
    ap.add_argument("url")
    ap.add_argument("--lebar", default="1440,390")
    ap.add_argument("--tunggu", type=int, default=600, help="tambahan tunggu (ms)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ketat", action="store_true", help="exit 1 bila gerbang dilanggar")
    a = ap.parse_args()

    lebar = [int(x) for x in a.lebar.split(",") if x.strip()]
    h = ukur(a.url, lebar, a.tunggu)
    m = nilai_gerbang(h)
    h["pelanggaran"] = m
    if a.json:
        print(json.dumps(h, ensure_ascii=False, indent=1))
    else:
        print(f"AUDIT {h['url']}")
        for lebar_s, d in h["lebar"].items():
            kb = d["kb"]
            print(f"  @{lebar_s}px: DOM {d['dom_elemen']} · galat {d['jumlah_galat']} · "
                  f"luber {d['luber_px']}px · kontras gagal {d['kontras']['jumlah_gagal']}"
                  f"/{d['kontras']['dicek']} (tak terukur {d['kontras']['tak_terukur']}) · "
                  f"LCP ~{d['lcp_ms']}ms · CLS {d['cls']}")
            print(f"    byte: HTML {kb['html']} · CSS {kb['css']} · JS {kb['js']} · "
                  f"IMG {kb['img']} (maks {kb['img_maks']}) KB")
        print("GERBANG:", "LULUS" if not m else f"{len(m)} pelanggaran")
        for x in m:
            print("  -", x)
    return 1 if (a.ketat and m) else 0


if __name__ == "__main__":
    sys.exit(main())
