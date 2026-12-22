# Dedaub Security Suite — Setup & Usage

Dedaub is a smart contract security firm offering static analysis (50+ detectors),
a bytecode decompiler, and on-chain monitoring. Their tools complement Slither/Aderyn
with deeper dataflow analysis.

## Products

| Product | URL | Access | Cost |
|---------|-----|--------|------|
| Security Suite (static analysis) | app.dedaub.com | API key required | Free tier (limited projects) |
| Decompiler | library.dedaub.com/decompile | Browser only | Free |
| Monitoring CLI | github.com/Dedaub/monitoring-cli | OAuth login | Free tier |
| srcup (upload CLI) | github.com/Dedaub/srcup | API key | Free with account |
| srcwarnings (results CLI) | github.com/Dedaub/srcwarnings | API key | Free with account |

## Installation

### srcup (upload projects for analysis)
```bash
# MUST use isolated venv — conflicts with hermes-agent's pydantic/typer/click versions
python3 -m venv /tmp/dedaub-env
source /tmp/dedaub-env/bin/activate
pip install git+https://github.com/Dedaub/srcup
srcup --help  # verify
```

**Pitfall:** Installing into the main hermes-agent venv causes:
- `ImportError: cannot import name 'PlainValidator' from 'pydantic'` (needs pydantic v2, hermes has v1)
- `TypeError: Secondary flag is not valid for non-boolean flag` (typer/click version conflict)
Always use an isolated venv.

### srcwarnings (retrieve analysis results)
```bash
pip install git+https://github.com/Dedaub/srcwarnings
# OR in the same isolated venv
```

### monitoring-cli (on-chain SQL alerts)
```bash
# Requires Python >= 3.13 (check with python3 --version)
# If on 3.11: use uv to get correct Python:
uv tool install git+https://github.com/Dedaub/monitoring-cli
dedaub-monitoring install-skill
dedaub-monitoring login  # browser OAuth flow
```

## API Key Setup

1. Create account at https://app.dedaub.com (free)
2. Click profile icon (top right) → Generate API key
3. Store: `export WD_API_KEY=<key>` or write to `~/.config/dedaub/credentials`

## Usage: Upload + Analyze

```bash
# 1. Build the project first (srcup reads build artifacts)
forge build  # or hardhat compile

# 2. Upload
srcup --api-key $WD_API_KEY \
  --framework Foundry \
  --init \
  --name MyProject \
  /path/to/project

# 3. Wait for analysis (returns project-id + version-id)

# 4. Retrieve warnings
srcwarnings --api-key $WD_API_KEY \
  --project-id <PID> --version-id <VID>
```

## Known Limitations (Jul 2026)

- **Free tier: "License limit reached"** — limited number of projects. Delete old projects to make room.
- **Cloudflare blocks ALL automated access** to app.dedaub.com and library.dedaub.com from servers. Browser-only for decompiler.
- **monitoring-cli requires Python 3.13+** — won't install on 3.11.
- **srcup framework support:** Brownie, Hardhat, Solc, Standard, Truffle, Vyper, Foundry.

## Decompiler (browser-only workaround)

When Cloudflare blocks server access, the user can:
1. Open https://library.dedaub.com/decompile in their browser
2. Paste contract address + select chain
3. Screenshot or copy the decompiled output
4. Send to agent for analysis

## Dedaub's 50+ Detectors (categories)

From docs: "analyzes smart contracts for over 50 different vulnerable code patterns"
Covers: reentrancy, access control, arithmetic, uninitialized storage,
delegatecall, tx.origin, gas issues, ERC20/721 compliance, etc.

## When to Use Dedaub vs Other Tools

```
Dedaub Security Suite:  deep dataflow analysis, catches subtle state bugs
Slither:                fast pattern matching, good for known patterns
Aderyn:                 Rust-based, 88 detectors, good for OZ-specific issues
Semgrep:                custom rules, flexible pattern matching

Use Dedaub as CROSS-VALIDATION alongside Slither/Aderyn.
If Dedaub finds something Slither missed → likely a real finding.
If all agree → high confidence.
```
