#!/usr/bin/env python3
"""mpp_memo_verifikasi.py — memo atribusi MPP (32 byte) + decoder TIP-20 `transferWithMemo`.

Bagian tersulit pelunasan MPP sisi PENJUAL adalah MEMBUKTIKAN bahwa sebuah transfer Tempo benar-benar membayar
challenge milik kita. Hitungannya kecil tapi tidak boleh dikarang: di sini ada vektor RESMI dari
`draft-tempo-charge-00` yang bisa dijalankan sendiri sebagai kontrol.

Pakai:
  python3 mpp_memo_verifikasi.py --sapa                              # self-test terhadap vektor resmi
  python3 mpp_memo_verifikasi.py --cek <realm> <challenge_id> <memo> # cocokkan memo ke satu challenge
  python3 mpp_memo_verifikasi.py --tx <hash>                         # ambil tx dari RPC Tempo lalu decode

Batas yang diakui: `--tx` hanya MEMBACA rantai (tanpa gas, tanpa tanda tangan). Single-use challenge TIDAK
ditangani di sini — fungsi serverless tidak punya state antar-instance; butuh KV/berkas terpisah.

Temuan yang menghemat waktu: TIP-20 di Tempo itu PRECOMPILE, jadi `tx.to` ADALAH alamat token (bukan kontrak
terpisah), dan kecepatan blok Tempo tinggi sehingga memindai blok untuk mencari contoh jarang berhasil —
verifikasi jauh lebih murah dengan hash tx yang dikirim klien pada credential.
"""
import json
import os
import sys
import urllib.request

for _v in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
    os.environ.pop(_v, None)      # proses yang dijalankan PM2 bisa mewarisi proxy mati dari sesi lama

from eth_utils import keccak  # noqa: E402

RPC = "https://rpc.tempo.xyz"
VEKTOR_REALM, VEKTOR_ID, VEKTOR_CLIENT = "api.example.com", "kM9xPqWvT2nJrHsY4aDfEb", "my-app"
VEKTOR_MEMO = "0xef1ed712011ece072f76bd8b82350e3a180fb9d0177aa2f3711128fb265e760d"
NAMA_FUNGSI = ("transferWithMemo(address,uint256,bytes32)", "transferWithMemo(address,uint256,bytes32,bytes)")


def memo_atribusi(realm: str, challenge_id: str, client_id: str = "") -> str:
    """32 byte sesuai Table 3 draft-tempo-charge-00."""
    h = keccak(b"mpp")[:4] + b"\x01" + keccak(realm.encode())[:10]
    h += keccak(client_id.encode())[:10] if client_id else b"\x00" * 10
    h += keccak(challenge_id.encode())[:7]
    return "0x" + h.hex()


def memo_cocok(memo: str, realm: str, challenge_id: str) -> bool:
    """Cocokkan HANYA segmen realm + challengeId (clientId tidak ikut dinilai, sesuai spec)."""
    m = str(memo or "").lower().replace("0x", "")
    if len(m) != 64 or not m.startswith("ef1ed71201"):
        return False
    ingin = memo_atribusi(realm, challenge_id).replace("0x", "")
    return m[10:30] == ingin[10:30] and m[50:64] == ingin[50:64]


def selector() -> dict:
    return {keccak(f.encode())[:4].hex(): f for f in NAMA_FUNGSI}


def decode_memo(input_hex: str):
    """(penerima, jumlah, memo) dari input TIP-20 transferWithMemo, atau None bila bukan panggilan itu."""
    h = str(input_hex or "0x").lower().replace("0x", "")
    if len(h) < 8 + 64 * 3 or h[:8] not in selector():
        return None
    b = h[8:]
    return "0x" + b[24:64], int(b[64:128], 16), "0x" + b[128:192]


def rpc(metode, *param, timeout=25):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": metode, "params": list(param)}).encode()
    req = urllib.request.Request(RPC, data=body, headers={"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout)).get("result")


def sapa():
    """Self-test tanpa jaringan: vektor resmi + penolakan + decoder."""
    hasil = []
    hasil.append(("memo vektor resmi", memo_atribusi(VEKTOR_REALM, VEKTOR_ID, VEKTOR_CLIENT) == VEKTOR_MEMO))
    hasil.append(("cocok pada challenge benar", memo_cocok(VEKTOR_MEMO, VEKTOR_REALM, VEKTOR_ID)))
    hasil.append(("tolak challenge lain", not memo_cocok(VEKTOR_MEMO, VEKTOR_REALM, "challengeLain")))
    hasil.append(("tolak memo nol", not memo_cocok("0x" + "00" * 32, VEKTOR_REALM, VEKTOR_ID)))
    sel = sorted(selector())[0]
    p, j, m = decode_memo("0x" + sel + "0" * 24 + "11" * 20 + f"{1234:064x}" + VEKTOR_MEMO[2:])
    hasil.append(("decode TIP-20", p.lower() == "0x" + "11" * 20 and j == 1234 and m == VEKTOR_MEMO))
    for nama, ok in hasil:
        print(f"  {nama:28s}: {'OK' if ok else 'GAGAL'}")
    print(f"  selector memo               : 0x{sel}")
    lulus = all(ok for _, ok in hasil)
    print(f"  HASIL SELF-TEST             : {'LULUS' if lulus else 'GAGAL'}")
    return lulus


if __name__ == "__main__":
    if "--sapa" in sys.argv:
        sys.exit(0 if sapa() else 1)
    if "--cek" in sys.argv:
        i = sys.argv.index("--cek")
        realm, cid, memo = sys.argv[i + 1], sys.argv[i + 2], sys.argv[i + 3]
        print(f"  cocok: {memo_cocok(memo, realm, cid)}")
        print(f"  memo yang seharusnya: {memo_atribusi(realm, cid)}")
        sys.exit(0)
    if "--tx" in sys.argv:
        tx = rpc("eth_getTransactionByHash", sys.argv[sys.argv.index("--tx") + 1])
        if not tx:
            print("  transaksi tidak ditemukan")
            sys.exit(1)
        print(f"  dari : {tx.get('from')}\n  ke   : {tx.get('to')}")
        d = decode_memo(tx.get("input"))
        if not d:
            print("  bukan transferWithMemo (atau selector tak dikenal)")
            sys.exit(1)
        print(f"  penerima: {d[0]}\n  jumlah  : {d[1]}\n  memo    : {d[2]}\n  memo ber-format MPP: {d[2][:12] == '0xef1ed71201'}")
        sys.exit(0)
    print(__doc__)
