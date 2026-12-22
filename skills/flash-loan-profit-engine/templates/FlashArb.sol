// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

// TEMPLATE eksekutor flash-loan arb (Base). Salin, ganti WETH bila rantai lain,
// lalu sesuaikan VAULT dengan penyedia pinjaman setempat.
// Pola kunci: `run()` MENGEMBALIKAN laba sehingga `eth_call` jadi simulasi gratis
// yang angkanya sama dengan eksekusi nyata; `minProfit` membuat tx gugur sendiri
// bila laba menyusut sebelum masuk blok.

interface IERC20 {
    function balanceOf(address) external view returns (uint256);
    function transfer(address, uint256) external returns (bool);
    function approve(address, uint256) external returns (bool);
}

interface IUniV3Pool {
    function swap(address recipient, bool zeroForOne, int256 amountSpecified, uint160 sqrtPriceLimitX96,
        bytes calldata data) external returns (int256, int256);
    function token0() external view returns (address);
    function token1() external view returns (address);
}

interface IVault {
    function flashLoan(address recipient, address[] memory tokens, uint256[] memory amounts, bytes memory userData) external;
}

contract FlashArb {
    address public owner;
    IVault public constant VAULT = IVault(0xBA12222222228d8Ba445958a75a0704d566BF2C8); // Balancer V2, fee 0
    address public constant WETH = 0x4200000000000000000000000000000000000006;       // Base
    uint160 private constant MIN_SQRT = 4295128739;
    uint160 private constant MAX_SQRT = 1461446703485210103287273052203988822378723970342;

    struct Job {
        address token;
        address buyPool;   // pool murah
        address sellPool;  // pool mahal
        uint256 amount;    // WETH dipinjam
        uint256 minOut;    // minimal token dari leg beli
        uint256 minProfit; // laba minimal (wei WETH) agar tx sah
    }

    error NotOwner();
    error NotVault();
    error TooLittleProfit(uint256 profit, uint256 minProfit);

    modifier onlyOwner() { if (msg.sender != owner) revert NotOwner(); _; }
    constructor() { owner = msg.sender; }
    receive() external payable {}

    function setOwner(address baru) external onlyOwner { owner = baru; }

    function tarik(address token) external onlyOwner {
        uint256 b = token == address(0) ? address(this).balance : IERC20(token).balanceOf(address(this));
        if (token == address(0)) { (bool ok,) = owner.call{value: b}(""); require(ok, "kirim gagal"); }
        else { IERC20(token).transfer(owner, b); }
    }

    function run(Job calldata j) external onlyOwner returns (uint256 laba) {
        address[] memory toks = new address[](1);
        uint256[] memory jml = new uint256[](1);
        toks[0] = WETH; jml[0] = j.amount;
        VAULT.flashLoan(address(this), toks, jml, abi.encode(j));
        laba = IERC20(WETH).balanceOf(address(this)); // sisa setelah repay
        if (laba < j.minProfit) revert TooLittleProfit(laba, j.minProfit);
        IERC20(WETH).transfer(owner, laba);
    }

    function receiveFlashLoan(address[] memory, uint256[] memory amounts, uint256[] memory feeAmounts, bytes memory data) external {
        if (msg.sender != address(VAULT)) revert NotVault();
        Job memory j = abi.decode(data, (Job));

        IERC20(WETH).approve(j.buyPool, amounts[0]);
        bool zBeli = IUniV3Pool(j.buyPool).token0() == WETH;
        IUniV3Pool(j.buyPool).swap(address(this), zBeli, int256(amounts[0]), zBeli ? MIN_SQRT + 1 : MAX_SQRT - 1, "");

        uint256 dapat = IERC20(j.token).balanceOf(address(this));
        require(dapat >= j.minOut, "hasil beli kurang");
        IERC20(j.token).approve(j.sellPool, dapat);
        bool zJual = IUniV3Pool(j.sellPool).token0() == j.token;
        IUniV3Pool(j.sellPool).swap(address(this), zJual, int256(dapat), zJual ? MIN_SQRT + 1 : MAX_SQRT - 1, "");

        uint256 utang = amounts[0] + feeAmounts[0];
        require(IERC20(WETH).balanceOf(address(this)) >= utang, "tidak cukup bayar");
        IERC20(WETH).transfer(address(VAULT), utang);
    }

    function uniswapV3SwapCallback(int256 a0, int256 a1, bytes calldata) external {
        if (a0 > 0) IERC20(IUniV3Pool(msg.sender).token0()).transfer(msg.sender, uint256(a0));
        else if (a1 > 0) IERC20(IUniV3Pool(msg.sender).token1()).transfer(msg.sender, uint256(a1));
        else revert NotVault();
    }
}
