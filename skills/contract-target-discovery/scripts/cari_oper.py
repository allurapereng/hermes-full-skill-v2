#!/usr/bin/env python3
"""CARI KONTRAK BERSALDO YANG DANANYA BISA DIOPER (fungsi uang tanpa penjaga → msg.sender).

Sumber: dataset publik Sourcify (Parquet harian). Saringan: saldo native ≥ ambang, BUKAN proxy kosong,
fungsi withdraw/claim/sweep/rescue/... tanpa onlyOwner/onlyRole/auth/require(msg.sender), penerima msg.sender.
Keluaran: OPER-KANDIDAT.jsonl + ringkasan; calldata disusun, eksekusi terpisah (butuh gas).

  python3 cari_oper.py --maks 1500 --ambang 0.0005
  python3 cari_oper.py --maks 4000 --ambang 0.0001 --rantai 8453,1
"""
import argparse, json, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

D = Path("/root/ladang-dana")
OUT = D / "OPER-KANDIDAT.jsonl"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0", "Accept": "application/json"}
RPC = {1: "https://ethereum-rpc.publicnode.com", 8453: "https://base-rpc.publicnode.com",
       42161: "https://arbitrum-one-rpc.publicnode.com", 10: "https://optimism-rpc.publicnode.com",
       137: "https://polygon-bor-rpc.publicnode.com", 56: "https://bsc-rpc.publicnode.com",
       43114: "https://api.avax.network/ext/bc/C/rpc", 59144: "https://rpc.linea.build"}
SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
GUARD = re.compile(r"onlyOwner|onlyRole|onlyGovernance|onlyAdmin|onlyKeeper|requiresAuth|\bauth\b|hasRole|"
                   r"require\s*\(\s*msg\.sender|_checkOwner|restricted|onlyProxy|onlyImplementation", re.I)
FUNGSI = re.compile(r"function\s+(\w*(?:withdraw|claim|sweep|rescue|collect|emergencyWithdraw|harvest|"
                    r"withdrawAll|releaseFunds|drain|take|withdrawETH|withdrawTokens)\w*)\s*(?:\(([^)]*)\))"
                    r"([^{;]*)\{", re.I)
BAYAR = re.compile(r"(transfer|call|send)\s*[({]?[^;]{0,220}msg\.sender|payable\s*\(\s*msg\.sender\s*\)", re.I)
SELFD = re.compile(r"selfdestruct\s*\(\s*(payable\s*\()?\s*msg\.sender", re.I)
UKURAN_KECIL = 80          # byte kode minimum agar bukan akun EOA/rusak


def rpc(ch, m, p, t=18):
    d = json.dumps({"jsonrpc": "2.0", "id": 1, "method": m, "params": p}).encode()
    try:
        r = urllib.request.Request(RPC[ch], data=d, headers={"Content-Type": "application/json", "User-Agent": UA["User-Agent"]})
        return json.loads(urllib.request.urlopen(r, timeout=t).read()).get("result")
    except Exception:
        return None


def get(u, t=30, maks=5_000_000):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
        return r.status, r.read(maks).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, type(e).__name__


def dataset_terbaru(prefix):
    k, b = get(f"https://export.sourcify.dev/?prefix=v2/{prefix}/", maks=900_000)
    if k != 200:
        return None
    rows = []
    for c in re.findall(r"<Contents>(.*?)</Contents>", b, re.S):
        kk = re.search(r"<Key>([^<]+)</Key>", c)
        tt = re.search(r"<LastModified>([^<]+)</LastModified>", c)
        if kk and tt:
            rows.append((tt.group(1), kk.group(1)))
    rows.sort(reverse=True)
    return rows[0][1] if rows else None


def sumber(ch, addr):
    k, b = get(f"https://sourcify.dev/server/v2/contract/{ch}/{addr}?fields=all")
    if k != 200:
        return None
    try:
        return json.loads(b).get("sources") or None
    except Exception:
        return None


def analisa_sumber(src):
    out = []
    for nama, isi in (src or {}).items():
        teks = (isi or {}).get("content") or ""
        if "function" not in teks:
            continue
        for m in FUNGSI.finditer(teks):
            fn, params, sisa = m.group(1), (m.group(2) or ""), m.group(3)
            if fn.startswith("_") or not re.search(r"\b(external|public)\b", sisa):
                continue                        # harus benar-benar bisa dipanggil dari luar
            if re.search(r"\b(internal|private|view|pure)\b", sisa):
                continue
            if GUARD.search(sisa):
                continue
            badan = teks[m.end(): m.end() + 600]
            if not BAYAR.search(badan):
                continue
            if "(" in params and "address" in params:
                continue                       # butuh argumen alamat: belum tentu bisa dipanggil kosong
            out.append({"fungsi": fn, "file": nama, "baris": teks[:m.start()].count("\n") + 1})
        if SELFD.search(teks):
            out.append({"fungsi": "selfdestruct(msg.sender)", "file": nama, "baris": teks[:SELFD.search(teks).start()].count("\n") + 1})
    return out


