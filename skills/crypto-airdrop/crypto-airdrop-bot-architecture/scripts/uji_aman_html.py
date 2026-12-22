#!/usr/bin/env python3
"""Uji pembersih pesan HTML Telegram. Jalankan: python3 uji_aman_html.py  (exit 0 = lulus semua)

Dipakai sebelum kirim pesan ber-parse_mode HTML: satu '<' mentah (mis. 'skor 73 < 80')
 membuat Telegram menolak SELURUH pesan.
"""
import re

_TAG_SAH = {"b", "i", "u", "s", "code", "pre", "a", "em", "strong", "del",
            "tg-spoiler", "blockquote", "span"}


def aman_html(teks: str) -> str:
    """Escape setiap '<' yang BUKAN awal tag HTML yang dikenal. Tag sah dibiarkan utuh."""
    keluar, i = [], 0
    while True:
        j = teks.find("<", i)
        if j < 0:
            keluar.append(teks[i:])
            break
        keluar.append(teks[i:j])
        m = re.match(r"<\/?([A-Za-z][A-Za-z0-9-]*)((?:\s[^<>]*)?)>", teks[j:])
        if m and (m.group(1) or "").lower() in _TAG_SAH:
            keluar.append(m.group(0))
            i = j + m.end()
        else:
            keluar.append("&lt;")
            i = j + 1
    return "".join(keluar)


def tanpa_tag(teks: str) -> str:
    """Jaring kedua: buang semua tag -> kirim ulang sebagai teks polos."""
    return re.sub(r"<[^>]{0,80}>", "", teks)


KASUS = [
    ("skor <b>73</b> < 80", "skor <b>73</b> &lt; 80"),
    ("naik dalam &lt;=50 detik", "naik dalam &lt;=50 detik"),
    ("sisa < 0.001 SOL", "sisa &lt; 0.001 SOL"),
    ("<b>LOLOS</b> <i>x</i>", "<b>LOLOS</b> <i>x</i>"),
    ('<a href="https://x.com">link</a>', '<a href="https://x.com">link</a>'),
    ("<foo>bar</foo>", "&lt;foo>bar&lt;/foo>"),
]

if __name__ == "__main__":
    gagal = 0
    for masuk, harap in KASUS:
        dapat = aman_html(masuk)
        ok = dapat == harap
        gagal += 0 if ok else 1
        print(f"{'LULUS' if ok else 'GAGAL'} | {masuk!r} -> {dapat!r}")
        if not ok:
            print(f"        harap: {harap!r}")
    print(f"\n{len(KASUS) - gagal}/{len(KASUS)} lulus")
    raise SystemExit(1 if gagal else 0)
