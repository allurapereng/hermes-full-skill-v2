# Semgrep DeFi Rules — 27 Working Rules

Tested on Monetrix (47 findings), Tare (90), Pendle (78) with basic rules; advanced rules add 18 more targeted findings. ~80% false-positive rate — triage required.

## Basic Rules (6)

### 1. unchecked-external-call
```yaml
rules:
  - id: unchecked-external-call
    patterns:
      - pattern: |
          (bool $SUCCESS, ) = $ADDR.call{...}(...);
      - pattern-not-inside: |
          require($SUCCESS, ...);
      - pattern-not-inside: |
          if (!$SUCCESS) { ... }
    message: "External call return value not checked — potential silent failure"
    languages: [solidity]
    severity: WARNING
```

### 2. reentrancy-pattern (state update after external call)
```yaml
  - id: state-update-after-external-call
    patterns:
      - pattern: |
          (bool $SUCCESS, ) = $ADDR.call{...}(...);
          ...
          $STATE = ...;
      - pattern-not-inside: |
          nonReentrant
    message: "State update after external call — potential reentrancy"
    languages: [solidity]
    severity: ERROR
```

### 3. missing-zero-address-check
```yaml
  - id: missing-zero-address-check
    patterns:
      - pattern: |
          function $FUNC(..., address $ADDR, ...) { ... }
      - pattern-not: |
          function $FUNC(..., address $ADDR, ...) {
            ...
            require($ADDR != address(0), ...);
            ...
          }
    message: "Address parameter without zero-address check"
    languages: [solidity]
    severity: WARNING
```

### 4. tx-origin-auth
```yaml
  - id: tx-origin-authentication
    pattern: tx.origin
    message: "tx.origin used — phishing risk. Use msg.sender."
    languages: [solidity]
    severity: ERROR
```

### 5. selfdestruct
```yaml
  - id: selfdestruct-usage
    pattern: selfdestruct(...)
    message: "selfdestruct deprecated (EIP-6780) and dangerous"
    languages: [solidity]
    severity: ERROR
```

### 6. delegatecall-arbitrary
```yaml
  - id: delegatecall-to-arbitrary
    pattern: $ADDR.delegatecall(...)
    message: "delegatecall to variable address — proxy hijack risk"
    languages: [solidity]
    severity: ERROR
```

## Advanced DeFi Rules (21)

### Oracle Manipulation
```yaml
  - id: oracle-spot-price-no-twap
    patterns:
      - pattern: $PAIR.getReserves()
      - pattern-not-inside: |
          function $F(...) ... view ... { ... }
    message: "Uniswap V2 spot price outside view fn — flash loan manipulation risk. Use TWAP."
    languages: [solidity]
    severity: ERROR

  - id: oracle-stale-price-check
    patterns:
      - pattern: $ORACLE.latestRoundData()
      - pattern-not-inside: |
          ...
          require($UPDATEDAT > block.timestamp - $MAXAGE, ...);
          ...
    message: "Chainlink latestRoundData() without staleness check."
    languages: [solidity]
    severity: ERROR
```

### Flash Loan
```yaml
  - id: flash-loan-callback
    patterns:
      - pattern-either:
          - pattern: function executeOperation(...) external { ... }
          - pattern: function onFlashLoan(...) external { ... }
          - pattern: function uniswapV2Call(...) external { ... }
          - pattern: function uniswapV3SwapCallback(...) external { ... }
    message: "Flash loan callback. Verify caller check + repayment."
    languages: [solidity]
    severity: WARNING
```

### ERC4626 / Vault
```yaml
  - id: erc4626-inflation-attack
    patterns:
      - pattern: |
          ($ASSETS * totalSupply()) / totalAssets()
      - pattern-not-inside: |
          ...
          ($ASSETS * (totalSupply() + $V)) / (totalAssets() + $V)
          ...
    message: "ERC4626 share calc without virtual offset — inflation attack. Add virtual shares."
    languages: [solidity]
    severity: ERROR

  - id: vault-balanceof-accounting
    patterns:
      - pattern: $TOKEN.balanceOf(address(this))
      - pattern-not-inside: |
          function $F(...) ... view ... { ... }
    message: "balanceOf(address(this)) for accounting — donation attack risk. Use stored var."
    languages: [solidity]
    severity: WARNING
```

### Reentrancy (advanced)
```yaml
  - id: reentrancy-erc721
    patterns:
      - pattern-either:
          - pattern: $NFT.safeTransferFrom(...)
          - pattern: $NFT.safeMint(...)
      - pattern-not-inside: |
          nonReentrant
    message: "ERC721 safeTransferFrom triggers onERC721Received. Reentrancy risk."
    languages: [solidity]
    severity: ERROR

  - id: reentrancy-erc777
    patterns:
      - pattern-either:
          - pattern: $TOKEN.send(...)
          - pattern: $TOKEN.operatorSend(...)
    message: "ERC777 triggers tokensReceived callback. High reentrancy risk."
    languages: [solidity]
    severity: ERROR
```

