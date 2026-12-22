#!/usr/bin/env python3
"""sapu_daemon.py — penjaga: pantau otorisasi 7702 baru, sapu atomik bila saldo lolos gerbang.

Pemakaian:
  sapu_daemon.py --kunci pk.txt [--rpc URL] [--ambang 0.000012] [--detik 21600] [--chat ID]

Token Telegram dibaca dari env TELEGRAM_BOT_TOKEN (atau TELEGRAM_TOKEN_FILE).
Hanya delegate kelas pemanggil diterima (kode 100..1000 B, CALL>=5, CALLER>=3).
Hentikan lewat `/tmp/SAPU-STOP` atau PID.
"""
import argparse
import json
import os
import time
import urllib.request
from pathlib import Path

SEL = '0x3cf3a025'
MAGIC = b'\x05'


def rpc(url, metode, params):
    r = urllib.request.Request(url, json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': metode, 'params': params}).encode(),
                               {'Content-Type': 'application/json', 'User-Agent': 'sapu7702/1.0'})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if 'error' in d:
        raise RuntimeError(d['error'])
    return d['result']


def rlp_int(n):
    if n == 0:
        return b'\x80'
    b = n.to_bytes((n.bit_length() + 7) // 8, 'big')
    return b if len(b) == 1 and b[0] < 0x80 else bytes([0x80 + len(b)]) + b


def rlp_bytes(b):
    return b if len(b) == 1 and b[0] < 0x80 else bytes([0x80 + len(b)]) + b


def rlp_list(isi):
    badan = b''.join(isi)
    if len(badan) < 56:
        return bytes([0xc0 + len(badan)]) + badan
    p = len(badan).to_bytes((len(badan).bit_length() + 7) // 8, 'big')
    return bytes([0xf7 + len(p)]) + p + badan


def otoritas(auth):
    """Alamat pemilik dari tanda tangan; yParity HARUS 0/1 (bukan 27/28)."""
    from eth_keys import keys
    from eth_utils import keccak
    pesan = rlp_list([rlp_int(int(auth.get('chainId', '0x1'), 16)),
                      rlp_bytes(bytes.fromhex(auth['address'][2:])),
                      rlp_int(int(auth.get('nonce', '0x0'), 16))])
    h = keccak(MAGIC + pesan)
    v = int(auth.get('yParity', '0x0'), 16)
    if v >= 27:
        v -= 27
    return '0x' + keys.Signature(vrs=(v, int(auth['r'], 16), int(auth['s'], 16)))\\
        .recover_public_key_from_msg_hash(h).to_canonical_address().hex()


def token():
    t = os.environ.get('TELEGRAM_BOT_TOKEN')
    if t:
        return t.strip()
    p = os.environ.get('TELEGRAM_TOKEN_FILE')
    if p and Path(p).exists():
        for ln in Path(p).read_text().splitlines():
            if ln.strip().startswith('TELEGRAM_BOT_TOKEN'):
                return ln.split()[-1].strip().strip('"').strip("'")
    return None


def kirim(chat, teks):
    tok = token()
    if not tok:
        return
    body = json.dumps({'chat_id': chat, 'text': teks}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request('https://api.telegram.org/bot%s/sendMessage' % tok, body,
                                                      {'Content-Type': 'application/json'}), timeout=15)
    except Exception:
        pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rpc', default='https://ethereum-rpc.publicnode.com')
    ap.add_argument('--kunci', required=True)
    ap.add_argument('--ambang', type=float, default=0.000012)
    ap.add_argument('--detik', type=int, default=21600)
    ap.add_argument('--chat')
    ap.add_argument('--ledger', default='data/sapu.jsonl')
    a = ap.parse_args()
    from eth_account import Account
    from eth_utils import to_checksum_address
    akun = Account.from_key(bytes.fromhex(Path(a.kunci).read_text().split()[0].removeprefix('0x')))
    ambang = int(a.ambang * 1e18)
    Path(a.ledger).parent.mkdir(parents=True, exist_ok=True)
    sah, diamati = {}, set()

    def log(obj):
        obj['ts'] = time.strftime('%FT%TZ', time.gmtime())
        with open(a.ledger, 'a') as f:
            f.write(json.dumps(obj) + '\n')
        print(obj, flush=True)

    def kelas_ok(d):
        if d not in sah:
            b = bytes.fromhex(rpc(a.rpc, 'eth_getCode', [d, 'latest'])[2:])
            sah[d] = 100 < len(b) < 1000 and b.count(0xf1) >= 5 and b.count(0x33) >= 3
        return sah[d]

    def sapu(alamat, saldo):
        harga = int(rpc(a.rpc, 'eth_gasPrice', []), 16)
        gas, maxfee = 150000, int(harga * 3)
        wallet = int(rpc(a.rpc, 'eth_getBalance', [akun.address, 'latest']), 16)
        if wallet < gas * maxfee * 2:
            log({'jenis': 'kurang_gas', 'wallet': wallet})
            return False
        tx = {'to': to_checksum_address(alamat), 'value': 0, 'data': SEL + '0' * 64, 'gas': gas,
              'maxFeePerGas': maxfee, 'maxPriorityFeePerGas': int(harga * 2),
              'nonce': int(rpc(a.rpc, 'eth_getTransactionCount', [akun.address, 'pending']), 16),
              'chainId': 1, 'type': 2}
        h = rpc(a.rpc, 'eth_sendRawTransaction', ['0x' + akun.sign_transaction(tx).raw_transaction.hex()])
        for _ in range(20):
            time.sleep(2)
            r = rpc(a.rpc, 'eth_getTransactionReceipt', [h])
            if r:
                sisa = int(rpc(a.rpc, 'eth_getBalance', [alamat, 'latest']), 16)
                log({'jenis': 'sapu', 'alamat': alamat, 'saldo': saldo, 'tx': h, 'status': r['status'], 'sisa': sisa})
                if sisa == 0 and a.chat:
                    kirim(a.chat, 'SAPU 7702 BERHASIL %s %.9f ETH tx %s' % (alamat, saldo / 1e18, h))
                return sisa == 0
        return False

    akhir = time.time() + a.detik
    kepala = int(rpc(a.rpc, 'eth_blockNumber', []), 16)
    while time.time() < akhir and not Path('/tmp/SAPU-STOP').exists():
        try:
            baru = int(rpc(a.rpc, 'eth_blockNumber', []), 16)
            for n in range(kepala + 1, baru + 1):
                b = rpc(a.rpc, 'eth_getBlockByNumber', [hex(n), True]) or {}
                for t in b.get('transactions', []):
                    if t.get('type') != '0x4':
                        continue
                    for auth in t.get('authorizationList') or []:
                        try:
                            if kelas_ok(auth['address'].lower()):
                                diamati.add(otoritas(auth).lower())
                        except Exception:
                            pass
            kepala = baru
            for alamat in list(diamati)[:40]:
                saldo = int(rpc(a.rpc, 'eth_getBalance', [alamat, 'latest']), 16)
                if saldo >= ambang:
                    log({'jenis': 'calon', 'alamat': alamat, 'saldo': saldo})
                    if sapu(alamat, saldo):
                        diamati.discard(alamat)
        except Exception as e:
            log({'jenis': 'galat', 'pesan': str(e)[:120]})
            time.sleep(3)
        time.sleep(4)
    log({'jenis': 'selesai', 'diamati': len(diamati)})


if __name__ == '__main__':
    main()
