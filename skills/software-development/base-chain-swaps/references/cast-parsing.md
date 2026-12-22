# Cast Output Parsing — The Decimal Trap

## The Problem

`cast` commands return numeric values as **decimal strings**, NOT hex strings. Using `int(x, 16)` on cast output interprets the decimal string as hex, producing wildly inflated values.

## Examples

```bash
# cast balance returns decimal wei
$ cast balance 0x3A099f...
165278633291496        # ← This is decimal: 0.000165 ETH

# WRONG: int("165278633291496", 16) → massive wrong number
# RIGHT: int("165278633291496")    → 165278633291496 wei = 0.000165 ETH
```

## Safe Parsing Patterns

```python
import subprocess

# Pattern 1: cast balance
result = subprocess.run(['cast', 'balance', wallet, '--rpc-url', rpc], capture_output=True, text=True)
raw = result.stdout.strip().split()[0]  # Get first token only
wei = int(raw)  # ← Use int(x), NOT int(x, 16)
eth = wei / 1e18

# Pattern 2: cast call (returns same decimal format)
result = subprocess.run(['cast', 'call', token, 'balanceOf(address)(uint256)', wallet, '--rpc-url', rpc], capture_output=True, text=True)
raw = result.stdout.strip().split()[0]
wei = int(raw)  # ← Decimal int, not hex!

# Pattern 3: cast to-dec (safe alternative that always works)
result = subprocess.run(['cast', 'to-dec', hex_value], capture_output=True, text=True)
```

## Root Cause

`cast` formats output numbers as human-readable decimal by default. Unlike `curl` + raw RPC which returns `0x`-prefixed hex, cast post-processes the result.

## Safer: Use Raw RPC Calls

For critical balance checks, bypass cast entirely:

```python
import json, urllib.request
req = urllib.request.Request(rpc, data=json.dumps({
    'jsonrpc':'2.0','method':'eth_getBalance','params':[wallet,'latest'],'id':1
}).encode(), headers={'Content-Type':'application/json'})
resp = json.loads(urllib.request.urlopen(req,timeout=10).read())
wei = int(resp['result'], 16)  # ← This IS hex (0x-prefixed from RPC)
eth = wei / 1e18
```

## Quick Test

```python
# If '0.100530 ETH' is suspicious, check:
# 165278633291496 wei / 1e18 = 0.000165 ETH (correct)
# int("165278633291496", 16) / 1e18 = WRONG value
```

## Key: If a number looks too large (e.g. 0.1 ETH when you expect 0.0001 ETH), check your int() base.