def periksa(ch, addr, ambang):
    bal = rpc(ch, "eth_getBalance", [addr, "latest"])
    if bal is None:
        return None
    nilai = int(bal, 16) / 1e18
    if nilai < ambang:
        return None
    kode = rpc(ch, "eth_getCode", [addr, "latest"]) or "0x"
    if (len(kode) - 2) // 2 < UKURAN_KECIL:
        return None
    impl = rpc(ch, "eth_getStorageAt", [addr, SLOT, "latest"]) or ""
    target_src = None
    jenis = "langsung"
    if impl and int(impl, 16) != 0:
        impl_addr = "0x" + impl[-40:]
        jenis = "proxy→" + impl_addr
        target_src = sumber(ch, impl_addr)
    if not target_src:
        target_src = sumber(ch, addr)
    kandidat = analisa_sumber(target_src)
    if not kandidat:
        return None
    return {"chain": ch, "addr": addr, "saldo": round(nilai, 8), "jenis": jenis,
            "kandidat": kandidat[:6], "ambil": int(time.time())}


def dari_blok(ch, jumlah_blok):
    """Kumpulkan alamat KONTRAK yang baru MENERIMA nilai native (kandidat pemegang dana)."""
    kepala = rpc(ch, "eth_blockNumber", [])
    if not kepala:
        return []
    puncak = int(kepala, 16)
    calon = set()
    for i in range(jumlah_blok):
        b = rpc(ch, "eth_getBlockByNumber", [hex(puncak - i), True])
        for tx in (b or {}).get("transactions") or []:
            if not isinstance(tx, dict):
                continue
            to = tx.get("to")
            try:
                nilai = int(tx.get("value") or "0x0", 16)
            except Exception:
                nilai = 0
            if to and to.startswith("0x") and len(to) == 42 and nilai > 0:
                calon.add(to.lower())
        time.sleep(0.05)
    return sorted(calon)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["dataset", "blok"], default="dataset")
    ap.add_argument("--blok", type=int, default=60)
    ap.add_argument("--maks", type=int, default=800)
    ap.add_argument("--ambang", type=float, default=0.0005)
    ap.add_argument("--rantai", default="1,8453,42161,10,137,56")
    a = ap.parse_args()
    rantai = [int(x) for x in a.rantai.split(",") if int(x) in RPC]
    kunci = dataset_terbaru("contract_deployments")
    if not kunci:
        print("dataset tidak terbaca"); return 2
    print("berkas dataset terbaru:", kunci)
    rows = []
    if a.mode == "blok":
        for ch in rantai:
            dapat = dari_blok(ch, a.blok)
            print(f"  chain {ch}: {len(dapat)} kontrak penerima nilai dari {a.blok} blok terakhir")
            rows += [(ch, x) for x in dapat]
            if len(rows) >= a.maks * 3:
                break
        rows = rows[: a.maks * 3]
    else:
        import duckdb
        con = duckdb.connect(); con.execute("LOAD httpfs")
        daftar_rantai = ",".join(str(x) for x in rantai)
        rows = con.execute(f"SELECT chain_id, '0x'||lower(hex(address)) FROM read_parquet('https://export.sourcify.dev/{kunci}')"
                           f" WHERE chain_id IN ({daftar_rantai}) ORDER BY created_at DESC LIMIT {a.maks}").fetchall()
    print(f"diperiksa: {len(rows)} deployment terbaru · ambang {a.ambang} native")
    hasil = []
    with ThreadPoolExecutor(14) as ex:
        for h in ex.map(lambda r: periksa(r[0], r[1], a.ambang), rows):
            if h:
                hasil.append(h)
                print(f"  ✓ chain {h['chain']} {h['addr']} {h['saldo']:.6f} ({h['jenis']}) · " +
                      ", ".join(f"{k['fungsi']}" for k in h["kandidat"][:3]))
    hasil.sort(key=lambda x: -x["saldo"])
    with OUT.open("a") as f:
        for h in hasil:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    print(f"\n=== {len(hasil)} kontrak bisa dioper · ditulis {OUT}")
    for h in hasil[:12]:
        print(f"  {h['chain']} {h['addr']} {h['saldo']:.6f} · {h['kandidat'][0]['fungsi']} @ {h['kandidat'][0]['file']}:{h['kandidat'][0]['baris']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
