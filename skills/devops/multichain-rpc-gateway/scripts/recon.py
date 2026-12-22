#!/usr/bin/env python3
"""Recon latensi RPC publik: pilih hulu tercepat per rantai -> recon.json.
Hulu hasil recon dipakai server.py sebagai urutan failover (tercepat dulu).
"""
import json, statistics, time, urllib.request

EVM = {
    'base': ['https://base-rpc.publicnode.com', 'https://mainnet.base.org', 'https://1rpc.io/base', 'https://base.drpc.org'],
    'ethereum': ['https://ethereum-rpc.publicnode.com', 'https://eth.llamarpc.com', 'https://1rpc.io/eth'],
    'arbitrum': ['https://arbitrum-one-rpc.publicnode.com', 'https://arb1.arbitrum.io/rpc'],
    'optimism': ['https://optimism-rpc.publicnode.com', 'https://mainnet.optimism.io'],
    'polygon': ['https://polygon-bor-rpc.publicnode.com', 'https://polygon-rpc.com'],
    'bsc': ['https://bsc-rpc.publicnode.com', 'https://bsc-dataseed.binance.org'],
    'avalanche': ['https://avalanche-c-chain-rpc.publicnode.com', 'https://api.avax.network/ext/bc/C/rpc'],
    'linea': ['https://linea-rpc.publicnode.com', 'https://rpc.linea.build'],
    'scroll': ['https://scroll-rpc.publicnode.com', 'https://rpc.scroll.io'],
    'mantle': ['https://mantle-rpc.publicnode.com', 'https://rpc.mantle.xyz'],
    'zksync': ['https://zksync-era-rpc.publicnode.com', 'https://mainnet.era.zksync.io'],
}
SOL = ['https://api.mainnet-beta.solana.com', 'https://solana-rpc.publicnode.com']


def panggil(url, body, n=5, timeout=8):
    hasil = []
    for _ in range(n):
        t = time.monotonic()
        try:
            r = urllib.request.Request(url, json.dumps(body).encode(),
                                       {'Content-Type': 'application/json', 'User-Agent': 'rpc-recon/1.0'})
            with urllib.request.urlopen(r, timeout=timeout) as h:
                d = json.load(h)
            if 'result' in d or 'error' in d:
                hasil.append((time.monotonic() - t) * 1000)
        except Exception:
            pass
        time.sleep(0.15)
    return None if not hasil else {'n': len(hasil), 'median': round(statistics.median(hasil), 1),
                                   'min': round(min(hasil), 1), 'max': round(max(hasil), 1)}


if __name__ == '__main__':
    out = {}
    for nama, daftar in EVM.items():
        body = {'jsonrpc': '2.0', 'id': 1, 'method': 'eth_blockNumber', 'params': []}
        skor = sorted((s['median'], u, s) for u in daftar for s in [panggil(u, body)] if s)
        out[nama] = [{'url': u, **s} for _, u, s in skor]
        print('  %-10s %s' % (nama, ' · '.join('%s %sms' % (u.replace('https://', ''), s['median']) for _, u, s in skor)))
    body = {'jsonrpc': '2.0', 'id': 1, 'method': 'getSlot', 'params': []}
    skor = sorted((s['median'], u, s) for u in SOL for s in [panggil(u, body)] if s)
    out['solana'] = [{'url': u, **s} for _, u, s in skor]
    print('  %-10s %s' % ('solana', ' · '.join('%s %sms' % (u.replace('https://', ''), s['median']) for _, u, s in skor)))
    json.dump(out, open('recon.json', 'w'), indent=1)
