#!/usr/bin/env python3
"""
dex_spread_scan.py — Scan DEX price spreads for arbitrage opportunities.

Usage:
    python dex_spread_scan.py ethereum 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2
    python dex_spread_scan.py base 0x940181a94A35A4569E4529A3CDfB74e38FD98631 --min-liq 50000
"""

import json, urllib.request, sys

def scan(chain, token_addr, min_liq=100000):
    url = f'https://api.dexscreener.com/token-pairs/v1/{chain}/{token_addr}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    
    try:
        data = json.loads(urllib.request.urlopen(req, timeout=10).read())
    except Exception as e:
        print(f'ERROR: {e}')
        return

    by_dex = {}
    for p in data:
        dex = p.get('dexId', '')
        quote = p.get('quoteToken', {}).get('symbol', '')
        price = float(p.get('priceUsd', 0) or 0)
        liq = float(p.get('liquidity', {}).get('usd', 0) or 0)
        vol = float(p.get('volume', {}).get('h24', 0) or 0)
        if liq < min_liq:
            continue
        key = f'{dex}/{quote}'
        if key not in by_dex or by_dex[key]['liq'] < liq:
            by_dex[key] = {'price': price, 'liq': liq, 'vol': vol}

    if len(by_dex) < 2:
        print(f'Only {len(by_dex)} DEX with >${min_liq} liquidity — not enough for arb')
        for k, v in sorted(by_dex.items()):
            print(f'  {k:<20} ${v["price"]:<10.4f} liq:${v["liq"]:<10,.0f}')
        return

    prices = [v['price'] for v in by_dex.values()]
    lo, hi = min(prices), max(prices)
    spread_pct = (hi - lo) / lo * 100
    
    print(f'🔥 ARB SCAN — {chain.upper()}')
    print(f'{"DEX":<25} {"PRICE":<12} {"LIQ":<14} {"VOL 24H":<12}')
    print('─' * 63)
    for k in sorted(by_dex.keys()):
        v = by_dex[k]
        print(f'{k:<25} ${v["price"]:<10.4f} ${v["liq"]:<12,.0f} ${v["vol"]:<10,.0f}')
    
    print('─' * 63)
    print(f'📊 LOWEST:  ${lo:.4f}  |  HIGHEST:  ${hi:.4f}')
    print(f'📊 SPREAD:  ${hi-lo:.4f}  ({spread_pct:.2f}%)')
    
    gross = 100000 * spread_pct / 100
    net = gross - 50 - 5  # flash loan fee + gas
    print(f'💰 $100k arb: gross=${gross:.2f}  net=${net:.2f}  {"✅ PROFIT" if net > 0 else "❌ RUGI"}')

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print(f'Usage: {sys.argv[0]} <chain> <token_address> [--min-liq N]')
        print('Examples:')
        print(f'  {sys.argv[0]} ethereum 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2')
        print(f'  {sys.argv[0]} base 0x940181a94A35A4569E4529A3CDfB74e38FD98631')
        sys.exit(1)
    
    chain = sys.argv[1]
    addr = sys.argv[2]
    min_liq = 100000
    
    if '--min-liq' in sys.argv:
        idx = sys.argv.index('--min-liq')
        min_liq = int(sys.argv[idx+1])
    
    scan(chain, addr, min_liq)
