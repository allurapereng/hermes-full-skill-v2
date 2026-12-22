#!/usr/bin/env python3
"""Bayar x402 untuk permintaan POST (mis. 402post /v1/posts).

Pakai: bayar_post.py <url> <pkfile> <body.json> [max_usd]
Alur: POST body -> 402 quote -> tanda tangan EIP-3009 -> POST body yang sama + PAYMENT-SIGNATURE.
Butuh eth_account/eth_utils di interpreter yang dipakai (uji dulu: python3 -c 'import eth_account').
"""
import base64
import json
import sys
import time

import requests
from eth_account import Account
from eth_account.messages import encode_typed_data
from eth_utils import to_checksum_address

UA = {'User-Agent': 'x402-buyer/1.0', 'Content-Type': 'application/json'}


def sign_eip3009(pk, to, value, chain_id, token, valid_for=600):
    acct = Account.from_key(pk)
    now = int(time.time())
    nonce = '0x' + __import__('secrets').token_hex(32)
    typed = {
        'types': {
            'EIP712Domain': [{'name': 'name', 'type': 'string'}, {'name': 'version', 'type': 'string'},
                             {'name': 'chainId', 'type': 'uint256'}, {'name': 'verifyingContract', 'type': 'address'}],
            'TransferWithAuthorization': [
                {'name': 'from', 'type': 'address'}, {'name': 'to', 'type': 'address'},
                {'name': 'value', 'type': 'uint256'}, {'name': 'validAfter', 'type': 'uint256'},
                {'name': 'validBefore', 'type': 'uint256'}, {'name': 'nonce', 'type': 'bytes32'}],
        },
        'primaryType': 'TransferWithAuthorization',
        'domain': {'name': 'USD Coin', 'version': '2', 'chainId': chain_id, 'verifyingContract': token},
        'message': {'from': acct.address, 'to': to_checksum_address(to), 'value': int(value),
                    'validAfter': now - 600, 'validBefore': now + valid_for, 'nonce': nonce},
    }
    sig = acct.sign_message(encode_typed_data(full_message=typed)).signature.hex()
    return {'signature': sig if sig.startswith('0x') else '0x' + sig,
            'authorization': {'from': acct.address, 'to': to_checksum_address(to), 'value': str(value),
                              'validAfter': str(now - 600), 'validBefore': str(now + valid_for), 'nonce': nonce}}


def harga(a):
    return int(a.get('maxAmountRequired') or a.get('amount') or 0)


def main():
    url, pkfile, bodyfile = sys.argv[1], sys.argv[2], sys.argv[3]
    batas = float(sys.argv[4]) if len(sys.argv) > 4 else 0.02
    pk = open(pkfile).read().strip()
    if pk.startswith('{'):
        d = json.loads(pk)
        pk = (d.get('private_key') or d.get('privateKey') or d.get('key') or '').strip()
    if not pk.startswith('0x'):
        pk = '0x' + pk
    body = open(bodyfile, 'rb').read()
    s = requests.Session()
    r1 = s.post(url, data=body, headers=UA, timeout=45)
    print('1) belum bayar ->', r1.status_code, r1.text[:300].replace('\n', ' '))
    if r1.status_code != 402:
        print('  bukan 402 (validasi 422 -> perbaiki body dulu); berhenti')
        return
    ch = r1.json()
    ver = ch.get('x402Version', 1)
    acc = ch.get('accepts') or []
    if not acc:
        hd = r1.headers.get('payment-required')
        if hd:
            ch = json.loads(base64.b64decode(hd))
            ver = ch.get('x402Version', 2)
            acc = ch.get('accepts') or (ch.get('resource') or {}).get('accepts') or []
    acc = [a for a in acc if a.get('scheme') == 'exact'
           and str(a.get('network', '')).lower() in ('base', 'eip155:8453')]
    a = min(acc, key=harga)
    val = harga(a)
    print('  quote %.6f USDC -> %s v%s' % (val / 1e6, a.get('payTo'), ver))
    if val / 1e6 > batas:
        print('  di atas batas biaya; berhenti')
        return
    v2 = str(a.get('network', '')).lower().startswith('eip155')
    req = {k: a[k] for k in ('scheme', 'network', 'resource', 'description', 'mimeType', 'payTo',
                             'maxTimeoutSeconds', 'asset', 'extra') if k in a}
    req['amount'] = str(val)
    pl = {'x402Version': 2 if (v2 or int(ver) >= 2) else ver, 'scheme': 'exact',
          'network': a.get('network'),
          'payload': sign_eip3009(pk, a['payTo'], val, 8453, a['asset'], int(a.get('maxTimeoutSeconds') or 600)),
          'accepted': req, 'amount': str(val)}
    hdr = base64.b64encode(json.dumps(pl, separators=(',', ':')).encode()).decode()
    r2 = s.post(url, data=body, headers={**UA, 'X-PAYMENT': hdr, 'PAYMENT-SIGNATURE': hdr}, timeout=90)
    print('2) setelah bayar ->', r2.status_code, r2.text[:1200].replace('\n', ' '))
    xpr = r2.headers.get('X-PAYMENT-RESPONSE') or r2.headers.get('PAYMENT-RESPONSE')
    if xpr:
        try:
            print('  settle:', json.dumps(json.loads(base64.b64decode(xpr)))[:300])
        except Exception:
            print('  settle raw:', xpr[:200])


if __name__ == '__main__':
    main()
