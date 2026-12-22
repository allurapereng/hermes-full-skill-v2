#!/usr/bin/env python3
"""
IRONCLAW Auto-Bot — Flash loan arbitrage via ParaSwap for Base chain.
Usage: python3 auto_bot.py [amount_usdc]

Requires: deployed FlashLoanArbParaSwap contract, funded wallet.
"""
import json, urllib.request, sys, os
from web3 import Web3

RPC = os.getenv('RPC_URL', 'https://base-rpc.publicnode.com')
w3 = Web3(Web3.HTTPProvider(RPC))
WALLET = os.getenv('WALLET', '0xWALLET_ADDR_REDACTED')
PK = os.getenv('PRIVATE_KEY', '')
CONTRACT_ADDR = os.getenv('CONTRACT_ADDR', '')
USDC = '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913'
WETH = '0x4200000000000000000000000000000000000006'
PROXY = '0x93aAAe79a53759cD164340E4C8766E4Db5331cD7'

AMOUNT = int(sys.argv[1]) * 10**6 if len(sys.argv) > 1 else 1000_000000

def log(msg):
    print(f'[{__import__("datetime").datetime.now().strftime("%H:%M:%S")}] {msg}')

def quote(src, dst, amt, sd, dd):
    url = f'https://api.paraswap.io/prices/?srcToken={src}&destToken={dst}&amount={amt}&srcDecimals={sd}&destDecimals={dd}&side=SELL&network=8453&userAddress={WALLET}'
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'}),timeout=15).read())

def get_tx(src, dst, amt, dest_amt, route):
    payload = json.dumps({
        'srcToken': src, 'destToken': dst, 'srcAmount': str(amt),
        'destAmount': dest_amt, 'priceRoute': route, 'userAddress': WALLET,
    }).encode()
    req = urllib.request.Request('https://api.paraswap.io/transactions/8453',
        data=payload, headers={'Content-Type':'application/json', 'User-Agent':'Mozilla/5.0'})
    return json.loads(urllib.request.urlopen(req,timeout=15).read())

# Check gas
bal = w3.eth.get_balance(WALLET)
if bal < Web3.to_wei(0.002, 'ether'):
    log(f'Insufficient gas: {bal/1e18:.6f} ETH (need >0.002)')
    sys.exit(1)

# Quote round trip
log(f'Arb ${AMOUNT/1e6} USDC via ParaSwap...')
r1 = quote(USDC, WETH, AMOUNT, 6, 18)
weth_out = int(r1['priceRoute']['destAmount'])
r2 = quote(WETH, USDC, weth_out, 18, 6)
usdc_back = int(r2['priceRoute']['destAmount'])
premium = AMOUNT * 5 // 10000
net = usdc_back - (AMOUNT + premium)  # in raw USDC

if net < 500000:  # $0.50 min profit
    log(f'Skip: profit ${net/1e6:.3f} < $0.50')
    sys.exit(0)

log(f'Profit: ${net/1e6:.4f}')

# Get tx data
tx1 = get_tx(USDC, WETH, AMOUNT, r1['priceRoute']['destAmount'], r1['priceRoute'])
tx2 = get_tx(WETH, USDC, weth_out, r2['priceRoute']['destAmount'], r2['priceRoute'])

# Execute via contract
erc20 = [{"constant":True,"inputs":[{"_owner":"address"}],"name":"balanceOf","outputs":[{"type":"uint256"}],"type":"function"},{"constant":False,"inputs":[{"spender":"address"},{"amount":"uint256"}],"name":"approve","outputs":[{"type":"bool"}],"type":"function"}]
usdc = w3.eth.contract(address=USDC, abi=erc20)

# Check if proxy is approved
allow = usdc.functions.allowance(WALLET, PROXY).call()
if allow < AMOUNT:
    log('Approving TokenTransferProxy...')
    nonce = w3.eth.get_transaction_count(WALLET)
    tx = usdc.functions.approve(PROXY, 2**256-1).build_transaction({
        'from': WALLET, 'nonce': nonce, 'gas': 60000,
        'gasPrice': w3.eth.gas_price, 'chainId': 8453,
    })
    s = w3.eth.account.sign_transaction(tx, PK)
    r = w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(s.raw_transaction), timeout=30)
    log(f'Approve: {"OK" if r.status == 1 else "FAIL"}')

# Call contract.execute(amount, target1, data1, target2, data2)
contract_abi = [{"inputs":[{"name":"amount","type":"uint256"},{"name":"swap1Target","type":"address"},{"name":"swap1Data","type":"bytes"},{"name":"swap2Target","type":"address"},{"name":"swap2Data","type":"bytes"}],"name":"execute","outputs":[],"stateMutability":"nonpayable","type":"function"}]
contract = w3.eth.contract(address=Web3.to_checksum_address(CONTRACT_ADDR), abi=contract_abi)

nonce2 = w3.eth.get_transaction_count(WALLET)
exec_tx = contract.functions.execute(
    AMOUNT, tx1['to'], tx1['data'], tx2['to'], tx2['data']
).build_transaction({
    'from': WALLET, 'nonce': nonce2, 'gas': 500000,
    'gasPrice': w3.eth.gas_price, 'chainId': 8453,
})
s2 = w3.eth.account.sign_transaction(exec_tx, PK)
tx_hash = w3.eth.send_raw_transaction(s2.raw_transaction)
receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=60)

if receipt.status == 1:
    log(f'Arb executed! Gas: {receipt.gasUsed}')
    log(f'Tx: https://basescan.org/tx/{tx_hash.hex()}')
else:
    log(f'Arb FAILED. Gas: {receipt.gasUsed}')
