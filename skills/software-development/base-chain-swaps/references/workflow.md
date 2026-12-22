# Workflow

## Workflow

### 1. Approve TokenTransferProxy

Before any swap, approve the ParaSwap proxy to spend the token:

```python
proxy = '0x93aAAe79a53759cD164340E4C8766E4Db5331cD7'
approve_tx = token_contract.functions.approve(proxy, amount).build_transaction({...})
```

### 2. Get Price Quote

```python
url = f"https://api.paraswap.io/prices/?srcToken={token_in}&destToken={token_out}&amount={amount_raw}&srcDecimals={decimals_in}&destDecimals={decimals_out}&side=SELL&network=8453&userAddress={wallet}"
req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
price_route = json.loads(urllib.request.urlopen(req,timeout=10).read())['priceRoute']
```

### 3. Get Transaction Data

```python
tx_payload = {
    "srcToken": token_in, "destToken": token_out,
    "srcAmount": str(amount_in), "destAmount": price_route['destAmount'],
    "priceRoute": price_route, "userAddress": wallet,
}
req2 = urllib.request.Request("https://api.paraswap.io/transactions/8453",
    data=json.dumps(tx_payload).encode(),
    headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'})
swap_tx = json.loads(urllib.request.urlopen(req2,timeout=10).read())
```

### 4. Execute

```python
exec_tx = {
    'to': swap_tx['to'], 'data': swap_tx['data'],
    'value': int(swap_tx.get('value',0)),
    'nonce': nonce, 'gas': int(swap_tx.get('gas', 300000)),
    'gasPrice': w3.eth.gas_price, 'chainId': 8453,
}
```

### 5. Verify

**CRITICAL**: Do NOT trust `status == 1 (success)` alone. Check:
- `gasUsed >= 100000` — real swap = 150k-250k gas
- `len(receipt.logs) >= 3` — real swap emits swap events
- If gas <50k or logs == 0, the swap did NOT execute

