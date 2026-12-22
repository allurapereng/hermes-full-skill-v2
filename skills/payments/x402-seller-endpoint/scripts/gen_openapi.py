#!/usr/bin/env python3
"""gen_openapi.py — rakit openapi.json DISCOVERY untuk origin tepi; harga diambil dari body 402 NYATA.

Kenapa berkas terpisah dari spec di hosting: registry menilai spec 'milik origin' dari `servers` +
penempatannya. Di tepi, /openapi.json disajikan sebagai berkas statis (catch-all rewrite pernah
menelannya sehingga validator berkata 'no OpenAPI spec at this origin').

Dipenuhkan: info.x-guidance + info.contact.email (L4_GUIDANCE_MISSING), x-payment-info {price,protocols}
+ responses.402 tiap rute berbayar, security:[] untuk rute gratis (L2_NO_PAID_ROUTES/L2/L3_AUTH_MODE_MISSING).

CATATAN JUJUR: `protocols` diisi HANYA x402. Tepi MPP hanya MEMANCARKAN header challenge; pelunasan
MPP belum diimplementasikan, jadi mencantumkan mpp = menjanjikan yang belum bisa ditepati.

Pakai: python3 gen_openapi.py [--terbit]
"""
import json
import sys
import urllib.error
import urllib.request

ASAL = "https://data-bot.my.id"
TEPI = "https://mpp-front-one.vercel.app"
KONTAK = "hermes-bb@agentmail.to"
GRATIS = {"/x402/delta.json"}
GUIDANCE = ("Pay-per-call micro-API for agents, billed in USDC on Base via HTTP 402 (x402). "
            "Every paid route answers 402 with an accepts[] quote (v1 'base' + v2 'eip155:8453'); "
            "probe a route's price and payTo before paying. Most routes take one query parameter.")


def ambil_spec():
    req = urllib.request.Request(ASAL + "/openapi.json", headers={"User-Agent": "gen-openapi/1.0"})
    return json.loads(urllib.request.urlopen(req, timeout=40).read())


def ambil_harga(jalur):
    try:
        urllib.request.urlopen(ASAL + jalur, timeout=30)
        return 200, None
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read().decode())
        except Exception:
            return e.code, None
        a = (d.get("accepts") or [{}])[0]
        atom = a.get("maxAmountRequired") or a.get("amount")
        return e.code, (int(atom) if atom and str(atom).isdigit() else None)
    except Exception:
        return None, None


def main(terbit):
    spec = ambil_spec()
    spec["servers"] = [{"url": TEPI}]
    info = spec.setdefault("info", {})
    info["x-guidance"] = GUIDANCE
    info.setdefault("contact", {})["email"] = KONTAK
    berbayar = 0
    for jalur, op in spec["paths"].items():
        for metode, isi in op.items():
            if metode not in ("get", "post", "head"):
                continue
            isi.setdefault("responses", {})
            if jalur in GRATIS:
                isi["security"] = []
                isi["responses"].setdefault("200", {"description": "Successful response"})
                continue
            kode, atom = ambil_harga(jalur)
            if not atom:
                isi["security"] = []
                print(f"  LEWAT {jalur}: harga tak terbaca (http {kode}) -> ditandai gratis")
                continue
            isi["x-payment-info"] = {"price": {"mode": "fixed", "currency": "USD",
                                               "amount": f"{atom / 1e6:.6f}"},
                                     "protocols": [{"x402": {}}]}
            isi["responses"]["402"] = {"description": "Payment Required"}
            berbayar += 1
    print(f"  rute berbayar: {berbayar} | total path: {len(spec['paths'])}")
    keluar = json.dumps(spec, indent=1)
    if terbit:
        open("/root/mpp-vercel/openapi.json", "w").write(keluar)
        print(f"  DITULIS /root/mpp-vercel/openapi.json ({len(keluar)} byte)")
    else:
        print(f"  (uji kering; {len(keluar)} byte siap)")


if __name__ == "__main__":
    main("--terbit" in sys.argv)
