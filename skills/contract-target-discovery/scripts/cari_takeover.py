#!/usr/bin/env python3
"""PEMINDAI PENGAMBILALIHAN: kontrak minim penjagaan yang bisa diambil / dioper.

Kelas yang dikejar (bobot):
  100 initialize() tanpa penjaga            -> calon proxy BELUM di-init (ambil alih owner)
   90 execute/ multicall tanpa penjaga      -> panggilan sembarang (kendali penuh)
   80 upgradeTo/upgradeToAndCall tanpa auth -> ganti implementasi
   70 setOwner/transferOwnership tanpa auth -> ambil kepemilikan
   60 setter alamat tanpa auth              -> belokkan dana (fee/maker/router/treasury)
   50 withdraw/claim/sweep/rescue/collect   -> tarik saldo ke msg.sender
   40 pause/unpause/kill                    -> DoS
Bukti on-chain: `owner()`/`getOwner()` dipanggil; hasil 0x0 = TANPA PEMILIK (kelas paling berbahaya).

  python3 cari_takeover.py --mode blok --blok 50 --rantai 1,56
"""
import argparse, json, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

D = Path("/root/ladang-dana"); OUT = D / "TAKEOVER-KANDIDAT.jsonl"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0", "Accept": "application/json"}
RPC = {1: "https://ethereum-rpc.publicnode.com", 8453: "https://base-rpc.publicnode.com",
       42161: "https://arbitrum-one-rpc.publicnode.com", 10: "https://optimism-rpc.publicnode.com",
       137: "https://polygon-bor-rpc.publicnode.com", 56: "https://bsc-rpc.publicnode.com"}
SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
GUARD = re.compile(r"onlyOwner|onlyRole|onlyGovernance|onlyAdmin|onlyKeeper|requiresAuth|\bauth\b|hasRole|"
                   r"require\s*\(\s*msg\.sender|_checkOwner|restricted|initializer|reinitializer|onlyProxy", re.I)
KELAS = [
    (100, re.compile(r"function\s+(initialize\w*|init\w*)\s*\(([^)]*)\)", re.I)),
    (90,  re.compile(r"function\s+(execute\w*|exec\w*|multicall\w*|aggregate\w*)\s*\(([^)]*)\)", re.I)),
    (80,  re.compile(r"function\s+(upgradeTo\w*|upgrade\w*)\s*\(([^)]*)\)", re.I)),
    (70,  re.compile(r"function\s+(setOwner|transferOwnership|changeOwner|renounceOwnership)\s*\(([^)]*)\)", re.I)),
    (60,  re.compile(r"function\s+(set(?:Fee|Treasury|Router|Maker|Oracle|Keeper|Operator|Admin|Manager|Recipient|Wallet|Fund|Tax|Beneficiary)\w*)\s*\(([^)]*)\)", re.I)),
    (50,  re.compile(r"function\s+(\w*(?:withdraw|claim|sweep|rescue|collect|emergencyWithdraw|harvest|withdrawAll|drain|take)\w*)\s*\(([^)]*)\)", re.I)),
    (40,  re.compile(r"function\s+(pause|unpause|kill|close)\s*\(([^)]*)\)", re.I)),
]
SEL = {"owner": "0x8da5cb5b", "getOwner": "0x893d20e8", "admin": "0xf851a440"}


def rpc(ch, m, p, t=18):
    d = json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode()
    try:
        r = urllib.request.Request(RPC[ch], data=d, headers={"Content-Type": "application/json", "User-Agent": UA["User-Agent"]})
        return json.loads(urllib.request.urlopen(r, timeout=t).read()).get("result")
    except Exception:
        return None


def get(u, t=30, maks=5_000_000):
    try:
        x = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
        return x.status, x.read(maks).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, type(e).__name__


def sumber(ch, addr):
    k, b = get(f"https://sourcify.dev/server/v2/contract/{ch}/{addr}?fields=all")
    if k != 200:
        return None
    try:
        return json.loads(b).get("sources") or None
    except Exception:
        return None


def owner_onchain(ch, addr):
    for nama, sel in SEL.items():
        h = rpc(ch, "eth_call", [{"to": addr, "data": sel}, "latest"])
        if h and h != "0x" and len(h) >= 42:
            v = "0x" + h[-40:]
            if int(v, 16) == 0:
                return f"{nama}()=0x0", True
            return f"{nama() if False else nama}()={v[:10]}…", False
    return "owner() tidak ada", None


