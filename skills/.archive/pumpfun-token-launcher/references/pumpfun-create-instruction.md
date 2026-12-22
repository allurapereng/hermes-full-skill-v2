# Instruksi `create` pump.fun — layout terverifikasi

Sumber kebenaran: `pump-fun/pump-public-docs` → `idl/pump.json`.
Program: `6EF8rrecthR5Dkzon8Nwu78hRvfCKubJ14M5uBEwF6P`.

## Discriminator & argumen

```python
DISC_CREATE = hashlib.sha256(b"global:create").digest()[:8]   # 18 1e c8 28 05 1c 07 77

def borsh_str(s: str) -> bytes:
    b = s.encode()
    return struct.pack("<I", len(b)) + b

data = DISC_CREATE + borsh_str(nama) + borsh_str(simbol) + borsh_str(uri) + bytes(creator_pubkey)
```

## Akun (urutan WAJIB, 14 buah)

| # | nama | signer | writable | alamat / seed |
|---|------|--------|----------|----------------|
| 0 | mint | ya | ya | Keypair baru |
| 1 | mint_authority | – | – | PDA `["mint-authority"]` program pump |
| 2 | bonding_curve | – | ya | PDA `["bonding-curve", mint]` |
| 3 | associated_bonding_curve | – | ya | ATA: PDA `[bonding_curve, TOKEN_PROGRAM, mint]` di program ATA |
| 4 | global | – | – | PDA `["global"]` |
| 5 | mpl_token_metadata | – | – | `metaqbxxUerdq28cj1RbAWkYQm3ybzjb6a8bt518x1s` |
| 6 | metadata | – | ya | PDA `["metadata", METAPLEX, mint]` di program Metaplex |
| 7 | user | ya | ya | payer / dompet dev |
| 8 | system_program | – | – | `11111111111111111111111111111111` |
| 9 | token_program | – | – | `TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA` |
| 10 | associated_token_program | – | – | `ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL` |
| 11 | rent | – | – | `SysvarRent111111111111111111111111111111111` |
| 12 | event_authority | – | – | PDA `["__event_authority"]` |
| 13 | program | – | – | program pump itu sendiri |

`AccountMeta(pubkey, is_signer, is_writable)` — urutan parameter ini yang bikin
`not enough signers` kalau tertukar. Setelah `Message.new_with_blockhash(...)`,
`num_required_signatures` harus **2** (payer + mint).

## Kerangka transaksi (solders)

```python
from solders.hash import Hash
from solders.instruction import AccountMeta, Instruction
from solders.keypair import Keypair
from solders.message import Message
from solders.pubkey import Pubkey
from solders.transaction import Transaction

mint = Keypair()
ix = Instruction(PUMP, data, [
    AccountMeta(mint.pubkey(), True, True),
    AccountMeta(mint_authority, False, False),
    AccountMeta(bonding_curve, False, True),
    AccountMeta(ata_bonding_curve, False, True),
    AccountMeta(global_pda, False, False),
    AccountMeta(METAPLEX, False, False),
    AccountMeta(metadata_pda, False, True),
    AccountMeta(payer.pubkey(), True, True),
    AccountMeta(SYSTEM, False, False),
    AccountMeta(TOKEN_PROG, False, False),
    AccountMeta(ATA_PROG, False, False),
    AccountMeta(RENT, False, False),
    AccountMeta(event_authority, False, False),
    AccountMeta(PUMP, False, False),
])

bh = Hash.from_string(rpc("getLatestBlockhash", [{"commitment": "confirmed"}])["value"]["blockhash"])
tx = Transaction.new_unsigned(Message.new_with_blockhash([ix], payer.pubkey(), bh))
tx.sign([payer, mint], bh)
```

Biaya prioritas opsional: program `ComputeBudget111111111111111111111111111111`,
data `bytes([3]) + struct.pack("<Q", micro_lamports)` (SetComputeUnitPrice).

## Membuktikan sah tanpa membelanjakan SOL

```python
sim = rpc("simulateTransaction", [base64.b64encode(bytes(tx)).decode(), {
    "encoding": "base64", "sigVerify": False,
    "replaceRecentBlockhash": True, "commitment": "confirmed"}])
```

- Payer kosong → `AccountNotFound` (bahkan untuk transfer 1 lamport). Itu soal
dana, bukan instruksi.
- Payer berisi → program pump menerima instruksi, membuat ATA, memanggil Metaplex,
lalu berhenti `insufficient lamports` saat menagih sewa. **Itu bukti layout benar.**
- Log yang menandakan layout SALAH: `invalid instruction data`, `AccountNotEnoughKeys`,
  `custom program error: 0x...` sebelum ATA terbentuk.

## Angka biaya (mainnet, terukur dari simulasi)

- Sewa metadata Metaplex: **13.733.800 lamports** ≈ 0,0137 SOL
- Sewa akun mint: ±1.500.000 lamports ≈ 0,0015 SOL
- Fee jaringan + prioritas: kecil
- Sediakan **≥0,02 SOL** per deploy.

## Bentuk metadata (dibaca indexer pump.fun)

```json
{
  "name": "Nama Koin",
  "symbol": "SIMBOL",
  "description": "...",
  "image": "https://.../logo.png",
  "twitter": "@akun",
  "website": "https://situs",
  "telegram": "t.me/grup",
  "createdOn": "https://pump.fun",
  "showName": true
}
```

Sajikan sebagai `application/json` di URL publik yang dipakai sebagai `uri`.
Gambar sebaiknya `https`; URL `http` tetap sah on-chain tapi bisa ditolak frontend
pump.fun (mixed content).
