# run-all-tools.sh — 30-Item Audit Matrix Automation
# Full script at: ~/.hermes/superagent-v7/tools/run-all-tools.sh
# Usage: bash run-all-tools.sh /path/to/target [ContractName]
#
# Runs items 1-21 automatically (static + dynamic + formal + on-chain).
# Items 22-30 (manual/economic/skills) require agent reasoning.
#
# Key features:
# - Tier 1 (static) runs ALL in parallel (background processes)
# - Tier 2 (dynamic) waits for build, then runs fuzzers in parallel
# - Tier 3 (formal) runs Halmos with 2 solvers + Z3 in parallel
# - Tier 4 (on-chain) runs bytecode + storage + events in parallel
# - Timeout → auto-retry with different config
# - Final report: checklist with ✅/❌/⚠️ per tool
# - Exit message: "ALL TOOLS COMPLETE" or "N TOOLS FAILED — RETRY"
#
# Tested on: Kiln (2K lines, ~3 min), Vault Bridge (2.4K lines, ~5 min)
