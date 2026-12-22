# Silvana S12 — Swap Bot Smart Upgrade Reference

## Context
Silvana Season 11 bot: ping-pong swap EDELx↔cETH via Silvana RFQ + Walley wallet on Canton Network. User wanted to add intelligence to detect and prevent losses from EDELx/cETH price volatility, without touching the core swap logic.

## Upgrade: Lapis 1 (Pre-Execution) + Lapis 2 (In-Execution)

### New Files
- `price-history.js` — ring buffer 80 samples, trend detection (linear regression), volatility, spread baseline
- Spread baseline: per-hour historical spread from bid-ask, fallback to 24h average, anomaly detection at 2.5x average

### Config Additions
```json
{
  "preExecution": {
    "enabled": true,
    "trendWindow": 10,
    "minHourlyDrop": -0.5,
    "minHourlyRise": 1.0,
    "spreadAbnormalX": 2.5,
    "maxQuoteDeviation": 0.5,
    "maxQuoteRejections": 3
  },
  "inExecution": {
    "enabled": true,
    "autoCloseProfit": 1.0,
    "cutLoss": -5.0,
    "mtmLogInterval": 600,
    "dynamicNetGate": true,
    "volatilityHigh": 2.0,
    "volatilityLow": 0.3
  }
}
```

### Index.js Insertion Points
1. After price fetch (`usdPx`): record price to ring buffer + spread baseline
2. After night/day check, before sizing: BUKA gate (trend check), spread anomaly gate, MTM block
3. Before net gate: dynamic minNetUsd based on volatility
4. MTM block can override `deliver` to `cETH` with `mtmOverridden` flag

### Dashboard Additions
- `/api/market` — price history summary + spread baseline
- `/api/risk` — per-account risk status with MTM data
- Panel: MTM (cETH→EDELx, P&L%, auto-close/cut-loss), Trend Gate, Spread Gate, Config

### Key Pitfalls
- MTM block must use `mtmOverridden` flag, not check `deliver` variable (which may already be set by MTM)
- `volatility` variable must be computed in Lapis 1 before Lapis 2 uses it
- Spread from price feed ≠ real RFQ spread; baseline is more accurate
- BUKA gate (opening position) is often forgotten — most bots only gate CLOSE

## Verified: August 2026
- Syntax check: all files pass `node --check`
- JSON config: passes `python3 -m json.tool`
- Dashboard: tested on port 3001