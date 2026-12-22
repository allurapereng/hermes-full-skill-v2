#!/usr/bin/env python3
"""make_listing.py v1.0.0 — susun listing jasa sempit yang lolos field marketplace.
Pakai: python3 make_listing.py --niche "scrape 50 competitor prices to CSV" --buyer "e-commerce ops" --hours 12 --price 15 --out listing.json
Validasi: title<=70, description<=1200, harga 5..25, 3 bullet hasil. Python 3.10+."""
import argparse, json, re

TITLE = "I will {niche} for {buyer} in {hours}h"
BULLETS = ["Deliverable: {niche} in {fmt}",
           "Proof: sample output before you pay the balance",
           "Turnaround: {hours} hours from input; 1 revision included"]
LIMITS = "Limits: max 1 input file / 50 rows per order. No scraping behind login."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--niche", required=True)
    ap.add_argument("--buyer", required=True)
    ap.add_argument("--hours", type=int, required=True)
    ap.add_argument("--price", type=float, required=True)
    ap.add_argument("--fmt", default="CSV")
    ap.add_argument("--out", default="listing.json")
    a = ap.parse_args()
    title = TITLE.format(niche=a.niche, buyer=a.buyer, hours=a.hours)[:70]
    desc = "\n".join([
        "Problem: you need {n} done in {h}h without hiring.".format(n=a.niche, h=a.hours),
        "What you get:",
        *("- " + b.format(niche=a.niche, buyer=a.buyer, hours=a.hours, fmt=a.fmt) for b in BULLETS),
        LIMITS,
        "Price: ${p:.0f} fixed.".format(p=a.price),
    ])
    rec = {"listing_type": "for_hire", "title": title, "description": desc, "category": "data",
           "budget_type": "fixed", "budget_cents": int(round(a.price * 100)),
           "location_type": "remote", "skills_required": ["data-extraction", "csv"]}
    errs = []
    if len(title) > 70: errs.append("title>70")
    if len(desc) > 1200: errs.append("description>1200")
    if not (5 <= a.price <= 25): errs.append("price di luar 5..25")
    if re.search(r"(?i)guaranteed|100%|best in world", desc): errs.append("klaim berlebihan")
    json.dump(rec, open(a.out, "w"), indent=1, ensure_ascii=False)
    print(desc)
    print("\n--- JSON ---")
    print(json.dumps(rec, indent=1, ensure_ascii=False))
    print("VALID" if not errs else "INVALID: " + ",".join(errs))


if __name__ == "__main__":
    main()
