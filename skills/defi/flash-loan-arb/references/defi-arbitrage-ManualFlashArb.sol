// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title IRONCLAW V7 — Manual Pool Flash Loan Arb
 * @notice SWAP langsung di pool Uniswap V3, tanpa API / Permit2.
 *
 * Flow:
 * 1. Flash loan USDC dari Aave
 * 2. Beli WETH di pool A (murah, fee tinggi 1.00%)
 * 3. Jual WETH di pool B (mahal, fee rendah 0.05%)
 * 4. Kalau hasil > pinjaman + 0.05% = profit
 * 5. Bayar Aave, kirim profit ke owner
 */

interface IAavePool {
    function flashLoan(address,address[] calldata,uint256[] calldata,uint256[] calldata,address,bytes calldata,uint16) external;
}

interface IUniswapV3Pool {
    function swap(address,bool,int256,uint160,bytes calldata) external returns (int256,int256);
}

interface IERC20 {
    function approve(address,uint256) external returns (bool);
    function balanceOf(address) external view returns (uint256);
    function transfer(address,uint256) external returns (bool);
}

contract ManualFlashArb {
    address constant AAVE = 0xA238Dd80C259a72e81d7e4664a9801593F98d1c5;
    address constant USDC = 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913;
    address constant WETH = 0x4200000000000000000000000000000000000006;

    uint160 constant MIN_SQRT = 4295128739;          // zeroForOne=true
    uint160 constant MAX_SQRT = 1461446703485210103287273052203988822378723970341; // zeroForOne=false

    address public owner;
    event ArbResult(uint256 borrowed, uint256 repaid, uint256 profit);
    modifier onlyOwner() { require(msg.sender == owner, "!owner"); _; }

    constructor() {
        owner = msg.sender;
        IERC20(USDC).approve(AAVE, type(uint256).max);
    }

    function execute(uint256 amount, address poolBuy, address poolSell) external onlyOwner {
        bytes memory params = abi.encode(poolBuy, poolSell);
        address[] memory assets = new address[](1);
        assets[0] = USDC;
        uint256[] memory amounts = new uint256[](1);
        amounts[0] = amount;
        uint256[] memory modes = new uint256[](1);
        modes[0] = 0;
        IAavePool(AAVE).flashLoan(address(this), assets, amounts, modes, address(this), params, 0);
    }

    function executeOperation(
        address[] calldata, uint256[] calldata amounts, uint256[] calldata premiums,
        address, bytes calldata params
    ) external returns (bool) {
        require(msg.sender == AAVE, "!pool");
        uint256 amount = amounts[0];
        uint256 repayAmount = amount + premiums[0];
        (address poolBuy, address poolSell) = abi.decode(params, (address, address));

        IERC20(WETH).approve(poolSell, type(uint256).max);

        // Step 1: Beli WETH di poolBuy (jual USDC = token1, beli WETH = token0)
        // zeroForOne=false, amountSpecified=amount USDC (positif = exact input)
        IUniswapV3Pool(poolBuy).swap(
            address(this), false, int256(amount), MAX_SQRT, abi.encode(USDC, amount)
        );

        // Step 2: Jual WETH di poolSell untuk USDC
        uint256 wethBal = IERC20(WETH).balanceOf(address(this));
        IUniswapV3Pool(poolSell).swap(
            address(this), true, int256(wethBal), MIN_SQRT, abi.encode(WETH, wethBal)
        );

        // Repay Aave
        uint256 bal = IERC20(USDC).balanceOf(address(this));
        require(bal >= repayAmount, "!repay");
        IERC20(USDC).approve(AAVE, repayAmount);

        uint256 profit = bal - repayAmount;
        if (profit > 0) IERC20(USDC).transfer(owner, profit);
        emit ArbResult(amount, repayAmount, profit);
        return true;
    }

    // Callback V3: kirim token yg diminta pool
    function uniswapV3SwapCallback(int256 amount0Delta, int256 amount1Delta, bytes calldata data) external {
        (address token, uint256 amount) = abi.decode(data, (address, uint256));
        if (amount0Delta > 0) IERC20(WETH).transfer(msg.sender, uint256(amount0Delta));
        if (amount1Delta > 0) IERC20(USDC).transfer(msg.sender, uint256(amount1Delta));
    }

    function withdrawToken(address token) external onlyOwner {
        uint256 bal = IERC20(token).balanceOf(address(this));
        if (bal > 0) IERC20(token).transfer(owner, bal);
    }
    function setOwner(address o) external onlyOwner { owner = o; }
}
