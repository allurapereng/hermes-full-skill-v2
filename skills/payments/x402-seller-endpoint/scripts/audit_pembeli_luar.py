#!/usr/bin/env python3
"""Hitung pembelian pihak LUAR dalam N jam: corong server + on-chain Base (harus cocok).

Pakai:
  python3 audit_pembeli_luar.py --payto 0x... --jam 6 \
      --sendiri 0xpenjual,0xuji,0xsemai [--corong /home/databotm/logs/x402-funnel.jsonl]

Aturan: tanpa --sendiri skrip MENOLAK jalan (kalau tidak, uji sendiri terbaca sebagai pendapatan).
"""
import argparse
import json
import time
import urllib.request
from datetime import datetime, timezone

USDC = '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913'
TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
RPC = ['https://base-rpc.publicnode.com', 'https://base.drpc.org', 'https://mainnet.base.org']


def rpc(method, params):
    body = json.dumps({'jsonrpc': '2.0', 'id': 1, 'method': method, 'params': params}).encode()
    last = None
    for u in RPC:
        try:
            r = urllib.request.Request(u, body, {'Content-Type': 'application/json',
                                                 'User-Agent': 'audit-pembeli/1.0'})
            with urllib.request.urlopen(r, timeout=25) as h:
                d = json.load(h)
            if 'result' in d:
                return d['result']
            last = d.get('error')
        except Exception as e:
            last = str(e)[:80]
    raise RuntimeError('rpc gagal: %s' % last)


def ts_blok(n):
    return int(rpc('eth_getBlockByNumber', [hex(n), False])['timestamp'], 16)


def pindai_onchain(payto, jam, sendiri):
    akhir = int(rpc('eth_blockNumber', []), 16)
    target = ts_blok(akhir) - int(jam * 3600)
    lo, hi = akhir - int(jam * 3600 * 6), akhir  # 6 blok/dtk sebagai batas atas aman
    lo = max(lo, 0)
    while lo < hi:
        mid = (lo + hi) // 2
        if ts_blok(mid) < target:
            lo = mid + 1
        else:
            hi = mid
    mulai = lo
    logs, k = [], mulai
    while k <= akhir:
        e = min(k + 4000, akhir)
        bagian = rpc('eth_getLogs', [{'address': USDC, 'fromBlock': hex(k), 'toBlock': hex(e),
                                      'topics': [TRANSFER, None, '0x' + payto[2:].rjust(64, '0')]}]) or []
        logs += bagian
        k = e + 1
    luar, diri = [], []
    for l in logs:
        dari = ('0x' + l['topics'][1][-40:]).lower()
        butir = {'dari': dari, 'usd': int(l['data'], 16) / 1e6, 'tx': l['transactionHash'],
                 'blok': int(l['blockNumber'], 16)}
        (diri if dari in sendiri else luar).append(butir)
    return {'blok': (mulai, akhir), 'total': len(logs), 'luar': luar, 'diri': len(diri)}


def pindai_corong(path, jam, sendiri):
    batas = time.time() - jam * 3600
    bayar, k402 = [], 0
    for baris in open(path, errors='replace'):
        try:
            d = json.loads(baris)
        except Exception:
            continue
        ts = str(d.get('ts') or '')
        try:
            t = datetime.fromisoformat(ts.replace('Z', '+00:00')).timestamp()
        except Exception:
            continue
        if t < batas:
            continue
        if d.get('kind') == 'bayar':
            bayar.append(d)
        elif d.get('kind') == '402':
            k402 += 1
    luar = [d for d in bayar if (d.get('payer') or '').lower() not in sendiri]
    return {'402': k402, 'bayar': len(bayar), 'luar': luar}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--payto', required=True)
    ap.add_argument('--jam', type=float, default=6)
    ap.add_argument('--sendiri', required=True, help='dompet penjual+uji+semai, pisah koma')
    ap.add_argument('--corong', default='/home/databotm/logs/x402-funnel.jsonl')
    a = ap.parse_args()
    sendiri = {x.strip().lower() for x in a.sendiri.split(',') if x.strip()}
    if not sendiri:
        raise SystemExit('--sendiri kosong: tanpa daftar dompet sendiri hasilnya menipu')
    chain = pindai_onchain(a.payto, a.jam, sendiri)
    print('  on-chain blok %d..%d · transfer %d · luar %d · diri %d' % (
        chain['blok'][0], chain['blok'][1], chain['total'], len(chain['luar']), chain['diri']))
    for x in chain['luar']:
        print('    %s  $%.4f  tx %s' % (x['dari'], x['usd'], x['tx']))
    try:
        c = pindai_corong(a.corong, a.jam, sendiri)
        print('  corong: 402=%d · bayar=%d · luar=%d' % (c['402'], c['bayar'], len(c['luar'])))
        for d in c['luar']:
            print('    %s %-20s %s ua=%s' % (str(d.get('ts'))[11:19], d.get('rute'),
                                             (d.get('payer') or '')[:12], (d.get('ua') or '')[:40]))
    except FileNotFoundError:
        print('  corong tidak ada di %s (cari: find / -name x402-funnel.jsonl)' % a.corong)


if __name__ == '__main__':
    main()
