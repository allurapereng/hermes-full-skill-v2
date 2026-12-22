---
name: merger-model
description: "Use when modelling EPS accretion or dilution in M&A."
version: 2.0.0
author: kurasi-hermes
license: MIT
vendor: impor
tags: [finance, excel, mna, accretion-dilution, valuation, purchase-accounting]
triggers: ["build a merger model", "is this deal accretive", "accretion dilution analysis", "breakeven synergies", "hitung merger model excel"]
dependencies: [excel-author, 3-statement-model]
metadata:
  hermes:
    category: finance
---

## Environment

Headless **openpyxl** — you write an `.xlsx` to disk. Follow `excel-author` for
cell colors, formulas, named ranges, and sensitivity tables. Recalculate before
delivery; this host has no LibreOffice, so `../excel-author/scripts/recalc.py`
exits 1 and `data_only=True` then returns `None` (read `excel-author` for the
`formulas` fallback). Never ship a workbook with stale or absent cached values.

# Merger Model

Accretion/dilution analysis for an acquisition: pro forma EPS impact, synergy
sensitivity, purchase price allocation (PPA), and the minimum synergy needed for
the deal to be EPS-neutral.

## When to use

- "Build a merger model" / "is this deal accretive or dilutive?".
- "Merger consequences analysis" for a pitch book or board memo.
- Sensitivity of EPS to offer premium, cash/stock mix, and synergies.
- Breakeven synergies — "how much synergy does this deal need to be neutral?".

**Bukan untuk:** building the standalone acquirer/target statements
(→ `3-statement-model`); leveraged buyout returns (→ `lbo-model`); trading
comparables or precedent multiples (→ `comps-analysis`); a deck built from this
model (→ `pptx-author`); live Excel/Office-JS sessions. For market data, use a
configured MCP or SEC EDGAR/IR pages; if a number cannot be sourced, mark the
cell `[UNSOURCED]` — never fabricate.

## Langkah kerja

1. **Inputs (assumptions tab).** Acquirer: price, diluted shares, LTM/NTM EPS
   (GAAP and adjusted), tax rate, pre-tax cost of debt, cash, existing debt.
   Target: price, shares, LTM/NTM EPS or net income, net debt. Deal: offer price
   per share (or premium), cash/stock mix, new debt raised, synergies with
   phase-in, transaction and financing fees, expected close.
2. **Purchase price.** Equity value = offer price × target diluted shares;
   premium = offer/current − 1; EV = equity value + net debt assumed; implied
   EV/EBITDA and P/E. Flag any multiple that is not meaningful (negative EBITDA
   or EPS).
3. **Sources & uses.** Sources = new debt + cash on hand + new stock issued;
   uses = equity purchase price + target debt refinanced + transaction fees +
   financing fees. Totals must tie exactly.
4. **Consideration.** New shares issued = stock consideration ÷ acquirer share
   price. Cash consideration creates foregone interest income (after tax);
   new debt creates interest expense (after tax). Do not double-count: cash
   used and debt raised are both in sources.
5. **PPA.** Goodwill = consideration − fair value of identifiable net assets
   (residual). Write-ups increase depreciation; intangibles add amortization.
   Tax-effect these adjustments at the acquirer's marginal rate unless the deal
   structure says otherwise (e.g. asset deal, non-deductible amortization).
   Disclose DTL/DTA assumptions rather than burying them in a single plug.
6. **Pro forma EPS, Year 1–3.** Acquirer NI + target NI + after-tax synergies +
   after-tax adjustments (foregone interest, new debt interest, incremental
   D&A/amortization) ÷ pro forma diluted shares. Show GAAP and adjusted EPS,
   then accretion/(dilution) % = pro forma EPS ÷ standalone EPS − 1.
7. **Sensitivity and breakeven.** Grid EPS accretion vs. synergies × offer
   premium, and vs. cash/stock mix. Solve breakeven after-tax synergies as
   `S = EPS_standalone × N_pro_forma − (NI_acquirer + NI_target + other
   after-tax adjustments)`; pre-tax = `S ÷ (1 − t)`.
8. **Checks, recalc, report.** Ties on sources/uses, share count roll-forward,
   PPA ties to consideration, no hard-coded cells, no `#REF!`. Recalc, then read
   back the computed cells before reporting. Return workbook + one-page merger
   consequences summary (pro forma EPS, accretion %, breakeven synergies).

## Edge case

- **Target P/E above acquirer P/E** → a stock-funded deal is dilutive before
  synergies; 100% cash can flip it. Show the mix grid, not one case.
- **Negative target EPS/EBITDA** → P/E and EV/EBITDA are NM; use EV/Sales or
  state that the deal is dilutive by construction.
- **Synergy phase-in** → Year 1 is often 25–50% of run-rate; never put 100% in
  Year 1 without saying so. Tax synergies at acquirer's marginal rate.
- **Share count** → use diluted shares (options/RSUs) and the correct share
  price for the exchange ratio; stock deals dilute count, not cash.
- **Circularity** → PPA amortization and share count are fixed inputs; avoid
  linking EPS back into offer price. If you model a derivative, solve once and
  freeze the input.
- **Fiscal-year mismatch** → align target's stub period before summing NI.
- **Minority interest / carve-outs** → add only the acquired share of NI.
- **Fees** → transaction fees are expensed (after tax), financing fees are
  capitalized and amortized; do not put both in one line.
- **Currency** → translate target at a stated FX rate and keep it as an input.

## Guardrail

- EPS accretion is **not** value creation. Do not present accretion as an
  investment recommendation; state the source of the number (synergies,
  financing, PPA) and what happens if they miss.
- Every exogenous number needs a source or `[UNSOURCED]`. User-provided data is
  acceptable when labeled.
- Do not hide a plug: name the balancing line and its amount.
- Keep both GAAP and adjusted EPS; dropping one changes the verdict.

## Kriteria selesai

- [ ] Sources = uses exactly; PPA ties to consideration; share count rolls.
- [ ] Pro forma EPS for Years 1–3 with GAAP and adjusted columns.
- [ ] Two sensitivity grids + breakeven synergies with formula shown.
- [ ] Recalc run and output verified (not merely written).
- [ ] One-page summary with verdict, key assumptions, and downside case.

## Sumber

- Wall Street Prep — Merger Model (accretion/dilution formula, offer price,
  cash vs. stock, PPA): https://www.wallstreetprep.com/knowledge/merger-model/
- Corporate Finance Institute — Merger Consequences Analysis:
  https://corporatefinanceinstitute.com/resources/financial-modeling/merger-consequences/
- Anthropic financial-services (source of this skill, Apache-2.0; merger-model
  skill confirmed present under vertical-plugins/investment-banking/skills):
  https://github.com/anthropics/financial-services
- python-pptx not used here; Excel recalc caveat from local host test of
  `../excel-author/scripts/recalc.py` (exit 1, no LibreOffice, 2026-12-21).
