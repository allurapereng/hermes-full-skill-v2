// SPDX-License-Identifier: BUSL-1.1
pragma solidity ^0.8.27;

// Scribble annotation examples — all syntax verified working.
// Instrument: npx scribble src/File.sol --arm \
//   --instrumentation-metadata-file .scribble.json \
//   --path-remapping "@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/" \
//   --base-path .
// Disarm:     npx scribble src/File.sol --disarm --instrumentation-metadata-file .scribble.json
//
// PREREQUISITES: git init in project root, or --instrumentation-metadata-file flag.

// ── #define: reusable expressions (annotations only, NOT Solidity code) ──
/// #define wad_mul(uint a, uint b) uint = (a * b) / 1e18;

// ── #ghost: file-scope tracking variables ──
/// #ghost uint256 cumDeposited;
/// #ghost uint256 cumWithdrawn;

// ── #invariant: MUST be in /// docstring directly before `contract`, NOT inside body ──
/// #invariant feeBps <= 1000;
/// #invariant totalAssets >= totalShares || totalShares == 0;
contract Vault {
    uint256 public totalAssets;
    uint256 public totalShares;
    mapping(address => uint256) public shares;
    address public owner;
    uint256 public feeBps;

    constructor() {
        owner = msg.sender;
        feeBps = 100;
    }

    // ── #if_succeeds: postcondition. Use NAMED RETURNS, not __ret/RET/_ret ──
    // ── old(expr): value before the call ──
    /// #if_succeeds totalShares == old(totalShares) + sharesMinted;
    /// #if_succeeds totalAssets == old(totalAssets) + amount;
    /// #if_succeeds shares[msg.sender] == old(shares[msg.sender]) + sharesMinted;
    function deposit(uint256 amount) external returns (uint256 sharesMinted) {
        require(amount > 0 && amount <= 1000e18, "bad");
        if (totalShares == 0) {
            sharesMinted = amount;
        } else {
            sharesMinted = (amount * totalShares) / totalAssets;
        }
        require(sharesMinted > 0, "zero shares");
        shares[msg.sender] += sharesMinted;
        totalShares += sharesMinted;
        totalAssets += amount;

        // ── #ghost update inside function body ──
        /// #ghost cumDeposited += amount;
    }

    /// #if_succeeds totalShares == old(totalShares) - shareAmount;
    /// #if_succeeds shares[msg.sender] == old(shares[msg.sender]) - shareAmount;
    function withdraw(uint256 shareAmount) external returns (uint256 assetsOut) {
        require(shareAmount > 0, "zero");
        require(shares[msg.sender] >= shareAmount, "insufficient");
        uint256 grossOut = (shareAmount * totalAssets) / totalShares;
        uint256 fee = (grossOut * feeBps) / 10000;
        assetsOut = grossOut - fee;

        // ── #assert: checked at this specific point, can reference locals ──
        /// #assert assetsOut <= totalAssets;

        shares[msg.sender] -= shareAmount;
        totalShares -= shareAmount;
        totalAssets -= grossOut;
        /// #ghost cumWithdrawn += grossOut;
    }

    // ── Implication syntax: A ==> B ──
    /// #if_succeeds totalShares == 0 ==> result == 0;
    /// #if_succeeds totalShares > 0 ==> result == (shareAmount * totalAssets) / totalShares;
    function previewWithdraw(uint256 shareAmount) external view returns (uint256 result) {
        if (totalShares == 0) return 0;
        result = (shareAmount * totalAssets) / totalShares;
    }

    /// #if_succeeds feeBps == newFee;
    /// #if_succeeds newFee <= 1000;
    function setFeeBps(uint256 newFee) external {
        require(msg.sender == owner, "not owner");
        require(newFee <= 1000, "too high");
        feeBps = newFee;
    }
}

// SYNTAX PITFALLS (all learned the hard way):
// - __ret / RET / _ret  → use named returns: returns (uint256 result)
// - {:old expr}         → use old(expr)
// - #invariant inside contract body → put in /// docstring BEFORE `contract`
// - #if_updated on public var → fails (getter conflict); use #if_succeeds on setter
// - #define used in Solidity code → fails; annotations only
