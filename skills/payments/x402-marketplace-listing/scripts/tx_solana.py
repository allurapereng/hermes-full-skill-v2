#!/usr/bin/env python3
"""tx_solana.py — bangun transaksi transfer USDC (v0) bertanda tangan untuk uji x402 SVM.

Dipakai untuk fasilitator x402 yang hanya menerima jaringan Solana (mis. three.ws).
Kebutuhan: venv terpisah dengan `pip install solders solana` (solders 0.29: Instruction(program, data, accounts)
dengan AccountMeta; solana 0.42 tidak lagi punya solana.rpc.api). Blockhash diambil dari luar lewat
JSON-RPC getLatestBlockhash.

Pemakaian: python tx_solana.py <payTo-base58> [jumlah-base-unit] <blockhash>
Keluaran baris 1 = payer pubkey, baris 2 = transaksi base64 (isi paymentPayload.payload.transaction).
Payer acak tanpa SOL: cocok untuk uji bentuk, belum tentu untuk settle nyata.
"""
import base64
import sys

from solders.hash import Hash
from solders.instruction import AccountMeta, Instruction
from solders.keypair import Keypair
from solders.message import MessageV0
from solders.pubkey import Pubkey
from solders.transaction import VersionedTransaction

USDC = Pubkey.from_string('EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v')
TOKEN = Pubkey.from_string('TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA')
ATA = Pubkey.from_string('ATokenGPvbdGVxr1b2hvZbsiqW5xWH25efTNsLJA8knL')
SYS = Pubkey.from_string('11111111111111111111111111111111')


def ata(owner, mint):
    return Pubkey.find_program_address([bytes(owner), bytes(TOKEN), bytes(mint)], ATA)[0]


sumber = Keypair()
tujuan_owner = Pubkey.from_string(sys.argv[1])
jumlah = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
tujuan_ata = ata(tujuan_owner, USDC)
bh = Hash.from_string(sys.argv[3])

m = AccountMeta
ix_ata = Instruction(ATA, b'\x01' + bytes(USDC), [
    m(sumber.pubkey(), True, True), m(tujuan_ata, False, True), m(tujuan_owner, False, False),
    m(USDC, False, False), m(SYS, False, False), m(TOKEN, False, False)])
data = b'\x0c' + jumlah.to_bytes(8, 'little') + bytes([6])
ix_trf = Instruction(TOKEN, data, [
    m(sumber.pubkey(), True, True), m(USDC, False, False), m(tujuan_ata, False, True)])

msg = MessageV0.try_compile(sumber.pubkey(), [ix_ata, ix_trf], [], bh)
tx = VersionedTransaction(msg, [sumber])
print(sumber.pubkey())
print(base64.b64encode(bytes(tx)).decode())
