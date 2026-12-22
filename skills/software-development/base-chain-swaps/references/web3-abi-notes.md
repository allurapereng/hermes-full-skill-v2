# web3.py v7 ABI Notes

## ERC20 ABI Format

web3.py v7 **requires** proper `{"name":"...","type":"..."}` format in ABI entries.
The shorthand `{"_owner":"address"}` causes `TypeError: The 'type' must be a string`:

```python
# ❌ WRONG — causes TypeError
erc20 = [{"constant":True,"inputs":[{"_owner":"address"}],...}]

# ✅ CORRECT — works in web3.py v7
erc20 = [{"constant":True,"inputs":[{"name":"_owner","type":"address"}],...}]
```

## Best practice: Use JSON file

```python
# Write ABI to a file, then load
import json
abi = json.dumps([{
    "constant": True,
    "inputs": [{"name":"_owner","type":"address"}],
    "name": "balanceOf",
    "outputs": [{"name":"","type":"uint256"}],
    "type": "function"
}])
with open('/tmp/abi.json', 'w') as f:
    f.write(abi)

# In subprocess:
import subprocess
result = subprocess.run(['python3', '-c', f'''
import json
with open("/tmp/abi.json") as f:
    abi = json.load(f)
contract = w3.eth.contract(address=token, abi=abi)
...'''
], capture_output=True, text=True, timeout=60)
```

## Checksum Addresses

web3.py v7 also requires checksummed addresses. Use:

```python
from web3 import Web3
addr = Web3.to_checksum_address('0x...lowercase...')
```

## Common Error Patterns

| Error | Cause | Fix |
|-------|-------|-----|
| `The 'type' must be a string, but got None` | ABI uses shorthand `{"_owner":"address"}` | Use proper `{"name":"_owner","type":"address"}` |
| `web3.py only accepts checksum addresses` | Address passed without checksum | Wrap with `Web3.to_checksum_address()` |
| `invalid literal for int() with base 16: b'\\x00...'` | `eth_call` return value raw bytes not parsed | Use `int.from_bytes(result, 'big')` or `int(result.hex(), 16)` |

## Direct eth_call Workaround

For simple read-only calls (balanceOf, allowance), avoid ABI issues entirely by using raw RPC:

```python
import json, urllib.request

def eth_call(to, data):
    req = urllib.request.Request(RPC, data=json.dumps({
        'jsonrpc':'2.0','method':'eth_call',
        'params':[{'to':to,'data':data},'latest'],'id':1
    }).encode(), headers={'Content-Type':'application/json'})
    return json.loads(urllib.request.urlopen(req,timeout=10).read())['result']

# balanceOf(address) = 0x70a08231 + padded address
selector = '0x70a08231' + '0'*24 + wallet[2:]
result = eth_call(token_address, selector)
balance = int(result, 16)

# allowance(address,address) = 0xdd62ed3e + padded owner + padded spender
selector = '0xdd62ed3e' + '0'*24 + owner[2:] + '0'*24 + spender[2:]
result = eth_call(token_address, selector)
allowance = int(result, 16)
```
