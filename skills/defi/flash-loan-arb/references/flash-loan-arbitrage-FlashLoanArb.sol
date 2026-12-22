// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title FlashLoanArb — TEMPLATE
 * @notice Aave V3 flash loan contract with Uniswap V3 + Aerodrome swap support
 *
 * CUSTOMIZATION:
 *   - Change AAVE_POOL for other chains (Arbitrum, Polygon, etc.)
 *   - Change token addresses (USDC, WETH, AERO) for your tokens
 *   - Change DEX routers to match your chain
 *   - The `execute()` function takes path=0 (Aerodrome→Uniswap) or path=1 (Uniswap→Aerodrome)
 *
 * DEPLOY:
 *   forge build
 *   forge create src/FlashLoanArb.sol:FlashLoanArb \
 *     --rpc-url $RPC --private-key $PK --broadcast --legacy
 *
 * EXECUTE (test $1 first):
 *   cast send $CONTRACT "execute(uint256,uint8)" 1000000 0 \
 *     --rpc-url $RPC --private-key $PK --legacy
 */

// === Aave V3 ===
interface IAavePool {
    function flashLoan(
        address receiver,
        address[] calldata assets,
        uint256[] calldata amounts,
        uint256[] calldata interestRateModes,
        address onBehalfOf,
        bytes calldata params,
        uint16 referralCode
    ) external;
}

interface IFlashLoanReceiver {
    function executeOperation(
        address[] calldata assets,
        uint256[] calldata amounts,
        uint256[] calldata premiums,
        address initiator,
        bytes calldata params
    ) external returns (bool);
}

// === ERC20 ===
interface IERC20 {
    function approve(address spender, uint256 amount) external returns (bool);
    function transfer(address to, uint256 amount) external returns (bool);
    function balanceOf(address account) external view returns (uint256);
}

// === Uniswap V3 ===
interface IUniswapV3Router {
    struct ExactInputParams {
        bytes path;
        address recipient;
        uint256 deadline;
        uint256 amountIn;
        uint256 amountOutMinimum;
    }
    function exactInput(ExactInputParams calldata params) external payable returns (uint256 amountOut);
}

// === Aerodrome (Velodrome fork) ===
interface IAerodromeRouter {
    function swapExactTokensForTokens(
        uint256 amountIn,
        uint256 amountOutMin,
        address[] calldata path,
        address to,
        uint256 deadline
    ) external returns (uint256[] memory amounts);
}

contract FlashLoanArb is IFlashLoanReceiver {
    address public owner;

    // ⚠️ CUSTOMIZE THESE FOR YOUR CHAIN
    address constant AAVE_POOL       = 0xA238Dd80C259a72e81d7e4664a9801593F98d1c5; // Base
    address constant USDC            = 0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913; // Base USDC
    address constant AERO            = 0x940181a94A35A4569E4529A3CDfB74e38FD98631; // swap token
    address constant WETH            = 0x4200000000000000000000000000000000000006; // Base WETH
    address constant UNISWAP_ROUTER  = 0xE592427A0AEce92De3Edee1F18E0157C05861564; // Uniswap V3
    address constant AERODROME_ROUTER = 0xcF77a3Ba9A5CA399B7c97c74d54e5b1Beb874E43; // Aerodrome

    event Log(string msg, uint256 val);
    event ArbResult(uint256 borrowed, uint256 repaid, uint256 profit);

    modifier onlyOwner() { require(msg.sender == owner, "!owner"); _; }

    constructor() {
        owner = msg.sender;
        IERC20(USDC).approve(UNISWAP_ROUTER, type(uint256).max);
        IERC20(USDC).approve(AERODROME_ROUTER, type(uint256).max);
        IERC20(AERO).approve(UNISWAP_ROUTER, type(uint256).max);
        IERC20(AERO).approve(AERODROME_ROUTER, type(uint256).max);
        IERC20(WETH).approve(UNISWAP_ROUTER, type(uint256).max);
    }

    function execute(uint256 amount, uint8 path) external onlyOwner {
        bytes memory params = abi.encode(path);
        address[] memory assets = new address[](1); assets[0] = USDC;
        uint256[] memory amounts = new uint256[](1); amounts[0] = amount;
        uint256[] memory modes = new uint256[](1); modes[0] = 0;
        IAavePool(AAVE_POOL).flashLoan(address(this), assets, amounts, modes, address(this), params, 0);
    }

    function executeOperation(
        address[] calldata assets, uint256[] calldata amounts,
        uint256[] calldata premiums, address, bytes calldata params
    ) external override returns (bool) {
        require(msg.sender == AAVE_POOL, "!pool");
        require(assets[0] == USDC, "!USDC");
        uint8 path = abi.decode(params, (uint8));
        uint256 repay = amounts[0] + premiums[0];

        if (path == 0) {
            _swapAerodrome(USDC, amounts[0], WETH, AERO);
            _swapUniswap(AERO, IERC20(AERO).balanceOf(address(this)), USDC);
        } else {
            _swapUniswap(USDC, amounts[0], AERO);
            _swapAerodrome(AERO, IERC20(AERO).balanceOf(address(this)), WETH, USDC);
        }

        uint256 bal = IERC20(USDC).balanceOf(address(this));
        require(bal >= repay, "!repay");
        IERC20(USDC).approve(AAVE_POOL, repay);
        uint256 profit = bal - repay;
        if (profit > 0) IERC20(USDC).transfer(owner, profit);
        emit ArbResult(amounts[0], repay, profit);
        return true;
    }

    function _swapAerodrome(address tokenIn, uint256 amt, address mid, address tokenOut) internal {
        IERC20(tokenIn).approve(AERODROME_ROUTER, amt);
        address[] memory path = new address[](3); path[0] = tokenIn; path[1] = mid; path[2] = tokenOut;
        IAerodromeRouter(AERODROME_ROUTER).swapExactTokensForTokens(amt, 0, path, address(this), block.timestamp + 60);
    }

    function _swapUniswap(address tokenIn, uint256 amt, address tokenOut) internal {
        IERC20(tokenIn).approve(UNISWAP_ROUTER, amt);
        bytes memory swapPath = abi.encodePacked(tokenIn, uint24(3000), tokenOut);
        IUniswapV3Router(UNISWAP_ROUTER).exactInput(
            IUniswapV3Router.ExactInputParams({path: swapPath, recipient: address(this), deadline: block.timestamp + 60, amountIn: amt, amountOutMinimum: 1})
        );
    }

    function getBalance(address token) external view returns (uint256) { return IERC20(token).balanceOf(address(this)); }
    function withdrawToken(address token) external onlyOwner {
        uint256 bal = IERC20(token).balanceOf(address(this));
        if (bal > 0) IERC20(token).transfer(owner, bal);
    }
    receive() external payable {}
    function withdrawETH() external onlyOwner { payable(owner).transfer(address(this).balance); }
}
