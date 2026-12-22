## Shared Chain-Library Quirks (read first — most errors are here)

| Library | Quirk | Fix |
|---|---|---|
| web3.py 7.x | HD wallet features blocked by default | `Account.enable_unaudited_hdwallet_features()` before any HD op |
| web3.py | rejects non-checksummed addresses (`ValueError`) | `Web3.to_checksum_address(raw)` before every call |
| solana-py 0.40+ | sync API removed (`solana.rpc.api` import fails) | raw JSON-RPC via `httpx` |
| solders | Ed25519 keypair needs clamped 32B secret + 64B total | clamp bits + `Keypair.from_bytes(kL3 + verify_key)` |
| embit | `p2wpkh` is module-level; WIF is `key.key.wif()` | not `Script.p2wpkh()` / not `key.to_wif()` |
| hdwallet (npm) | needs C++ build tools | use pure-Python `embit` for Bitcoin |
| Fantom RPC | public endpoints unreliable (403) | skip or use private RPC |

RPC: `publicnode.com` free endpoints for all 9 EVM chains (list in the wallet reference).