### Access Control
```yaml
  - id: missing-onlyowner-on-mint
    patterns:
      - pattern: |
          function mint(...) external {
            ...
            _mint(...);
            ...
          }
      - pattern-not: |
          function mint(...) external onlyOwner { ... }
      - pattern-not: |
          function mint(...) external onlyRole(...) { ... }
    message: "Public mint without access control — anyone can mint!"
    languages: [solidity]
    severity: ERROR
    # NOTE: false-positive prone — add pattern-not for onlyVault, onlyMinter, etc.

  - id: admin-no-timelock
    patterns:
      - pattern: |
          function $F(...) external onlyOwner { ... }
      - metavariable-pattern:
          metavariable: $F
          patterns:
            - pattern-either:
                - pattern: set...
                - pattern: update...
                - pattern: change...
                - pattern: upgrade...
    message: "Admin setter without timelock. Critical changes need 24-48h delay."
    languages: [solidity]
    severity: WARNING
```

### Arithmetic
```yaml
  - id: division-before-multiplication
    patterns:
      - pattern: ($A / $B) * $C
    message: "Division before multiplication = precision loss. Reorder: ($A * $C) / $B"
    languages: [solidity]
    severity: WARNING
    # NOTE: false-positive on intentional math (LogExpMath Taylor series)
```

### Token Integration
```yaml
  - id: unsafe-erc20-transfer
    patterns:
      - pattern: $TOKEN.transfer($TO, $AMT)
      - pattern-not: $TOKEN.safeTransfer($TO, $AMT)
      - pattern-not-inside: |
          require($TOKEN.transfer($TO, $AMT), ...);
    message: "ERC20 transfer() without return check. Use SafeERC20."
    languages: [solidity]
    severity: WARNING

  - id: fee-on-transfer-token
    patterns:
      - pattern: $TOKEN.transferFrom($FROM, address(this), $AMT)
      - pattern-not-inside: |
          ...
          $BALBEFORE = $TOKEN.balanceOf(address(this));
          ...
          $TOKEN.transferFrom($FROM, address(this), $AMT);
          ...
          $BALAFTER = $TOKEN.balanceOf(address(this));
          ...
    message: "transferFrom without balance-diff check — fee-on-transfer accounting errors."
    languages: [solidity]
    severity: WARNING
```

### Proxy / Upgrade
```yaml
  - id: proxy-constructor-in-impl
    patterns:
      - pattern: |
          constructor(...) { ... $STATE = ...; ... }
      - pattern-inside: |
          contract $C is ...Upgradeable... { ... }
    message: "Constructor in upgradeable contract — state lost on upgrade. Use initializer()."
    languages: [solidity]
    severity: ERROR

  - id: missing-initializer-guard
    patterns:
      - pattern: |
          function initialize(...) external { ... }
      - pattern-not: |
          function initialize(...) external initializer { ... }
    message: "Initializer without 'initializer' modifier — can be called multiple times!"
    languages: [solidity]
    severity: ERROR

  - id: storage-gap-missing
    patterns:
      - pattern: |
          contract $C is ...Upgradeable... { ... }
      - pattern-not: |
          contract $C is ...Upgradeable... {
            ...
            uint256[$N] private __gap;
            ...
          }
    message: "Upgradeable contract without storage gap — storage collision risk."
    languages: [solidity]
    severity: WARNING
```

### Governance
```yaml
  - id: voting-power-no-snapshot
    patterns:
      - pattern: $TOKEN.balanceOf($VOTER)
      - pattern-inside: |
          function $F(...) ... { ... $VOTES = $TOKEN.balanceOf($VOTER); ... }
      - pattern-not-inside: |
          function $F(...) ... view ... { ... }
    message: "Voting power from live balanceOf — flash loan governance attack. Use ERC20Votes."
    languages: [solidity]
    severity: ERROR
```

### DoS
```yaml
  - id: unbounded-loop
    patterns:
      - pattern: |
          for (uint256 $I; $I < $ARR.length; ...) { ... }
    message: "Unbounded loop over dynamic array — DoS risk. Add max bound."
    languages: [solidity]
    severity: WARNING
```

## CLI Usage

```bash
# Run all rules
semgrep --config rules/ src/

# Run community Solidity rules
semgrep --config "p/solidity" src/

# JSON output for CI
semgrep --config rules/ src/ --json > results.json

# Summary only
semgrep --config rules/ src/ 2>&1 | grep -E "Findings|❯❱"
```

## YAML Gotcha

Solidity `{value: $AMT}` inside a pattern **breaks the YAML parser** ("mapping values not allowed here"). Split such rules into separate files or avoid `call{value: ...}` patterns.
