#!/usr/bin/env python3
"""
opportunity_scanner.py — Cron-friendly DEX opportunity scanner.
Returns empty on "no opps" (cron stays silent). Returns detailed report on "found".
Usage:
    python opportunity_scanner.py base  # scan Base chain
"""
import json, urllib.request, sys
from datetime import datetime

BASE_RPC = "https://1rpc.io/base"
CHAINS = {
    'base': {'id': 'base', 'weth': '0x4200000000000000000000000000000000000006'},
    'ethereum': {'id': 'ethereum', 'weth': '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2'},
}

def scan(chain):
    cfg = CHAINS[chain]
    url = f'https://api.dexscreener.com/token-pairs/v1/{cfg["id"]}/{cfg["weth"]}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    data = json.loads(urllib.request.urlopen(req, timeout=15).read())

    from collections import defaultdict
    by_token = defaultdict(list)
    for p in data:
        base = p.get('baseToken', {}).get('symbol', '')
        quote = p.get('quoteToken', {}).get('symbol', '')
        if quote not in ('USDC', 'USDT', 'DAI'):
            continue
        price = float(p.get('priceUsd', 0) or 0)
        liq = float(p.get('liquidity', {}).get('usd', 0) or 0)
        vol = float(p.get('volume', {}).get('h24', 0) or 0)
        if liq < 20000:
            continue
        by_token[base].append({
            'dex': p.get('dexId', ''),
            'price': price, 'liq': liq, 'vol': vol
        })

    opps = []
    for token, entries in by_token.items():
        if len(entries) < 2:
            continue
        prices = [e['price'] for e in entries]
        lo, hi = min(prices), max(prices)
        spread_pct = (hi - lo) / lo * 100
        if spread_pct < 0.3:
            continue
        lo_e = min(entries, key=lambda x: x['price'])
        hi_e = max(entries, key=lambda x: x['price'])
        opps.append({
            'token': token, 'spread': spread_pct,
            'buy': {'dex': lo_e['dex'], 'price': lo, 'liq': lo_e['liq']},
            'sell': {'dex': hi_e['dex'], 'price': hi, 'liq': hi_e['liq']},
        })

    return sorted(opps, key=lambda x: x['spread'], reverse=True)

if __name__ == '__main__':
    chain = sys.argv[1] if len(sys.argv) > 1 else 'base'
    opps = scan(chain)

    if not opps:
        print(f'[SCAN] {chain.upper()} — {datetime.now().strftime("%H:%M")} — no opps')
        sys.exit(0)  # Silent exit — cron stays quiet

    print(f'🔥 OPPORTUNITY — {chain.upper()}')
    for o in opps[:3]:
        print(f'  {o["token"]:<8} spread {o["spread"]:+.2f}%')
        print(f'    BUY  {o["buy"]["dex"]:<12} ${o["buy"]["price"]:<8.2f} liq:${o["buy"]["liq"]:<8,.0f}')
        print(f'    SELL {o["sell"]["dex"]:<12} ${o["sell"]["price"]:<8.2f} liq:${o["sell"]["liq"]:<8,.0f}')
        print(f'    $100k gross: ${100000*o["spread"]/100:.2f}')
