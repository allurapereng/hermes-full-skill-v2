# The Pattern

## The Pattern

**Do NOT waste time fixing the full repo build.** Extract core logic into a standalone Foundry project.

### Step 1: Identify Buildable Core

```
Priority order:
1. State-changing contracts with complex logic (vaults, routers, oracles)
2. Libraries with math (interest models, share price, rounding)
3. Storage contracts (ERC-7201 patterns)
4. Skip: interfaces-only, mocks, test helpers, LayerZero/Uniswap wrappers
```

### Step 2: Create Standalone Project

```bash
mkdir -p /tmp/<name>-standalone/{src,test,lib}
cd /tmp/<name>-standalone
forge init --no-git --force

# Copy ONLY files that don't need unresolvable deps
cp /path/to/repo/src/CoreLogic.sol src/
cp /path/to/repo/src/MathLib.sol src/

# Create MINIMAL interfaces for external deps
cat > src/interfaces/IExternal.sol << 'EOF'
// SPDX-License-Identifier: MIT
pragma solidity 0.8.29;
interface IExternal {
    function neededFunction(uint256) external returns (uint256);
}
EOF

# Fix imports
find src -name "*.sol" -exec sed -i 's|"../interfaces/|"./interfaces/|g' {} \;

# Install OZ (usually needed)
forge install OpenZeppelin/openzeppelin-contracts --no-git
forge install OpenZeppelin/openzeppelin-contracts-upgradeable --no-git

# Remappings
cat > remappings.txt << 'EOF'
@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/
@openzeppelin/contracts-upgradeable/=lib/openzeppelin-contracts-upgradeable/contracts/
forge-std/=lib/forge-std/src/
EOF
```

### Step 3: Configure foundry.toml

```toml
[profile.default]
solc = "0.8.29"  # Match target repo
src = "src"
out = "out"
libs = ["lib"]
via_ir = true     # If target uses it
optimizer = true
optimizer_runs = 200
evm_version = "cancun"  # Match target
```

### Step 4: Build and Verify

```bash
forge build 2>&1 | tail -5
# If stack-too-deep: enable via_ir
# If missing imports: create minimal stubs
# Iterate until: "Compiler run successful!"
```

