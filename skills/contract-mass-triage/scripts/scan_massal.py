#!/usr/bin/env python3
"""SCAN MASSAL KONTRAK — saring banyak kontrak, tinggalkan kandidat yang layak PoC.

HANYA MEMBACA & MELAPORKAN. Skrip ini tidak menandatangani/mengirim transaksi apa pun;
dana tidak pernah dipindahkan dari kontrak milik orang lain. PoC dijalankan di fork lokal.

Contoh:
  python3 scan_massal.py --sumber defillama --maks 40 --chain Ethereum
  python3 scan_massal.py --addr 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913 --chain 8453

Keluaran: KONTRAK-SCAN.jsonl (append) + ringkasan peringkat risiko.
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.request
from pathlib import Path

D = Path("/root/ladang-dana")
KELUARAN = D / "KONTRAK-SCAN.jsonl"
CACHE = D / "cache-sourcify"
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0", "Accept": "application/json"}
RPC = {
    1:    "https://ethereum-rpc.publicnode.com",
    8453: "https://base-rpc.publicnode.com",
    42161:"https://arbitrum-one-rpc.publicnode.com",
    10:   "https://optimism-rpc.publicnode.com",
}
SLOT_IMPL = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
POLA = {
    "withdraw-tanpa-guard": r"function\s+\w*(withdraw|claim|sweep|rescue|drain|emergencyWithdraw)\w*\s*\([^)]*\)[^{]*(?!onlyOwner|onlyRole|onlyGovernance|onlyAdmin|onlyKeeper|requiresAuth|auth\b|restricted\b|require\s*\(\s*msg\.sender)",
    "delegatecall": r"delegatecall\s*\(",
    "selfdestruct": r"selfdestruct\s*\(",
    "init-tanpa-penjaga": r"function\s+(initialize|init)\s*\([^)]*\)",
    "oracle-mentah": r"latestAnswer\s*\(|\.getPrice\(\)|slot0\s*\(",
    "transfer-tanpa-cek": r"\.transfer\s*\([^)]*\)\s*;",
    "rounding-bawah": r"\/\s*1e\d+",
    "upgrade-tanpa-guard": r"function\s+upgradeTo\w*\s*\([^)]*\)",
    "timestamp-penentu": r"block\.timestamp\s*[<>=]",
    "tx-origin": r"tx\.origin",
}


def get(u, t=25, maks=800000):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
        return r.status, r.read(maks).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, type(e).__name__


def rpc(chain, metode, params):
    url = RPC.get(chain)
    if not url:
        return None
    d = json.dumps({"jsonrpc": "2.0", "id": 1, "method": metode, "params": params}).encode()
    try:
        r = urllib.request.Request(url, data=d, headers={"Content-Type": "application/json", "User-Agent": UA["User-Agent"]})
        return json.loads(urllib.request.urlopen(r, timeout=30).read().decode()).get("result")
    except Exception:
        return None


def daftar_defillama(maks, saring_chain=None):
    k, b = get("https://api.llama.fi/protocols", t=60, maks=40_000_000)   # berkasnya ~10 MB
    if k != 200:
        print(f"  defillama HTTP {k}")
        return []
    out = []
    for p in json.loads(b):
        addr, chain = p.get("address"), p.get("chain")
        if not addr or not isinstance(addr, str) or not addr.startswith("0x") or len(addr) != 42:
            continue
        if saring_chain and chain != saring_chain:
            continue
        out.append({"name": p.get("name"), "chain": chain, "address": addr,
                    "tvl": p.get("tvl") or 0, "category": p.get("category")})
    out.sort(key=lambda x: -(x["tvl"] or 0))
    return out[:maks]


def chain_ke_id(nama):
    t = {"Ethereum": 1, "Base": 8453, "Arbitrum": 42161, "Optimism": 10}
    return t.get(nama)


def sourcify(chain, addr):
    """Sourcify v1 dihapus; pakai v2 fields=all. Cache di disk (metadata tidak berubah)."""
    c = CACHE / f"{chain}-{addr}.json"
    if c.exists():
        try:
            d = json.loads(c.read_text())
            return d.get("jenis"), d.get("sumber")
        except Exception:
            pass
    k, b = get(f"https://sourcify.dev/server/v2/contract/{chain}/{addr}?fields=all", t=40, maks=8_000_000)
    if k == 200:
        try:
            d = json.loads(b)
            src = d.get("sources") or {}
            if src:
                ringkas = {"sources": {n: {"content": (v or {}).get("content", "")} for n, v in src.items()}}
                c.write_text(json.dumps({"jenis": "v2", "sumber": json.dumps(ringkas)}))
                return "v2", json.dumps(ringkas)
        except Exception:
            pass
    c.write_text(json.dumps({"jenis": None}))
    return None, None


def analisa_bytecode(chain, addr):
    kode = rpc(chain, "eth_getCode", [addr, "latest"])
    if not kode or kode in ("0x", "0x0"):
        return {"ada_kode": False, "panjang": 0, "tanda": []}
    tanda = []
    if SLOT_IMPL[2:14] in kode.lower():
        tanda.append("proxy-eip1967")
    if "f4" in kode.lower() and "delegatecall" not in tanda:
        pass
    return {"ada_kode": True, "panjang": (len(kode) - 2) // 2, "tanda": tanda,
            "impl": rpc(chain, "eth_getStorageAt", [addr, SLOT_IMPL, "latest"]) if "proxy-eip1967" in tanda else None}


def analisa_sumber(meta):
    out = []
    if not meta:
        return out
    try:
        d = json.loads(meta)
    except Exception:
        return out
    sumber = (d.get("sources") or {})
    if not sumber:
        return out
    for nama, isi in list(sumber.items())[:40]:
        teks = (isi.get("content") or "")
        if not teks:
            continue
        for pola, rx in POLA.items():
            for m in re.finditer(rx, teks, re.S | re.I):
                out.append({"file": nama, "baris": teks[:m.start()].count("\n") + 1, "pola": pola,
                            "cuplik": re.sub(r"\s+", " ", m.group(0))[:140]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sumber", choices=["defillama", "addr"], default="defillama")
    ap.add_argument("--maks", type=int, default=25)
    ap.add_argument("--chain", default=None, help="nama (Ethereum/Base/...) atau chainId")
    ap.add_argument("--addr", default=None)
    a = ap.parse_args()
    target = []
    if a.sumber == "addr":
        if not a.addr:
            print("butuh --addr"); return 2
        cid = int(a.chain) if (a.chain or "").isdigit() else (chain_ke_id(a.chain or "") or 1)
        target = [{"name": "(manual)", "chain": a.chain, "address": a.addr, "tvl": 0}]
        target[0]["chainId"] = cid
    else:
        target = daftar_defillama(a.maks, a.chain)
        print(f"target dari DeFiLlama: {len(target)}")
    hasil = []
    for t in target:
        cid = t.get("chainId") or chain_ke_id(str(t.get("chain")))
        if not cid:
            continue
        bc = analisa_bytecode(cid, t["address"])
        jenis, meta = sourcify(cid, t["address"]) if bc["ada_kode"] else (None, None)
        kand = analisa_sumber(meta)
        hasil.append({**t, "chainId": cid, "kode_byte": bc["panjang"], "tanda": bc["tanda"],
                      "sumber": jenis, "kandidat": kand, "ambil": int(time.time())})
        print(f"  {t['name'][:26]:26s} {t['address'][:12]}… kode {bc['panjang']:>6} B · {bc['tanda']} · "
              f"sumber {jenis} · kandidat {len(kand)}")
        time.sleep(1.0)
    with KELUARAN.open("a") as f:
        for h in hasil:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    peringkat = sorted(hasil, key=lambda x: -(len(x["kandidat"]) * 1.0 + (x["tvl"] or 0) / 1e8))
    print("\n=== PERINGKAT (kandidat × risiko + TVL):")
    for h in peringkat[:8]:
        print(f"  kandidat {len(h['kandidat']):>3} · TVL ${(h['tvl'] or 0)/1e6:>9,.1f}jt · {h['name'][:30]:30s} {h['address']}")
    print("\nCATATAN: temuan hanya sah bila alamat IN-SCOPE program berbayar + PoC fork 3× + kehilangan terukur.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
