#!/usr/bin/env python3
"""Cari alamat EIP-7702 berdelegasi penyapu yang saldonya layak, lalu (opsional) sapu secara atomik.

Pemakaian:
  scan_7702.py --rpc URL --kunci PK [--blok 250] [--min 0.00002] [--sapu] [--maks 3]

Kunci bisa berkas (baris pertama) atau hex langsung. Tanpa --sapu hanya memindai.
"""
import argparse
import concurrent.futures as cf
import json
import sys
import time
import urllib.request

SEL = '0x3cf3a025'


def rpc(url, metode, params):
    r = urllib.request.Request(url, json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': metode, 'params': params}).encode(),
                               {'Content-Type': 'application/json', 'User-Agent': 'scan7702/1.0'})
    d = json.load(urllib.request.urlopen(r, timeout=30))
    if 'error' in d:
        raise RuntimeError(d['error'])
    return d['result']


def _rlp_int(n):
    if n == 0:
        return b'\x80'
    b = n.to_bytes((n.bit_length() + 7) // 8, 'big')
    return b if len(b) == 1 and b[0] < 0x80 else bytes([0x80 + len(b)]) + b


def _rlp_bytes(b):
    if len(b) == 1 and b[0] < 0x80:
        return b
    return bytes([0x80 + len(b)]) + b


def _rlp_list(isi):
    badan = b''.join(isi)
    if len(badan) < 56:
        return bytes([0xc0 + len(badan)]) + badan
    panjang = len(badan).to_bytes((len(badan).bit_length() + 7) // 8, 'big')
    return bytes([0xf7 + len(panjang)]) + panjang + badan


def otoritas(auth):
    """Pulihkan EOA pemilik otorisasi dari tanda tangan (EIP-7702)."""
    from eth_utils import keccak
    from eth_keys import keys
    pesan = _rlp_list([_rlp_int(int(auth.get('chainId', '0x1'), 16)),
                       _rlp_bytes(bytes.fromhex(auth['address'][2:])),
                       _rlp_int(int(auth.get('nonce', '0x0'), 16))])
    h = keccak(b'\x05' + pesan)
    v = int(auth.get('yParity', auth.get('v', '0x0')), 16)
    if v >= 27:
        v -= 27
    sig = keys.Signature(vrs=(v, int(auth['r'], 16), int(auth['s'], 16)))
    return '0x' + sig.recover_public_key_from_msg_hash(h).to_canonical_address().hex()


def kumpulkan(url, jumlah):
    kepala = int(rpc(url, 'eth_blockNumber', []), 16)
    kandidat = set()
    blok = list(range(kepala - 1, kepala - jumlah - 1, -1))

    def satu(n):
        try:
            try:
                b = rpc(url, 'eth_getBlockByNumber', [hex(n), True])
            except Exception:
                time.sleep(1.2)
                b = rpc(url, 'eth_getBlockByNumber', [hex(n), True])
            if False:
                pass
            for t in (b or {}).get('transactions', []):
                if t.get('type') == '0x4':
                    for a in t.get('authorizationList') or []:
                        try:
                            kandidat.add((otoritas(a).lower(), a['address'].lower()))
                        except Exception:
                            pass
        except Exception:
            pass
    with cf.ThreadPoolExecutor(8) as ex:
        list(ex.map(satu, blok))
    return kandidat


_DELEGATE_OK = {}


def nilai(url, pasangan, min_wei):
    try:
        return _nilai(url, pasangan, min_wei)
    except Exception:
        return None


def _nilai(url, pasangan, min_wei):
    alamat, delegate = pasangan
    if delegate not in _DELEGATE_OK:
        kode_d = rpc(url, 'eth_getCode', [delegate, 'latest'])
        ukuran = len(kode_d) // 2 - 1
        ok = 100 < ukuran < 2500       # penyapu kecil; akun 4337 jauh lebih besar
        if ok:
            try:
                rpc(url, 'eth_call', [{'from': '0x0000000000000000000000000000000000000001',
                                       'to': alamat, 'data': SEL + '0' * 64}, 'latest'])
            except Exception:
                ok = False
        _DELEGATE_OK[delegate] = ok
    if not _DELEGATE_OK[delegate]:
        return None
    kode = rpc(url, 'eth_getCode', [alamat, 'latest'])
    if not kode.startswith('0xef0100'):
        return None
    saldo = int(rpc(url, 'eth_getBalance', [alamat, 'latest']), 16)
    if saldo < min_wei:
        return None
    return {'alamat': alamat, 'saldo': saldo, 'delegate': delegate}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rpc', default='https://ethereum-rpc.publicnode.com')
    p.add_argument('--kunci')
    p.add_argument('--blok', type=int, default=250)
    p.add_argument('--min', type=float, default=0.00002)
    p.add_argument('--sapu', action='store_true')
    p.add_argument('--maks', type=int, default=3)
    p.add_argument('--naik', action='store_true')
    a = p.parse_args()
    min_wei = int(a.min * 1e18)
    print('memindai %d blok · ambang %.9f ETH' % (a.blok, a.min))
    calon = kumpulkan(a.rpc, a.blok)
    print('alamat ber-otorisasi ditemukan:', len(calon))
    hasil = []
    with cf.ThreadPoolExecutor(12) as ex:
        for r in ex.map(lambda x: nilai(a.rpc, x, min_wei), calon):
            if r:
                hasil.append(r)
    hasil.sort(key=lambda x: x['saldo'] if a.naik else -x['saldo'])
    print('lolos gerbang:', len(hasil))
    for h in hasil[:12]:
        print('  %.12f ETH  %s  delegate %s' % (h['saldo'] / 1e18, h['alamat'], h['delegate']))
    if not a.sapu or not hasil:
        return
    from eth_account import Account
    from eth_utils import to_checksum_address
    pk = open(a.kunci).read().split()[0].removeprefix('0x') if a.kunci and not a.kunci.startswith('0x') else (a.kunci or '').removeprefix('0x')
    akun = Account.from_key(bytes.fromhex(pk))
    gas_harga = int(rpc(a.rpc, 'eth_gasPrice', []), 16)
    for h in hasil[:a.maks]:
        saldo_akun = int(rpc(a.rpc, 'eth_getBalance', [akun.address, 'latest']), 16)
        gas = 150000
        maxfee = int(gas_harga * 2)
        butuh = gas * maxfee
        nilai_topup = 0 if h['saldo'] > butuh * 2 else max(0, int(gas_harga * 3) * 60000)
        if saldo_akun < nilai_topup + gas * maxfee:
            print('  dompet kurang gas, berhenti'); break
        tx = {'to': to_checksum_address(h['alamat']), 'value': nilai_topup, 'data': SEL + '0' * 64, 'gas': gas,
              'maxFeePerGas': maxfee, 'maxPriorityFeePerGas': int(gas_harga),
              'nonce': int(rpc(a.rpc, 'eth_getTransactionCount', [akun.address, 'pending']), 16),
              'chainId': 1, 'type': 2}
        hx = rpc(a.rpc, 'eth_sendRawTransaction', ['0x' + akun.sign_transaction(tx).raw_transaction.hex()])
        print('  kirim', hx)
        for _ in range(30):
            time.sleep(2)
            r = rpc(a.rpc, 'eth_getTransactionReceipt', [hx])
            if r:
                print('   status', r['status'], 'gas', int(r['gasUsed'], 16))
                break


if __name__ == '__main__':
    main()
