#!/usr/bin/env python3
"""Mode RINGAN: bikin css/bootstrap-lite.css dari bootstrap.css ASLI template hotspot.

Aturan CSS diambil APA ADANYA dari bootstrap asli (jadi warna, ukuran, dan tata letak
TIDAK berubah) — hanya aturan yang tidak dipakai yang dibuang. Font ikon glyphicons
dipangkas jadi subset berisi ikon yang benar-benar dipakai. Hasil acuan:
bootstrap.css 142 KB -> ~43 KB, font ikon 44 KB -> ~1,7 KB, halaman login 665 KB -> ~97 KB.

Pakai:
    pip install fonttools brotli
    python3 purge_bootstrap_css.py <folder_template>            # tulis css/bootstrap-lite.css
    python3 purge_bootstrap_css.py <folder_template> --minify   # + minify aman

Sesudah itu: buang <link> bootstrap*.css dari tiap .html dan sisipkan satu
<link href="css/bootstrap-lite.css">, pertahankan css/style.css ASLI, ganti
jquery/bootstrap*.js/modal.js dengan templates/anaz-mini.js.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

TTF = "fonts/glyphicons-halflings-regular.ttf"
SUBSET = "fonts/glyphicons-subset.woff2"

TAG_DASAR = {"html", "body", "*", "a", "p", "h1", "h2", "h3", "h4", "h5", "h6", "small",
             "b", "strong", "i", "em", "img", "table", "thead", "tbody", "tfoot", "tr", "td", "th",
             "ul", "ol", "li", "hr", "font", "button", "input", "select", "textarea", "label",
             "form", "fieldset", "legend", "br", "code", "pre", "blockquote", "figure", "figcaption",
             "span", "div", "marquee", "center", "nav", "main", "section", "header", "footer"}

# kelas struktural bootstrap yang hanya muncul lewat JS/state — harus ikut walau
# tidak tertulis di HTML (kalau tidak, collapse/modal/kolom jadi rusak).
KELAS_STRUKTURAL = """container container-fluid row well panel panel-body panel-heading panel-title
panel-default panel-primary panel-group panel-collapse collapse in modal modal-dialog modal-content
modal-header modal-body modal-footer modal-open modal-backdrop fade show navbar navbar-default
navbar-fixed-top navbar-header navbar-brand navbar-collapse navbar-toggle navbar-nav navbar-right nav
nav-pills icon-bar sr-only btn btn-default btn-block disabled active form-control input-sm table
table-bordered img-responsive text-center text-left text-right text-hide glyphicon carousel
carousel-inner carousel-indicators carousel-control left right item col-xs-4 col-sm-8 col-sm-12
col-sm-offset-2 col-md-4 col-md-6 col-md-8 col-md-10 col-md-offset-1 col-md-offset-3 col-lg-4
open dropdown dropdown-menu alert alert-warning""".split()

BLOK_TAMBAHAN = """/* ---------- tambahan: perilaku modal & kerapian di layar kecil ---------- */
.modal{overflow-y:auto;-webkit-overflow-scrolling:touch}
.modal-open{overflow:hidden}
.modal-backdrop{position:fixed;top:0;right:0;bottom:0;left:0;z-index:1040;background-color:#000}
.modal-backdrop.fade{opacity:0}
.modal-backdrop.in{opacity:.5}
.modal{position:fixed;top:0;right:0;bottom:0;left:0;z-index:1050;display:none;overflow:hidden;outline:0}
.modal.in .modal-dialog{-webkit-transform:translate(0,0);transform:translate(0,0)}
.modal.fade .modal-dialog{-webkit-transition:-webkit-transform .3s ease-out;transition:transform .3s ease-out}
.anaz-keterangan{position:absolute;z-index:1070;background:rgba(0,0,0,.85);color:#fff;font-size:12px;
  padding:6px 9px;border-radius:4px;max-width:240px;opacity:0;transition:opacity .15s;margin-top:-32px}
.anaz-keterangan.tampil{opacity:1}
@media (max-width:767px){
  /* tabel lebar tidak lagi membuat seluruh halaman bisa digeser ke samping */
  .table{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch;max-width:100%}
  .table>tbody>tr>td,.table>thead>tr>th{white-space:nowrap}
  .btn{min-height:42px}
  .btn-xs,.btn-sm{min-height:0}
  .masukan,.form-control{font-size:16px}
  .modal-dialog{margin:10px auto}
}"""


def baca_aturan(teks: str):
    """Hasilkan (media, selector, isi). Pemindai kurung yang sadar blok @media."""
    teks = re.sub(r"/\*[\s\S]*?\*/", "", teks)
    i, n, tumpuk, buf = 0, len(teks), [], ""
    while i < n:
        c = teks[i]
        if c == "@" and teks[i:i + 6] == "@media":
            j = teks.find("{", i)
            tumpuk.append(teks[i:j].strip())
            buf = ""
            i = j + 1
            continue
        if c == "}":
            if tumpuk:
                tumpuk.pop()
            buf = ""
            i += 1
            continue
        if c == "{":
            j = teks.find("}", i)
            if j < 0:
                break
            sel, isi = buf.strip(), teks[i + 1:j].strip()
            media = " and ".join(s for s in tumpuk if s.startswith("@media"))
            if sel and isi:
                yield media, sel, isi
            buf = ""
            i = j + 1
            continue
        buf += c
        i += 1


def relevan(sel: str, dipakai: set) -> bool:
    """Simpan bila tiap bagian selector hanya memakai kelas/tag yang dipakai template."""
    for bagian in sel.split(","):
        b = bagian.strip()
        if not b:
            continue
        kelas = set(re.findall(r"\.([a-zA-Z][\w-]*)", b))
        tag = set(re.findall(r"(?:^|[\s>+~])([a-zA-Z][\w-]*)", b))
        if kelas:
            if kelas.issubset(dipakai):
                return True
            continue
        if tag and tag.issubset(TAG_DASAR):
            return True
        if not tag:
            return True
    return False


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        raise SystemExit(2)
    src = os.path.abspath(sys.argv[1])
    p_boot = os.path.join(src, "css/bootstrap.css")
    if not os.path.exists(p_boot):                       # sudah dipindah ke cadangan
        p_boot = os.path.join(src, "_asli/css/bootstrap.css")
    boot = open(p_boot, encoding="utf-8", errors="replace").read()
    style = open(os.path.join(src, "css/style.css"), encoding="utf-8", errors="replace").read()

    # kelas yang dipakai: dari HTML + dari style.css (agar gaya asli tetap berlaku)
    dipakai = set(KELAS_STRUKTURAL)
    semua_html = []
    for r, ds, fs in os.walk(src):
        ds[:] = [d for d in ds if d not in ("_asli", "_uji")]
        for f in fs:
            if f.endswith(".html"):
                semua_html.append(open(os.path.join(r, f), encoding="utf-8", errors="replace").read())
    gabung = "\n".join(semua_html)
    for m in re.findall(r'class="([^"]*)"', gabung):
        dipakai.update(m.split())
    dipakai.update(re.findall(r"\.([a-zA-Z][\w-]*)", style))
    dipakai.update(re.findall(r"glyphicon-([a-z0-9-]+)", gabung))

    # peta ikon -> codepoint (dari style.css atau bootstrap.css)
    peta = dict(re.findall(r'\.glyphicon-([a-z0-9-]+):before\s*\{\s*content:\s*"\\([0-9a-fA-F]{4})"', style))
    if not peta:
        peta = dict(re.findall(r'\.glyphicon-([a-z0-9-]+):before\s*\{\s*content:\s*"\\([0-9a-fA-F]{4})"', boot))
    ikon = sorted({m for m in re.findall(r"glyphicon-([a-z0-9-]+)", gabung) if m in peta})

    # subset font ikon
    ttf, subset = os.path.join(src, TTF), os.path.join(src, SUBSET)
    if ikon and os.path.exists(ttf):
        unicodes = ",".join("U+" + peta[i].upper() for i in ikon)
        subprocess.run([sys.executable, "-m", "fontTools.subset", ttf, f"--unicodes={unicodes}",
                        "--flavor=woff2", "--layout-features=*", "--no-hinting",
                        "--desubroutinize", f"--output-file={subset}"], check=False)

    bagian = ["/* CSS ringan — aturan diambil apa adanya dari bootstrap.css asli.",
              "   Hanya aturan yang dipakai template yang disertakan supaya tata letak,",
              "   warna, dan ukuran tetap sama seperti versi asli. */", ""]
    if os.path.exists(subset):
        bagian.append("@font-face{font-family:'Glyphicons Halflings';src:url('../" + SUBSET +
                      "') format('woff2');font-weight:400;font-style:normal;font-display:swap}")
        bagian.append(".glyphicon{position:relative;top:1px;display:inline-block;"
                      "font-family:'Glyphicons Halflings';font-style:normal;font-weight:400;line-height:1;"
                      "-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale}")
        bagian += [f'.glyphicon-{x}:before{{content:"\\{peta[x]}"}}' for x in ikon]
        bagian.append("")

    simpan, aturan_kept = {}, 0
    for media, sel, isi in baca_aturan(boot):
        # @font-face glyphicons ASLI dibuang: berkasnya tidak disertakan lagi dan ia
        # akan MENIMPA font subset -> ikon bisa tampil sebagai kotak.
        if "glyphicons-halflings-regular" in isi or "glyphicons-halflings-regular" in sel:
            continue
        if relevan(sel, dipakai):
            simpan.setdefault(media, []).append(f"{sel}{{{isi}}}")
            aturan_kept += 1
    for media, baris in simpan.items():
        if media:
            bagian.append(f"{media}{{")
            bagian += ["  " + b for b in baris]
            bagian.append("}")
        else:
            bagian += baris
        bagian.append("")
    bagian.append(BLOK_TAMBAHAN)
    isi_akhir = "\n".join(bagian)

    if "--minify" in sys.argv:
        # AMAN: buang komentar/indentasi/spasi sekitar { } dan ';'. JANGAN hapus spasi
        # di sekitar ':' — `@media screen and (min-width:…)` bisa jadi `and(` (tidak valid).
        isi_akhir = re.sub(r"/\*[\s\S]*?\*/", "", isi_akhir)
        isi_akhir = re.sub(r"\n\s*", "\n", isi_akhir)
        isi_akhir = re.sub(r"\s*\{\s*", "{", isi_akhir)
        isi_akhir = re.sub(r"\s*\}\s*", "}", isi_akhir)
        isi_akhir = isi_akhir.replace(";}", "}").replace("\n", "")
        assert isi_akhir.count("{") == isi_akhir.count("}"), "kurawal tidak seimbang"
        assert "and(" not in isi_akhir, "minify merusak media query"

    keluar = os.path.join(src, "css/bootstrap-lite.css")
    open(keluar, "w", encoding="utf-8").write(isi_akhir)
    print(f"bootstrap.css {len(boot)//1024} KB -> bootstrap-lite.css {len(isi_akhir)//1024} KB "
          f"| aturan disimpan {aturan_kept} | ikon {len(ikon)}")
    if os.path.exists(subset):
        print(f"font ikon {os.path.getsize(ttf)//1024} KB -> {os.path.getsize(subset)//1024} KB")


if __name__ == "__main__":
    main()
