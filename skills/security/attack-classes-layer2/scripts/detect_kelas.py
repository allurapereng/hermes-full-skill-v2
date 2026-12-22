#!/usr/bin/env python3
"""detect_kelas.py — penguji kelas serangan lapis kedua (A/B) ke kontrak HIDUP.

Murni read-only: pakai `cast call` (RPC). Tidak mengirim transaksi.

Pakai:
  python3 detect_kelas.py --rpc <url> --alamat <addr>[,<addr>...] [--berkas daftar.txt] [--sampel N]

RPC ber-limit: set header via env ETH_RPC_HEADERS="x-api-key: <KEY>" (mis. Tatum) karena
RPC publik (base-rpc.publicnode.com) 429 pada ~1200 req/60s dan membuat hasil TIDAK akurat.

Yang diuji per alamat (kelas A/B — modal gas saja):
  1. owner() == 0x0                      -> kandidat initialize/takeover
  2. initialized() true TAPI owner 0x0   -> renounce + jalur init (takeover)
  3. admin()/ProxyAdmin owner EOA        -> upgrade tanpa timelock
  4. Chainlink: updatedAt basi, minAnswer/maxAnswer band, answeredInRound
  5. ERC-1271 isValidSignature dengan sig sampah -> magic value = palsu
  6. permit: DOMAIN_SEPARATOR ada (indikasi jalur permit)
  7. bridge confirmAt(0x0) == 0          -> pola Nomad
  8. CREATE2 pre-fund: alamat ber-saldo TAPI code kosong

PENJAGA FALSE-POSITIVE (catch-all fallback): kontrak dengan fallback yang membalas data
untuk selector APA PUN (mis. return(0,32)) membuat owner()/admin()/confirmAt() selalu
"menjawab" 0x0/0. Detektor menguji selector acak 0xdeadbeef lebih dulu; bila kontrak tetap
membalas data, hasil view di-down-grade ke catatan (bukan temuan).
"""
import argparse, json, subprocess, sys

CAST = "/root/.foundry/bin/cast"
SIG = {
    "owner": "owner()(address)",
    "initialized": "initialized()(bool)",
    "admin": "admin()(address)",
    "pendingAdmin": "pendingAdmin()(address)",
    "proxiableUUID": "proxiableUUID()(bytes32)",
    "DOMAIN_SEPARATOR": "DOMAIN_SEPARATOR()(bytes32)",
    "decimals": "decimals()(uint8)",
    "description": "description()(string)",
    "latestRoundData": "latestRoundData()(uint80,int256,uint256,uint256,uint80)",
    "confirmAt0": "confirmAt(bytes32)(uint256)",
}
ZERO32 = "0x" + "00" * 32
NOL = "0x0000000000000000000000000000000000000000"


def call(rpc, addr, sig, arg=None, timeout=25):
    cmd = [CAST, "call", addr, sig, "--rpc-url", rpc]
    if arg is not None:
        cmd.append(arg)
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            return None, (r.stderr or r.stdout).strip()[:120]
        return r.stdout.strip(), None
    except Exception as e:
        return None, str(e)[:120]


def balance(rpc, addr):
    r = subprocess.run([CAST, "balance", addr, "--rpc-url", rpc], capture_output=True, text=True, timeout=25)
    try:
        return int(r.stdout.strip())
    except Exception:
        return None


def code(rpc, addr):
    r = subprocess.run([CAST, "code", addr, "--rpc-url", rpc], capture_output=True, text=True, timeout=25)
    return r.stdout.strip()


