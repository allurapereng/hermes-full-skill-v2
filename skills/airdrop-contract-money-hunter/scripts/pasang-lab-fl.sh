#!/bin/bash
# Pasang LAB FLASH LOAN di VPS ini (idempoten). Hasil: /root/ladang-dana/lab-fl
# Isi: proyek foundry + forge-std + probe Balancer (fee 0) + kontrol negatif.
# Pakai: bash pasang-lab-fl.sh && cd /root/ladang-dana/lab-fl && \
#        forge test --fork-url https://base-rpc.publicnode.com -vv
set -e
LAB=/root/ladang-dana/lab-fl
FOUNDRY=/root/.foundry/bin
mkdir -p "$LAB/src" "$LAB/test" "$LAB/lib"
cd "$LAB"
[ -d lib/forge-std/src ] || git clone --depth 1 https://github.com/foundry-rs/forge-std lib/forge-std
cat > foundry.toml <<'TOML'
[profile.default]
src = "src"
test = "test"
libs = ["lib"]
solc = "0.8.24"
optimizer = true
optimizer_runs = 200
TOML
cat > src/interfaces.sol <<'SOL'
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;
interface IERC20 {
    function balanceOf(address) external view returns (uint256);
    function transfer(address, uint256) external returns (bool);
    function approve(address, uint256) external returns (bool);
    function decimals() external view returns (uint8);
}
interface IFlashLoanRecipient {
    function receiveFlashLoan(address[] memory tokens, uint256[] memory amounts,
                              uint256[] memory feeAmounts, bytes memory userData) external;
}
interface IBalancerVault {
    function flashLoan(address recipient, address[] memory tokens, uint256[] memory amounts,
                       bytes memory userData) external;
}
interface IAaveV3Pool {
    function flashLoanSimple(address receiverAddress, address asset, uint256 amount,
                             bytes calldata params, uint16 referralCode) external;
}
SOL
cat > test/FlashLoanProbe.t.sol <<'SOL'
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;
import {Test} from "forge-std/Test.sol";
import {IERC20, IBalancerVault, IFlashLoanRecipient} from "../src/interfaces.sol";
contract Penerima is IFlashLoanRecipient {
    address public vault;
    uint256 public diterima;
    uint256 public dibayar;
    bool public balik;
    constructor(address _vault) { vault = _vault; }
    function receiveFlashLoan(address[] memory tokens, uint256[] memory amounts,
                              uint256[] memory feeAmounts, bytes memory) external override {
        require(msg.sender == vault, "bukan vault");
        IERC20 t = IERC20(tokens[0]);
        diterima = t.balanceOf(address(this));
        uint256 utang = amounts[0] + feeAmounts[0];
        balik = t.transfer(vault, utang);
        dibayar = utang;
    }
}
contract FlashLoanProbe is Test {
    address constant VAULT = 0xBA12222222228d8Ba445958a75a0704d566BF2C8;
    address constant USDC  = 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913;
    address constant AAVE  = 0xA238Dd80C259a72e81d7e4664a9801593F98d1c5;
    function setUp() public {
        require(VAULT.code.length > 0, "vault tidak ada di fork");
        require(AAVE.code.length > 0, "aave tidak ada di fork");
    }
    function test_FlashLoan_Balancer_TanpaModal() public {
        uint256 jumlah = 1_000e6;
        Penerima p = new Penerima(VAULT);
        address[] memory token = new address[](1); token[0] = USDC;
        uint256[] memory amt = new uint256[](1); amt[0] = jumlah;
        IBalancerVault(VAULT).flashLoan(address(p), token, amt, "");
        assertEq(p.diterima(), jumlah, "callback tidak menerima dana");
        assertTrue(p.balik(), "gagal membayar kembali");
        assertEq(p.dibayar(), jumlah, "fee Balancer harus 0");
    }
    function test_KontrolNegatif_TanpaDanaTidakBisa() public {
        vm.prank(address(0xBEEF));
        vm.expectRevert();
        IERC20(USDC).transfer(address(this), 1_000e6);
    }
}
SOL
echo "lab siap. jalankan: cd $LAB && $FOUNDRY/forge test --fork-url https://base-rpc.publicnode.com -vv"
