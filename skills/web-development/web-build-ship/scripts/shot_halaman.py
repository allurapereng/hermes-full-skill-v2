#!/usr/bin/env python3
"""shot_halaman.py — jepret halaman SEKALIGUS mengukur gerbangnya.

Kenapa bukan `chrome --headless --screenshot`: untuk halaman ber-canvas/WebGL hasilnya sering kosong,
dan skrip CDP manual gagal bila ada Chrome lain yang sudah memegang port debug
("chrome tidak membuka port debug"). Jalur ini memakai Playwright + Chrome SISTEM.

Pakai interpreter yang punya Playwright, contoh di VPS ini:
  /root/hermes3d/venv/bin/python shot_halaman.py <url> <keluar.png> [lebar] [tinggi] [--penuh] [--pilih "#robot,.kisi"]

Yang dicetak: judul, h1, tinggi dokumen, luber horizontal, jumlah canvas, elemen pilihan
ada/tidak, dan galat konsol — jadi satu perintah = bukti rilis + gerbang mutu.
Kirim PNG-nya ke chat (MEDIA:<path>): operator menilai rupa dari gambar, bukan deskripsi.
"""
import sys

from playwright.sync_api import sync_playwright

CHROME = "/opt/google/chrome/chrome"


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    url, keluar = sys.argv[1], sys.argv[2]
    lebar = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3].isdigit() else 1440
    tinggi = int(sys.argv[4]) if len(sys.argv) > 4 and sys.argv[4].isdigit() else 900
    penuh = "--penuh" in sys.argv
    pilih = ""
    for i, a in enumerate(sys.argv):
        if a == "--pilih" and i + 1 < len(sys.argv):
            pilih = sys.argv[i + 1]
    galat = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--hide-scrollbars"])
        pg = b.new_page(viewport={"width": lebar, "height": tinggi}, device_scale_factor=1)
        pg.on("console", lambda m: galat.append(f"{m.type}: {m.text[:160]}") if m.type == "error" else None)
        pg.on("pageerror", lambda e: galat.append(f"pageerror: {str(e)[:160]}"))
        pg.goto(url, wait_until="load", timeout=60000)
        pg.wait_for_timeout(3200)                       # waktu animasi + fetch data
        pg.screenshot(path=keluar, full_page=penuh)
        judul = pg.title()
        h1 = pg.eval_on_selector("h1", "e=>e.innerText.replace(/\\n/g,' ')") if pg.query_selector("h1") else "(tanpa h1)"
        data = pg.evaluate("""(sel) => {
            const r = document.documentElement;
            const ada = sel ? [...document.querySelectorAll(sel)].map(e => e.tagName.toLowerCase()
              + (e.id ? '#'+e.id : '') + (e.className ? '.'+String(e.className).split(' ')[0] : '')).slice(0, 8) : [];
            return {luber: r.scrollWidth - r.clientWidth, canvas: document.querySelectorAll('canvas').length,
                    tinggi: r.scrollHeight, ada};
        }""", pilih)
        b.close()
    print(f"  judul : {judul}")
    print(f"  h1    : {h1}")
    print(f"  muat  : {keluar}")
    print(f"  ukuran: {lebar}x{tinggi}{' penuh' if penuh else ''} · tinggi dokumen {data['tinggi']}px")
    print(f"  luber horizontal: {data['luber']}px  <- harus 0")
    print(f"  canvas: {data['canvas']}" + (f" · pilihan ada: {data['ada']}" if pilih else ""))
    print(f"  galat konsol: {galat[:5] if galat else 'tidak ada'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
