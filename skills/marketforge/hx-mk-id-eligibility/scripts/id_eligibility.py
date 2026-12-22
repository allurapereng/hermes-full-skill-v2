#!/usr/bin/env python3
"""id_eligibility.py v1.0.0 — kelayakan Indonesia per rail pembayaran.
Pakai: python3 id_eligibility.py --methods stripe,usdc,paypal [--json]
Tabel aturan as_of 2026-12-21, sumber resmi di id_rules.json. Python 3.10+."""
import argparse, json, os, os.path

RULES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "id_rules.json")
if not os.path.exists(RULES_PATH):
    RULES_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts", "id_rules.json")


def load_rules():
    return json.load(open(RULES_PATH))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--methods", required=True, help="comma list: stripe,wise,paypal,usdc-base,crypto-other,local")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    rules = load_rules()
    ALIAS = {"usdc": "usdc-base", "usdc-base": "usdc-base", "crypto": "crypto-other",
             "sol": "crypto-other", "eth": "crypto-other", "usdt": "crypto-other", "bank": "local"}
    out, kyc = [], False
    for m in [x.strip().lower() for x in a.methods.split(",") if x.strip()]:
        r = rules["rails"].get(ALIAS.get(m, m)) or rules["rails"]["unknown"]
        detail = dict(r); detail["method"] = m
        out.append(detail)
        kyc = kyc or bool(r.get("kyc"))
    prio = {"GO": 0, "GO-CRYPTO": 1, "GO-KYC": 2, "NO-DIRECT": 3, "UNKNOWN": 4}
    out.sort(key=lambda x: prio.get(x["verdict"], 9))
    viable = [x for x in out if x["verdict"] in ("GO", "GO-CRYPTO", "GO-KYC")]
    best = viable[0]["method"] if viable else "NONE"
    res = {"methods": out, "jalur_terpendek": best, "kyc_needed": kyc, "as_of": rules["as_of"],
           "sources": rules["sources"]}
    if a.json:
        print(json.dumps(res, indent=1))
    else:
        for x in out:
            print(f"{x['method']:<12} {x['verdict']:<10} {x['note'][:90]}")
        print("JALUR TERPENDEK:", best, "| KYC:", kyc, "| as_of:", rules["as_of"])


if __name__ == "__main__":
    main()
