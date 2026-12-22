# 1. Reconnaissance

## 1. Reconnaissance

### On-chain contract discovery
```bash
# Check if contract has code
cast code <ADDRESS> --rpc-url <RPC> | wc -c

# Extract function selectors from bytecode
BYTECODE=$(cast code <ADDRESS> --rpc-url <RPC>)
python3 -c "
import re
bc = '''$BYTECODE'''
sels = set()
for m in re.finditer(r'63([0-9a-f]{8})(?!0000)', bc):
    s = m.group(1)
    if int(s, 16) > 0 and int(s, 16) != 0x63:
        sels.add('0x'+s)
for s in sorted(sels): print(s)
"

# Check proxy type (EIP-1967, UUPS, Beacon, EIP-1167)
cast storage <ADDRESS> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url <RPC>
cast storage <ADDRESS> 0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103 --rpc-url <RPC>
cast storage <ADDRESS> 0xa3f0ad74e5423aebfd80d3ef4346578331a914b2fd2a12cc02e8e5ef01d2bd86 --rpc-url <RPC>

# Detect minimal proxy (EIP-1167) - bytecode starts with 363d3d373d3d3d363d73
```

### Source code acquisition
- Check Etherscan/Basescan verified source
- Clone from GitHub/GitLab
- NPM package: `npm pack <package>` then extract
- If only bytecode available, use decompiler
- **Blockscout keyless API (when Etherscan needs API key):**
  ```bash
  # Etherscan V2 now requires API key. Blockscout works keyless:
  IMPL=0x...  # implementation address (resolve proxy first!)
  curl -s "https://eth.blockscout.com/api/v2/smart-contracts/$IMPL" | python3 -c "
  import json,sys,os
  d=json.load(sys.stdin)
  open(f'src/{d.get(\"name\",\"Contract\")}.sol','w').write(d.get('source_code',''))
  for a in d.get('additional_sources',[]):
      fp=a.get('file_path','')
      if 'openzeppelin' in fp or 'forge-std' in fp: continue
      os.makedirs(os.path.dirname(f'src/{fp}'),exist_ok=True)
      open(f'src/{fp}','w').write(a.get('source_code',''))
  "
  ```
  **Pitfall:** Blockscout's `name` field can be mislabeled (e.g. oracle impl returned "RegistryAccess"). Always verify by reading extracted source.
  See `references/closed-source-audit-workflow.md` in bug-bounty-submission skill for full workflow.

### Protocol documentation
- Check docs site for whitepapers, security considerations
- Read audit reports for "known issues" = free leads
- Look at symbolic model verification results
- **Search audit PDFs for keywords** before reporting: `strings audit.pdf | grep -i "sync\|donat\|inflat\|your.bug.pattern"`
- Install `python3 -m pip install PyPDF2` for structured PDF text extraction

### Tool setup
```bash
forge init audit --no-commit
cd audit && forge install foundry-rs/forge-std --no-commit

cat > foundry.toml << 'EOF'
[profile.default]
src = "src"
lib = "lib"
rpc_endpoints = { base = "https://base.gateway.tenderly.co" }
EOF
```

