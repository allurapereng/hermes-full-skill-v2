#!/usr/bin/env python3
"""DRIP-ULANG — kunjungi lagi kontrak yang MEMBAYAR, sesuai cooldown; bukan sekali tembak.

Sumber dua arah:
  1. SEL-HASIL.jsonl  → yang pernah membayar dijadwalkan ulang (default 60 menit, naik bila cooldown)
  2. --sel SEL.jsonl  → kandidat baru dicoba berurutan, maksimal --maks-baru per putaran

Berhenti pada satu kontrak bila 2x berturut revert permanen (not eligible/ended/closed).
Bukti bayar: log Transfer ke wallet kita ATAU saldo kita naik.

  python3 drip_ulang.py --sel SEL.jsonl --maks-baru 8
"""
import argparse, json, random, re, subprocess, time, urllib.parse, urllib.request
from pathlib import Path

CAST = "/root/.foundry/bin/cast"
RPCS = ["https://base.meowrpc.com", "https://mainnet.base.org", "https://base-rpc.publicnode.com"]
PK = Path("/root/.secrets/tm-wallet.key").read_text().strip()
W = "0x40019aeB0eD55914aa25429160a40691507434a0"
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
WETH = "0x4200000000000000000000000000000000000006"
BASE = Path("/root/ladang-dana")
JADWAL = BASE / "DRIP-JADWAL.json"
LED = BASE / "DRIP-ULANG.jsonl"
STOP = BASE / "DRIP-ULANG-STOP"
MIRIP_COOLDOWN = re.compile(r"cooldown|wait|too soon|already|kemudian|detik|seconds|minutes", re.I)
MIRIP_MATI = re.compile(r"not eligible|ended|closed|no reward|nothing|empty|paused|not started|belum", re.I)


def rpc():
    return random.choice(RPCS)


def c(*a, t=90):
    r = subprocess.run([CAST, *a], capture_output=True, text=True, timeout=t)
    return r.stdout.strip(), r.stderr.strip()


def saldo(tok):
    o, _ = c("call", tok, "balanceOf(address)(uint256)", W, "--rpc-url", rpc())
    return int(o.split()[0]) if o and o.split() else 0


def gas():
    o, _ = c("balance", "--rpc-url", rpc(), W)
    return int(o.split()[0]) if o and o.split() else 0


def telegram(teks):
    try:
        tok = ""
        for ln in open("/root/.hermes/.env"):
            if ln.startswith("TELEGRAM_BOT_TOKEN"):
                tok = ln.strip().split()[-1].strip('"').split("=")[-1]
                break
        urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage",
                               urllib.parse.urlencode({"chat_id": "1413126031", "text": teks}).encode(), timeout=20)
    except Exception:
        pass


def muat(path, bawaan):
    try:
        return json.loads(path.read_text())
    except Exception:
        return bawaan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sel", default="")
    ap.add_argument("--maks-baru", type=int, default=6)
    ap.add_argument("--jeda-awal", type=int, default=3600)
    ap.add_argument("--gas-limit", default="200000")
    a = ap.parse_args()
    jadwal = muat(JADWAL, {})
    print(f"jadwal lama: {len(jadwal)} kontrak")
    baru = []
    if a.sel and Path(a.sel).exists():
        baru = [json.loads(l) for l in Path(a.sel).read_text().splitlines() if l.strip()][:a.maks_baru]
    dibayar = 0
    for b in baru:
        kunci = f"{b['addr']}|{b['fn']}"
        if kunci in jadwal:
            continue
        jadwal[kunci] = {"addr": b["addr"], "fn": b["fn"], "sel": b["selector"], "var": 0,
                         "kapan": 0, "bayar": 0, "gagal": 0}
    for kunci, j in list(jadwal.items()):
        if STOP.exists() or gas() < 800_000_000_000_000:
            break
        if j["gagal"] >= 2:
            continue
        if j["kapan"] > time.time():
            continue
        data = j["sel"]
        if "(" in j["fn"]:
            dalam = j["fn"][j["fn"].index("(") + 1:j["fn"].rindex(")")]
            if dalam.strip():
                arg = ""
                for t in [x.strip() for x in dalam.split(",")]:
                    arg += (USDC[2:] if t == "address" else hex(10 ** 30)[2:]).rjust(64, "0")
                data += arg
        u0 = {t: saldo(t) for t in (USDC, WETH)}
        o, e = c("call", j["addr"], data, "--from", W, "--rpc-url", rpc())
        if e:
            if MIRIP_COOLDOWN.search(e):
                j["kapan"] = time.time() + 1800
            elif MIRIP_MATI.search(e):
                j["gagal"] += 1
            else:
                j["gagal"] += 1
            jadwal[kunci] = j
            continue
        tx, err = c("send", j["addr"], data, "--private-key", PK, "--rpc-url", rpc(), "--gas-limit", a.gas_limit, "--async")
        if not tx.startswith("0x"):
            j["gagal"] += 1
            jadwal[kunci] = j
            continue
        st = ""
        for _ in range(12):
            time.sleep(2)
            o2, _ = c("receipt", tx, "--rpc-url", rpc())
            if "status" in o2:
                st = o2
                break
        d = {t: saldo(t) - u0[t] for t in (USDC, WETH)}
        naik = d[USDC] > 0 or d[WETH] > 0
        j["kapan"] = time.time() + (a.jeda_awal if naik else 900)
        j["bayar"] += 1 if naik else 0
        j["gagal"] = 0 if naik else j["gagal"] + 1
        jadwal[kunci] = j
        print(f"{j['addr'][:10]} {j['fn']} USDC+{d[USDC]} WETH+{d[WETH]} {'BAYAR' if naik else 'kosong'}", flush=True)
        LED.open("a").write(json.dumps({"ts": int(time.time()), **j, "tx": tx, "d": d,
                                        "hasil": "BAYAR" if naik else "kosong"}) + "\n")
        if naik:
            dibayar += 1
            telegram(f"DRIP BAYAR\n{j['addr']}\nUSDC {d[USDC]/1e6:.6f} WETH {d[WETH]/1e18:.8f}\ntx {tx}")
    JADWAL.write_text(json.dumps(jadwal, indent=0))
    print(f"selesai · dibayar {dibayar} · jadwal {len(jadwal)}")


if __name__ == "__main__":
    main()
