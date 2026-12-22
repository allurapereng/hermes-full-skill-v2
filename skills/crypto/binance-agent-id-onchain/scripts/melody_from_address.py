#!/usr/bin/env python3
"""Derive an eight-note melody from an EVM address — the public recipe SYMPHONY publishes in melody.js.

    python3 melody_from_address.py 0x<addr> [0x<addr2> …]

Recipe (site layer only; nothing is stored or assigned on-chain):
    b   = keccak256(20 raw bytes of the address)
    note i (0..7)  = SCALE[b[i] mod 10],  SCALE = C4 D4 E4 G4 A4 C5 D5 E5 G5 A5
    beat i (0..7)  = 0.5 if b[8+i] is even else 1,  canonical tempo 1 beat = 0.45 s

Use this instead of guessing from a screenshot, and instead of hashing with sha3-256: keccak-256 is NOT
hashlib.sha3_256. pycryptodome (`Crypto.Hash.keccak`) is present on this host; eth_hash also works.
"""
from __future__ import annotations

import sys
from typing import Iterator, Sequence, Tuple

SCALE = ["C4", "D4", "E4", "G4", "A4", "C5", "D5", "E5", "G5", "A5"]
BEAT_SECONDS = 0.45


def keccak256(data: bytes) -> bytes:
    try:
        from Crypto.Hash import keccak  # type: ignore
    except ImportError:  # pragma: no cover - fallback for hosts without pycryptodome
        from eth_hash.auto import keccak as _k  # type: ignore

        return _k(data)
    k = keccak.new(digest_bits=256)
    k.update(data)
    return k.digest()


def melody(address: str) -> Tuple[Sequence[str], Sequence[float], bytes]:
    raw = bytes.fromhex(address[2:] if address.startswith("0x") else address)
    if len(raw) != 20:
        raise ValueError(f"expected 20 address bytes, got {len(raw)}")
    b = keccak256(raw)
    notes = [SCALE[b[i] % 10] for i in range(8)]
    beats = [0.5 if b[8 + i] % 2 == 0 else 1.0 for i in range(8)]
    return notes, beats, b


def main(argv: Sequence[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    for address in argv[1:]:
        notes, beats, b = melody(address)
        total = sum(beats)
        print(f"address : {address}")
        print(f"keccak  : {b.hex()}")
        print(f"notes   : {' '.join(notes)}")
        print(f"beats   : {' '.join('1' if x == 1.0 else '0.5' for x in beats)}")
        print(f"length  : {total:g} beats = {total * BEAT_SECONDS:.2f} s")
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
