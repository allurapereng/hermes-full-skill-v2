#!/usr/bin/env python3
"""poc_scaffold.py — buat kerangka PoC Foundry/Echidna untuk satu kelas bug kontrak.

Kelas yang menghasilkan kode yang BISA DIKOMPILASI (mock ditulis inline):
  share-price   ERC-4626 donation/inflation PoC + kontrol negatif
  oracle-stale  mock aggregator harga basi + kontrol negatif

Kelas lain hanya menghasilkan daftar perintah + checklist (kode butuh kontrak
target nyata, jadi tidak bisa ditebak).

Contoh:
    python3 poc_scaffold.py --class share-price --out test
    python3 poc_scaffold.py --class oracle-stale --contract MyVault --out test
    python3 poc_scaffold.py --class signature --out test
    python3 poc_scaffold.py --list

Sesudah generate: `forge test --match-test PoC -vvv`
"""
from __future__ import annotations

import argparse
import os
import sys

MOCK_ERC20 = '''
contract MockERC20 {
    string public name = "Mock"; string public symbol = "MCK"; uint8 public decimals = 18;
    uint256 public totalSupply; mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    function mint(address to, uint256 a) external { balanceOf[to] += a; totalSupply += a; }
    function approve(address s, uint256 a) external returns (bool) { allowance[msg.sender][s] = a; return true; }
    function transfer(address to, uint256 a) external returns (bool) { return _t(msg.sender, to, a); }
    function transferFrom(address f, address to, uint256 a) external returns (bool) {
        require(allowance[f][msg.sender] >= a, "allowance");
        allowance[f][msg.sender] -= a; return _t(f, to, a);
    }
    function _t(address f, address to, uint256 a) internal returns (bool) {
        require(balanceOf[f] >= a, "balance"); balanceOf[f] -= a; balanceOf[to] += a; return true;
    }
}
'''

SHARE_PRICE = '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {Test} from "forge-std/Test.sol";
''' + MOCK_ERC20 + '''
// Vault minimal yang meniru pola berbahaya: totalAssets = saldo kontrak.
contract MiniVault {
    MockERC20 public asset;
    mapping(address => uint256) public shares;
    uint256 public totalShares;
    constructor(MockERC20 a) { asset = a; }
    function totalAssets() public view returns (uint256) { return asset.balanceOf(address(this)); }
    function pricePerShare() public view returns (uint256) {
        return totalShares == 0 ? 1e18 : totalAssets() * 1e18 / totalShares;
    }
    function deposit(uint256 a, address to) external returns (uint256 s) {
        asset.transferFrom(msg.sender, address(this), a);
        s = totalShares == 0 ? a : a * totalShares / totalAssets();
        shares[to] += s; totalShares += s;
    }
    function redeem(uint256 s, address to) external returns (uint256 a) {
        a = s * totalAssets() / totalShares;
        shares[msg.sender] -= s; totalShares -= s; asset.transfer(to, a);
    }
}

contract PoC_SharePrice is Test {
    MockERC20 asset; MiniVault vault;
    address a1 = address(0xA11CE); address a2 = address(0xB0B);

    function setUp() public { asset = new MockERC20(); vault = new MiniVault(asset); }

    function test_PoC_donationInflation() public {
        asset.mint(a1, 1); asset.mint(a2, 1e18);
        vm.startPrank(a1); asset.approve(address(vault), 1); vault.deposit(1, a1); vm.stopPrank();
        asset.mint(address(vault), 1_000e18);            // donasi: totalAssets naik tanpa share
        vm.startPrank(a2); asset.approve(address(vault), 1e18);
        uint s2 = vault.deposit(1e18, a2); uint out = vault.redeem(s2, a2); vm.stopPrank();
        emit log_named_uint("shares a2", s2); emit log_named_uint("assets back", out);
        assertLt(out, 1e18, "depositor kedua dirugikan");
    }

    // KONTROL NEGATIF: jalur yang sama tanpa donasi harus utuh (kembali 1e18)
    function test_Control_noDonation() public {
        asset.mint(a1, 1); asset.mint(a2, 1e18);
        vm.startPrank(a1); asset.approve(address(vault), 1); vault.deposit(1, a1); vm.stopPrank();
        vm.startPrank(a2); asset.approve(address(vault), 1e18);
        uint s2 = vault.deposit(1e18, a2); uint out = vault.redeem(s2, a2); vm.stopPrank();
        assertEq(out, 1e18, "tanpa donasi tidak boleh rugi");
    }
}
'''

ORACLE_STALE = '''// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {Test} from "forge-std/Test.sol";

contract MockAggregator {
    int256 public answer; uint256 public updatedAt;
    function set(int256 a, uint256 t) external { answer = a; updatedAt = t; }
    function latestRoundData() external view returns (uint80, int256, uint256, uint256, uint80) {
        return (1, answer, updatedAt, updatedAt, 1);
    }
}

// Konsumen TANPA cek staleness (pola yang dicari saat audit).
contract NoStaleCheck {
    MockAggregator public agg; uint256 public lastPrice; uint256 public calls;
    constructor(MockAggregator a) { agg = a; }
    function read() external {
        (, int256 ans,,,) = agg.latestRoundData();
        lastPrice = uint256(ans); calls++;
    }
}

