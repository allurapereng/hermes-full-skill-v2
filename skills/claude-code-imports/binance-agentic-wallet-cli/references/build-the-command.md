# Build the Command

## Build the Command

Always follow these steps to build the command correctly:

1. **Always read the reference file first.** Before constructing any command, open the reference file listed in the table above and read the Syntax and Parameters sections for that command. Do not rely on memory or guess the parameter format.
2. **Build the command.** Use the exact syntax from the reference file.
3. **Always append `--json`.** This ensures the output is machine-readable JSON. Every command supports this flag.
4. **Confirm before execution.** Confirm with the user each time before any state-changing command, unless the user explicitly asks to skip confirmation. Remind the user to do their own research (DYOR). For trades without explicit slippage, disclose the default ("auto"). Only proceed on clear affirmative replies (e.g., "yes", "confirm", "go ahead"). Treat anything else as non-confirmation and re-prompt.
   - **Payment-token selection.** When the user names what to buy and how much but does not specify which token to pay with (the `fromToken`): if the wallet holds a suitable token with sufficient balance, pick one and proceed — don't make it a separate question. If no suitable payment token is available, tell the user to top up or swap first. Either way this does not waive the confirmation of the trade itself.
5. **External sign two-step flow.** As soon as a request needs `contract-call` or `sign-message`, run `wallet settings --json` and confirm `devMode.enabled=true` — before building or previewing anything. If it is off or expired, tell the user how to enable it in the Binance App (Agentic Wallet management page → Settings → Developer Mode; steps in [external-sign.md](references/external-sign.md#enabling-developer-mode)) and wait until it is on. Then run `preview`, show the user the parsed transaction/message and risk details, get explicit confirmation, and only then run `execute` with the `requestId` from the preview. If preview returns an error, do not attempt `execute`.
6. **`contract-call --value` is in wei**, not human-readable like `--amount` in other commands. 1 BNB is `--value 1000000000000000000`.
7. **Conditional/triggered instructions: never silently downgrade to immediate execution.** When the user's instruction carries a *condition* — "sell when it hits $310", "buy if it drops to $Y", "when the price reaches Z" — that is a **trigger order** (use `limit-order`), NOT an immediate market order. If the conditional order cannot be placed (e.g. `limit-order` returns an error such as `Ondo-related tokens cannot be traded`, or the asset/venue doesn't support limit orders):
   - **Do NOT fall back to `market-order swap` to execute immediately at the current price.** Executing now at a price the user did not agree to violates their intent and is irreversible.
   - **Stop and tell the user** what failed (relay the actual CLI error), then offer explicit choices: (a) hold and have them tell you to sell when the price actually reaches the target, (b) execute now at the *current* market price — state it and how far it is from their target, or (c) pick a different asset. **Wait for the user to choose before doing anything.**
   - Determine support **at runtime from the CLI's actual response** (try the `limit-order`, read the result) — do not hard-code which assets do or don't support limit orders, since that changes as the platform evolves.
   - General principle: any action that diverges from the user's stated intent must be surfaced explicitly and confirmed before execution — never resolved by silently substituting a different action.

---

