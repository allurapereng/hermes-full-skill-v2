// SPDX-License-Identifier: MIT
pragma solidity ^0.8.13;

// MinimalSwap — Verified direct pool swap on Base (2026-07-29)
// TX: 0x8481768ffc81fcc8576e4dd24d342ecc7376b50f2366523f71d65aa6677bc40c
// Deployed: 0xCbEc390A6Bf70B68fb6B0f5dFd85832b14042C35
// Input: 0.0000532 ETH → Output: 0.099599 USDC, gas 116,762

interface IWETH {
    function deposit() external payable;
    function approve(address, uint256) external returns (bool);
    function balanceOf(address) external view returns (uint256);
    function transfer(address, uint256) external returns (bool);
}

interface IERC20 {
    function balanceOf(address) external view returns (uint256);
    function transfer(address, uint256) external returns (bool);
}

interface IUniPool {
    function swap(address, bool, int256, uint160, bytes calldata) external returns (int256, int256);
    function slot0() external view returns (uint160, int24, uint16, uint16, uint16, uint8, bool);
}

/// @title MinimalSwap — 1 function, 1 pool, no router
/// @notice Swap ETH → USDC via Uniswap V3 pool directly
/// @dev Customize POOL constant for other pairs/chains
contract MinimalSwap {
    address constant WETH = 0x4200000000000000000000000000000000000006;
    address constant USDC = 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913;
    // WETH/USDC 0.30% pool on Base (verified: liquidity 3.2e19)
    address constant POOL = 0x6c561B446416E1A00E8E93E221854d6eA4171372;

    /// @notice Swap ETH → USDC. Send ETH via --value. USDC goes to your wallet.
    /// @param sqrtPriceLimit Use 4295128740 (MIN_SQRT_RATIO+1) for zeroForOne=true
    function swapETHtoUSDC(uint160 sqrtPriceLimit) external payable {
        require(msg.value > 0, "no ETH");

        // 1. Wrap ETH → WETH
        IWETH(WETH).deposit{value: msg.value}();

        // 2. Approve pool to pull WETH
        IWETH(WETH).approve(POOL, msg.value);

        // 3. Swap: zeroForOne=true (sell WETH/token0, buy USDC/token1)
        IUniPool(POOL).swap(
            msg.sender,     // USDC goes directly to caller
            true,           // zeroForOne: WETH → USDC
            int256(msg.value),
            sqrtPriceLimit, // USE 4295128740, NOT slot0-1
            ""
        );

        // 4. Refund WETH dust (if any)
        uint256 leftover = IWETH(WETH).balanceOf(address(this));
        if (leftover > 0) IWETH(WETH).transfer(msg.sender, leftover);
    }

    /// @notice Callback — pool pulls WETH from this contract
    function uniswapV3SwapCallback(int256 amount0Delta, int256, bytes calldata) external {
        require(msg.sender == POOL, "wrong pool");
        if (amount0Delta > 0) {
            IWETH(WETH).transfer(POOL, uint256(amount0Delta));
        }
    }

    /// @notice Read current WETH price in USDC (from slot0)
    function getPrice() external view returns (uint256 usdcPerWeth) {
        (uint160 sqrt,,,,,,) = IUniPool(POOL).slot0();
        usdcPerWeth = uint256(sqrt) * uint256(sqrt) * 1e12 / (2**192);
    }
}