contract PoC_OracleStale is Test {
    MockAggregator agg; NoStaleCheck c;
    function setUp() public { vm.warp(1_700_000_000); agg = new MockAggregator(); c = new NoStaleCheck(agg); }

    function test_PoC_staleAccepted() public {
        agg.set(1000e8, block.timestamp - 3 days);   // harga 3 hari basi
        c.read();
        emit log_named_uint("price dipakai", c.lastPrice());
        assertEq(c.lastPrice(), 1000e8, "harga basi diterima");
    }

    // KONTROL: harga segar -> tetap diterima (perilaku normal)
    function test_Control_fresh() public {
        agg.set(1000e8, block.timestamp);
        c.read();
        assertEq(c.lastPrice(), 1000e8, "harga segar normal");
    }
}
'''

ECHIDNA_CFG = '''# echidna.yaml — jalankan: echidna test/Inv.sol --contract Inv --config echidna.yaml
testMode: assertion
seqLen: 100
testLimit: 50000
shrinkLimit: 5000
corpusDir: corpus
coverage: true
'''

MEDUSA_CFG = '''{
  "fuzzing": {
    "workers": 4,
    "testLimit": 50000,
    "callSequenceLength": 100,
    "corpusDirectory": "corpus",
    "coverageEnabled": true,
    "targetContracts": ["Inv"]
  },
  "compilation": { "platform": "crytic-compile" }
}
'''

PERINTAH = {
    "share-price": [
        "forge test --match-test test_PoC_donationInflation -vvv",
        "forge test --match-test test_Control_noDonation -vvv",
    ],
    "oracle-stale": [
        "forge test --match-test test_PoC_staleAccepted -vvv",
        "forge test --match-test test_Control_fresh -vvv",
    ],
    "signature": [
        "# invariant: signature sah sekali per (signer, nonce, chainId, verifyingContract)",
        "forge test --match-test test_PoC_replaySameChain -vvv   # setelah harness ditulis",
        "forge test --match-test test_PoC_crossChain -vvv",
    ],
    "access": [
        "# invariant: hanya role X bisa f(); initialize() sekali",
        "halmos --contract AccessTest --function check_ --solver-timeout-assertion 60000",
        "forge test --match-test test_UnauthorizedMint -vvv",
    ],
    "upgrade": [
        "forge inspect src/V1.sol:V1 storageLayout",
        "forge inspect src/V2.sol:V2 storageLayout",
        "# lalu test lintas versi: set di V1, upgrade, baca lewat V2",
    ],
    "rounding": [
        "# invariant: akumulasi 1000 operasi tidak drift > 1e-6",
        "forge test --match-test test_DustAccumulation -vvv",
        "echidna test/Inv.sol --contract Inv --config echidna.yaml",
    ],
}

TEMPLATE = {"share-price": SHARE_PRICE, "oracle-stale": ORACLE_STALE}


def main() -> int:
    ap = argparse.ArgumentParser(description="Scaffold PoC kontrak untuk satu kelas bug")
    ap.add_argument("--class", dest="kelas", help="kelas: " + ", ".join(PERINTAH))
    ap.add_argument("--contract", default="Target", help="nama kontrak target (untuk komentar)")
    ap.add_argument("--out", default="test", help="direktori keluaran (default: test)")
    ap.add_argument("--list", action="store_true", help="daftar kelas yang didukung")
    args = ap.parse_args()

    if args.list or not args.kelas:
        for k, v in PERINTAH.items():
            ada = "kode siap" if k in TEMPLATE else "checklist + perintah"
            print(f"{k:14} {ada}")
        return 0 if args.list else 2
    if args.kelas not in PERINTAH:
        raise SystemExit(f"kelas tidak dikenal: {args.kelas} (pakai --list)")

    os.makedirs(args.out, exist_ok=True)
    tulis = []
    if args.kelas in TEMPLATE:
        p = os.path.join(args.out, f"PoC_{args.kelas.replace('-', '_')}.t.sol")
        open(p, "w").write(TEMPLATE[args.kelas])
        tulis.append(p)
    if args.kelas == "rounding":
        p = os.path.join(args.out, "Inv.sol")
        open(p, "w").write(
            "// SPDX-License-Identifier: MIT\npragma solidity ^0.8.24;\n\n"
            "contract Inv {\n    // TODO: arahkan ke kontrak target nyata\n"
            "    function assert_accounting() public view {\n"
            "        // assert(totalAssets() >= sumPrincipal());\n    }\n}\n")
        tulis.append(p)
    for nama, isi in (("echidna.yaml", ECHIDNA_CFG), ("medusa.json", MEDUSA_CFG)):
        if args.kelas in ("share-price", "rounding", "signature"):
            p = os.path.join(args.out, nama)
            open(p, "w").write(isi)
            tulis.append(p)

    print(f"# kelas={args.kelas} kontrak={args.contract}")
    for p in tulis:
        print(f"tulis: {p} ({os.path.getsize(p)} B)")
    print("# perintah:")
    for c in PERINTAH[args.kelas]:
        print("  " + c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