def fallback_menelan(rpc, addr, timeout=25):
    """True bila kontrak membalas DATA untuk selector acak (catch-all fallback).
    Kontrak seperti ini membuat owner()/admin()/confirmAt() false-positive."""
    r = subprocess.run([CAST, "call", addr, "0xdeadbeef", "--rpc-url", rpc],
                       capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        return False
    out = (r.stdout or "").strip()
    # "0x" = fallback balas kosong (mis. WETH deposit()) -> BUKAN catch-all ber-data
    return bool(out) and out != "0x"


def uji(rpc, addr, hasil):
    t = {"alamat": addr, "temuan": [], "catatan": []}
    if addr.lower() == "0x" + "0" * 40:
        t["catatan"].append("alamat NOL: dilewati (bukan kontrak, saldo milik bersama)")
        hasil.append(t)
        return
    fb = fallback_menelan(rpc, addr)
    if fb:
        t["catatan"].append("catch-all fallback (balas data utk selector acak) -> owner()/admin()/confirmAt() tak dipercaya")
    own, e = call(rpc, addr, SIG["owner"])
    if own and e is None:
        t["owner"] = own
        if own == NOL:
            if fb:
                t["catatan"].append("owner()==0x0 tapi via catch-all fallback -> BUKAN bukti takeover")
            else:
                t["temuan"].append("KELAS-A owner()==0x0 -> kandidat initialize/takeover (uji TX, bukan eth_call)")
    ini, _ = call(rpc, addr, SIG["initialized"])
    if ini is not None:
        t["initialized"] = ini
        if ini in ("true", "True") and t.get("owner") == NOL and not fb:
            t["temuan"].append("KELAS-A initialized=true TAPI owner 0x0 -> renounce + jalur init (takeover)")
    adm, _ = call(rpc, addr, SIG["admin"])
    if adm is not None:
        t["admin"] = adm
        if adm != NOL:
            o2, _ = call(rpc, adm, SIG["owner"])
            t["admin_owner"] = o2
            if o2 and o2 != NOL:
                if o2 != adm and not fb:
                    t["temuan"].append(f"KELAS-A ProxyAdmin milik {o2[:10]}... -> upgradeToAndCall tanpa timelock = takeover total (cek timelock manual)")
                elif o2 == adm:
                    t["catatan"].append("ProxyAdmin self-owned (pola admin immutable) — kurang menarik")
    ld, e2 = call(rpc, addr, SIG["latestRoundData"])
    if ld and e2 is None and not fb:
        parts = [p.strip() for p in ld.split("\n")] if "\n" in ld else [ld]
        if len(parts) >= 5:
            cid = int(parts[0].split()[0]); ans = int(parts[1].split()[0])
            upd = int(parts[3].split()[0]); air = int(parts[4].split()[0])
            t["feed"] = {"roundId": cid, "answer": ans, "updatedAt": upd, "answeredInRound": air}
            if ans <= 0:
                t["temuan"].append("KELAS-A feed answer <= 0 -> harga negatif/nol lolos bila kontrak tak cek")
            if upd == 0:
                t["temuan"].append("KELAS-A updatedAt == 0 -> tidak ada cek staleness")
            if air < cid and cid:
                t["temuan"].append("KELAS-A answeredInRound < roundId -> round basi (stale)")
    r = subprocess.run([CAST, "call", addr, "isValidSignature(bytes32,bytes)(bytes4)", ZERO32, "0x",
                        "--rpc-url", rpc], capture_output=True, text=True, timeout=25)
    out = (r.stdout or "").strip()
    if out.startswith("0x1626ba7e") and not fb:
        t["temuan"].append("KELAS-A isValidSignature(0x0,0x) -> magic value -> ERC-1271 PALSU (signature apa pun diterima)")
    elif out:
        t["catatan"].append(f"isValidSignature -> {out[:12]}")
    ds, _ = call(rpc, addr, SIG["DOMAIN_SEPARATOR"])
    if ds:
        t["catatan"].append("punya DOMAIN_SEPARATOR (jalur permit/EIP-712) -> periksa nonce & chainId di domain")
    c0, _ = call(rpc, addr, SIG["confirmAt0"], ZERO32)
    if c0 is not None:
        t["confirmAt0"] = c0
        if c0 in ("0", ZERO32):
            if fb:
                t["catatan"].append("confirmAt balas 0 tapi via catch-all fallback -> BUKAN pola Nomad")
            else:
                t["temuan"].append("KELAS-A confirmAt(0x0)==0 -> pola Nomad (root nol diterima)")
    try:
        c = code(rpc, addr)
        if c in ("0x", "0x0") or len(c) <= 2:
            b = balance(rpc, addr)
            if b and b > 0:
                t["temuan"].append(f"KELAS-C CREATE2 pre-fund: saldo {b} wei TAPI code kosong -> bisa di-deploy versi sendiri bila salt tertebak")
    except Exception:
        pass
    if not t["temuan"]:
        t["catatan"].append("tidak ada temuan kelas A/B dari pemeriksaan otomatis ini")
    hasil.append(t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rpc", default="https://base-rpc.publicnode.com")
    ap.add_argument("--alamat", default="")
    ap.add_argument("--berkas", default="")
    ap.add_argument("--sampel", type=int, default=0)
    ap.add_argument("--keluar", default="/root/ladang-dana/HASIL-DETEKSI-KELAS.json")
    a = ap.parse_args()
    addrs = []
    if a.alamat:
        addrs += [x.strip() for x in a.alamat.split(",") if x.strip()]
    if a.berkas:
        for l in open(a.berkas):
            l = l.strip().split()[0] if l.strip() else ""
            if l.startswith("0x") and len(l) == 42:
                addrs.append(l)
    if a.sampel:
        addrs = addrs[: a.sampel]
    addrs = list(dict.fromkeys(addrs))
    print(f"menguji {len(addrs)} alamat via {a.rpc}", flush=True)
    hasil = []
    for i, x in enumerate(addrs, 1):
        uji(a.rpc, x, hasil)
        t = hasil[-1]
        tanda = "TEMUAN" if t["temuan"] else "bersih"
        print(f"[{i}/{len(addrs)}] {x} -> {tanda}: {'; '.join(t['temuan'])[:150] or t['catatan'][:1]}", flush=True)
    json.dump(hasil, open(a.keluar, "w"), indent=1)
    tot = sum(1 for h in hasil if h["temuan"])
    print(f"\nselesai: {tot} alamat ber-temuan dari {len(hasil)} diuji -> {a.keluar}")


if __name__ == "__main__":
    main()
