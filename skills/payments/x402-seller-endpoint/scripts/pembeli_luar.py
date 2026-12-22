#!/usr/bin/env python3
"""pembeli_luar.py — siapa dari LUAR yang benar-benar membayar katalog, dibaca dari RANTAI.

Mengapa dari rantai: corong mencatat rute/UA tetapi jendelanya terpotong dan harga tidak disimpan di
barisnya. Log `Transfer` ke wallet penjual adalah sumber yang tidak bisa dibohongi.

Tiga aturan yang membuat angka ini benar (semuanya pernah dilanggar dan menghasilkan laporan palsu):
  1. Pembeli = PENGIRIM log Transfer (topic1). `tx.from` adalah relayer fasilitator, bukan pembeli.
  2. Wallet milik sendiri (penjual, wallet uji, wallet kedua) WAJIB disaring: transfer dari mereka =
     uang berpindah kantong. Tambahkan wallet uji ke SENDIRI **saat wallet itu dibuat**.
  3. Potong per jendela kecil; sebagian RPC membalas kosong secara SENYAP untuk jendela besar, dan
     kosong itu mudah dibaca sebagai "tidak ada pembeli". Jendela gagal dihitung + dilaporkan.

Pakai: python3 pembeli_luar.py [--hari 4]  → tulis PEMBELI-LUAR-BARU.json + ringkasan ke stdout.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.request

PAYTO = "0x40019aeB0eD55914aa25429160a40691507434a0"   # ganti sesuai katalog sendiri
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
SENDIRI = {
    "0x2841d0969492047a14f61d7bce2effe9ab456073": "dompet uji kita",
    "0xd29314496d1026c9e1b545705a57f26889905828": "dompet uji kita",
    PAYTO.lower(): "penjual sendiri (penyemaian)",
}
RPCS = ["https://base-rpc.publicnode.com", "https://1rpc.io/base",
        "https://base.drpc.org", "https://mainnet.base.org"]
BLOK_PER_HARI = 345_600        # Base ~250 ms/blok


def rpc(url: str, method: str, params: list, timeout: int = 40):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(url, data=body,
                                 headers={"Content-Type": "application/json", "User-Agent": "pembeli-luar/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as f:
        return json.loads(f.read().decode())


def head_block() -> int:
    for url in RPCS:
        try:
            r = rpc(url, "eth_blockNumber", [])
            if isinstance(r.get("result"), str):
                return int(r["result"], 16)
        except Exception:  # noqa: BLE001
            continue
    raise SystemExit("semua RPC gagal untuk eth_blockNumber")


def get_logs(frm: int, to: int, chunk: int = 40_000):
    out, gagal, blok = [], 0, frm
    while blok <= to:
        akhir = min(blok + chunk - 1, to)
        for url in RPCS:
            try:
                r = rpc(url, "eth_getLogs", [{"address": USDC,
                                              "topics": [TRANSFER, None, "0x" + PAYTO[2:].lower().zfill(64)],
                                              "fromBlock": hex(blok), "toBlock": hex(akhir)}])
                if "result" in r:
                    out.extend(r["result"] or [])
                    break
            except Exception:  # noqa: BLE001
                continue
        else:
            gagal += 1
        blok = akhir + 1
        time.sleep(0.35)
    return out, gagal


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hari", type=int, default=4, help="lebar jendela mundur (default 4)")
    ap.add_argument("--out", default="PEMBELI-LUAR-BARU.json")
    a = ap.parse_args()

    atas = head_block()
    bawah = atas - a.hari * BLOK_PER_HARI
    print(f"  blok {bawah:,} .. {atas:,}  (~{a.hari} hari)")
    log, gagal = get_logs(bawah, atas)
    print(f"  log Transfer ke payTo: {len(log)}" + (f"  | {gagal} jendela GAGAL diambil" if gagal else ""))

    per: dict[str, dict] = {}
    for row in log:
        topik = row.get("topics") or []
        if len(topik) < 3:
            continue
        dari = ("0x" + topik[1][-40:]).lower()
        catat = per.setdefault(dari, {"tx": 0, "atom": 0})
        catat["tx"] += 1
        catat["atom"] += int(row.get("data") or "0x0", 16)

    luar = {k: v for k, v in per.items() if k not in SENDIRI}
    sendiri = {k: v for k, v in per.items() if k in SENDIRI}
    print("\n  === DARI LUAR ===")
    total_tx = total_usd = 0
    for alamat, c in sorted(luar.items(), key=lambda kv: -kv[1]["atom"]):
        print(f"   {alamat}  tx={c['tx']:<3} ${c['atom']/1e6:.6f}")
        total_tx += c["tx"]
        total_usd += c["atom"] / 1e6
    print(f"  TOTAL LUAR: {len(luar)} alamat · {total_tx} tx · ${total_usd:.6f}")
    print(f"  disaring milik sendiri: {len(sendiri)} alamat · {sum(v['tx'] for v in sendiri.values())} tx · "
          f"${sum(v['atom'] for v in sendiri.values())/1e6:.6f}")

    json.dump({"diperiksa_pada": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "blok": {"dari": bawah, "ke": atas}, "log": len(log), "jendela_gagal": gagal,
               "luar": {k: {"tx": v["tx"], "usd": round(v["atom"] / 1e6, 6)} for k, v in luar.items()},
               "sendiri": {k: {"tx": v["tx"], "usd": round(v["atom"] / 1e6, 6), "catatan": SENDIRI[k]}
                           for k, v in sendiri.items()},
               "total_luar": {"alamat": len(luar), "tx": total_tx, "usd": round(total_usd, 6)}},
              open(a.out, "w"), indent=1)
    print(f"  disimpan: {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
