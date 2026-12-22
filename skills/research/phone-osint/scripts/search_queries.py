#!/usr/bin/env python3
"""Emit a reverse-lookup query matrix for a phone number. Stdlib only."""
import sys, re


def main():
    if len(sys.argv) < 2:
        print("usage: search_queries.py <number> [country-name]")
        return 1
    raw = sys.argv[1]
    country = sys.argv[2] if len(sys.argv) > 2 else ""
    d = re.sub(r"[^\d+]", "", raw)
    if d.startswith("00"):
        d = "+" + d[2:]
    if not d.startswith("+") and not country:
        print("hint: number has no country code, pass a country name\n")
    nat = d.lstrip("+")
    cc = re.match(r"^\+(\d{1,3})", d)
    cc = cc.group(1) if cc else ""
    trunkless = nat[len(cc):] if cc and nat.startswith(cc) else nat
    spaced = " ".join(re.findall(r".{1,3}", trunkless))
    dashed = "-".join(re.findall(r".{1,4}", trunkless))
    forms = {
        "e164": d,
        "plain": nat,
        "trunk": "0" + trunkless,
        "spaced": f"+{cc} {spaced}".strip(),
        "dashed": f"+{cc}-{dashed}".strip(),
        "quoted": f'"{d}"',
    }
    for label, q in forms.items():
        print(f"[{label}] {q}")
    print()
    for tpl in ('"{q}" penipu', '"{q}" owner', '"{q}" whatsapp',
                '"{q}" alamat', '"{q}" nama', '"{q}" {c} business'):
        print(tpl.format(q=d, c=country).strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