def dari_blok(ch, n):
    kepala = rpc(ch, "eth_blockNumber", [])
    if not kepala:
        return []
    puncak = int(kepala, 16); calon = set()
    for i in range(n):
        b = rpc(ch, "eth_getBlockByNumber", [hex(puncak - i), True])
        for tx in (b or {}).get("transactions") or []:
            if isinstance(tx, dict) and tx.get("to") and len(tx["to"]) == 42:
                calon.add(tx["to"].lower())
        time.sleep(0.04)
    return sorted(calon)


def periksa(ch, addr, ambang):
    bal = rpc(ch, "eth_getBalance", [addr, "latest"])
    if bal is None:
        return None
    nilai = int(bal, 16) / 1e18
    if nilai < ambang:
        return None
    kode = rpc(ch, "eth_getCode", [addr, "latest"]) or "0x"
    if (len(kode) - 2) // 2 < 80:
        return None
    impl = rpc(ch, "eth_getStorageAt", [addr, SLOT, "latest"]) or ""
    src = None; jenis = "langsung"
    if impl and int(impl, 16) != 0:
        impl_a = "0x" + impl[-40:]
        jenis = "proxy→" + impl_a
        src = sumber(ch, impl_a)
    if not src:
        src = sumber(ch, addr)
    temuan = []
    for bobot, rx in KELAS:
        for nama, isi in (src or {}).items():
            teks = (isi or {}).get("content") or ""
            for m in rx.finditer(teks):
                sisa = teks[m.end(): m.end() + 160].split("{")[0]
                if not re.search(r"\b(external|public)\b", sisa) and not m.group(1).lower().startswith("init"):
                    continue
                if re.search(r"\b(internal|private|view|pure)\b", sisa):
                    continue
                if GUARD.search(sisa):
                    continue
                if "address" in (m.group(2) or "") and not m.group(1).lower().startswith(("init", "upgrade", "execute")):
                    continue
                temuan.append({"bobot": bobot, "fungsi": m.group(1), "file": nama,
                               "baris": teks[:m.start()].count("\n") + 1})
                break
    if not temuan:
        return None
    owner, kosong = owner_onchain(ch, addr)
    temuan.sort(key=lambda x: -x["bobot"])
    if kosong:
        for t in temuan:
            if t["bobot"] == 100:
                t["bobot"] = 150
        temuan.sort(key=lambda x: -x["bobot"])
    return {"chain": ch, "addr": addr, "saldo": round(nilai, 8), "jenis": jenis, "owner": owner,
            "owner_kosong": bool(kosong), "temuan": temuan[:8], "skor": sum(t["bobot"] for t in temuan[:3]),
            "ambil": int(time.time())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["blok", "daftar"], default="blok")
    ap.add_argument("--blok", type=int, default=40)
    ap.add_argument("--berkas", help="daftar chain,addr per baris")
    ap.add_argument("--maks", type=int, default=2500)
    ap.add_argument("--ambang", type=float, default=0.0005)
    ap.add_argument("--rantai", default="1,56")
    a = ap.parse_args()
    rantai = [int(x) for x in a.rantai.split(",") if int(x) in RPC]
    rows = []
    if a.mode == "daftar":
        for b in Path(a.berkas).read_text().split("\n"):
            if "," in b:
                c, ad = b.split(",")[:2]
                rows.append((int(c), ad.strip().lower()))
    else:
        for ch in rantai:
            d = dari_blok(ch, a.blok)
            print(f"  chain {ch}: {len(d)} kontrak bertransaksi di {a.blok} blok")
            rows += [(ch, x) for x in d]
    rows = rows[: a.maks]
    print(f"diperiksa {len(rows)} · ambang {a.ambang}")
    hasil = []
    with ThreadPoolExecutor(14) as ex:
        for h in ex.map(lambda r: periksa(r[0], r[1], a.ambang), rows):
            if h:
                hasil.append(h)
    hasil.sort(key=lambda x: (-x["skor"], -x["saldo"]))
    with OUT.open("a") as f:
        for h in hasil:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    print(f"\n=== {len(hasil)} kandidat pengambilalihan · ditulis {OUT}")
    for h in hasil[:15]:
        tanda = " ⚠TANPA-PEMILIK" if h["owner_kosong"] else ""
        print(f"  skor {h['skor']:>3} · chain {h['chain']} {h['addr']} {h['saldo']:.6f}{tanda} · {h['owner']}")
        for t in h["temuan"][:3]:
            print(f"      [{t['bobot']}] {t['fungsi']}() · {t['file'].split('/')[-1]}:{t['baris']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
