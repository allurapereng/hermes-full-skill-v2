# setup-vps.sh — VPS Provisioning for Audit Tools
# Full script at: ~/.hermes/superagent-v7/tools/setup-vps.sh
# Usage: bash setup-vps.sh
# Tested: Ubuntu 22.04/24.04, Debian 12
#
# Installs (in order):
# 1. System deps (python3, git, curl, build-essential)
# 2. Foundry (forge, cast, anvil) via foundryup
# 3. Python tools: slither-analyzer, semgrep, mythril, halmos, z3-solver, web3, solc-select, crytic-compile
# 4. Solc versions: 0.8.29, 0.8.26, 0.8.23 (via solc-select + solcx)
# 5. Echidna (binary from GitHub releases)
# 6. Medusa (binary: medusa-linux-x64.tar.gz)
# 7. Aderyn (binary from GitHub, fallback: cargo install)
# 8. Node.js 22 + ethers.js
#
# After setup:
#   unzip SUPERAGENT-v7-LIGHT.zip -d ~/.hermes/superagent-v7/
#   export PATH="$HOME/.foundry/bin:$PATH"
#   ~/.hermes/superagent-v7/tools/run-all-tools.sh /path/to/target
#
# Total time: ~10-15 minutes on fresh VPS
