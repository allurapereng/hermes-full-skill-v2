#!/usr/bin/env python3
"""Bridge USDC Solana -> ETH di Base (Relay) untuk mendanai gas.

Simulasi dulu; kalau fee payer tidak punya SOL, balasannya `InvalidAccountForFee`
dan skrip berhenti dengan pesan jelas. Jalankan: python3 sol_ke_eth.py --usdc 1

Butuh: solders, dompet Solana di /root/tembak/data/dompet.json (rahasia_b58).
"""
import argparse, base64, json, time, urllib.request, urllib.error
from pathlib import Path
from solders.keypair import Keypair
from solders.instruction import Instruction, AccountMeta
from solders.message import MessageV0
from solders.transaction import VersionedTransaction
from solders.pubkey import Pubkey
from solders.hash import Hash

USDC_SOL = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
USDC_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
DEST = "0x40019aeB0eD55914aa25429160a40691507434a0"
RPC = "https://solana-rpc.publicnode.com"
H = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}


def _http1(url, body=None, headers=H, timeout=30):
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode() if body is not None else None,
        headers=headers,
        method="POST" if body is not None else "GET",
    )
    return urllib.request.urlopen(req, timeout=timeout)


def http(url, body=None, headers=H, timeout=30, tries=4):
    """Relay membatasi per-IP: 429 setelah beberapa quote beruntun -> jeda 6-18 detik."""
    for n in range(tries):
        try:
            return _http1(url, body, headers, timeout)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and n < tries - 1:
                time.sleep(6 * (n + 1))
                continue
            raise


def rpc(method, params):
    d = json.loads(http(RPC, {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).read())
    if "error" in d:
        raise RuntimeError(f"{method}: {d['error']}")
    return d["result"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--usdc", type=float, default=1.0)
    ap.add_argument("--dompet", default="/root/tembak/data/dompet.json")
    a = ap.parse_args()
    kp = Keypair.from_base58_string(json.loads(Path(a.dompet).read_text())["rahasia_b58"])
    W = str(kp.pubkey())
    amt = int(a.usdc * 1e6)

    sol = rpc("getBalance", [W])["value"] / 1e9
    print(f"dompet {W} · SOL {sol:.9f} · USDC {a.usdc}")
    if sol == 0:
        print("PERINGATAN: 0 SOL — tx akan gugur di simulasi (InvalidAccountForFee)")

    q = json.loads(http("https://api.relay.link/quote", {
        "user": W, "recipient": DEST, "originChainId": 792703809, "destinationChainId": 8453,
        "originCurrency": USDC_SOL, "destinationCurrency": USDC_BASE,
        "amount": str(amt), "tradeType": "EXACT_INPUT",
    }).read())
    data = q["steps"][0]["items"][0]["data"]

    ins = []
    for i in data["instructions"]:
        raw = i["data"][2:] if i["data"].startswith("0x") else i["data"]
        ins.append(Instruction(
            Pubkey.from_string(i["programId"]),
            bytes.fromhex(raw),
            [AccountMeta(Pubkey.from_string(k["pubkey"]), k["isSigner"], k["isWritable"]) for k in i["keys"]],
        ))
    print(f"instruksi: {len(ins)} · ALT: {len(data.get('addressLookupTableAddresses', []))}")

    bh = rpc("getLatestBlockhash", [{"commitment": "finalized"}])["value"]["blockhash"]
    tx = VersionedTransaction(MessageV0.try_compile(Pubkey.from_string(W), ins, [], Hash.from_string(bh)), [kp])
    b64 = base64.b64encode(bytes(tx)).decode()

    sim = rpc("simulateTransaction", [b64, {"encoding": "base64", "sigVerify": False, "replaceRecentBlockhash": True}])["value"]
    nat = {1: 1, 0: 0}.get(sim.get("err"), None)
    print("simulasi err:", sim.get("err"))
    for lg in (sim.get("logs") or [])[-4:]:
        print("   ", lg[:160])
    if sim.get("err"):
        print("BERHENTI — perbaiki penyebab simulasi sebelum kirim")
        return 2

    sig = rpc("sendTransaction", [b64, {"encoding": "base64", "maxRetries": 3}])
    print("TX:", sig)
    for _ in range(40):
        time.sleep(5)
        st = rpc("getSignatureStatuses", [[sig]])["value"][0]
        if st and st.get("confirmationStatus") in ("confirmed", "finalized"):
            print("status:", st.get("confirmationStatus"), "err:", st.get("err"))
            break
    print("pantau Relay: https://api.relay.link/intents/status?requestId=" + q["requestId"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
