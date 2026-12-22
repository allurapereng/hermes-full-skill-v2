## B. Trading/Sniper Bot Porting (EVM↔Solana)

- **Verify EVERYTHING before claiming done** — grep ALL references, fix in one pass, `python -c "from sniper import config, db; db.init()"`, then run; never say "sudah fix" without proof.
- **CA detection regex per chain** (silent-failure trap): EVM `0x[a-fA-F0-9]{40}`; Solana `[1-9A-HJ-NP-Za-km-z]{32,44}` (base58 excludes 0,O,I,l) — validate with a known CA before deploy.
- **Porting order:** fix chain-specific patterns first → swap libraries (web3→solders, Uniswap→Jupiter lite-api, ERC-20→SPL) → DON'T rename DB columns (`eth_spent` etc. are just names) → audit every `config.*` reference.
- **Dexscreener bonding-curve trap:** new pump.fun tokens report `liquidity: null` — parse MC/LIQ/VOL/HLD from the Telegram post first, Dexscreener second.
- **LLM learning loop:** token fingerprinting on entry → outcome on close → `derive_lessons()` every 5 closes → inject win/loss patterns into the decision context.
- **Dedup:** `dict.fromkeys` in-message + persistent `calls` table recorded BEFORE any check — never buy the same CA twice, never re-process a skipped CA.
- **Full checklist, DB schema, post parser, error patterns:** `references/crypto-bot-porting.md`.
- **Telegram sessions/QR login/control bots:** skill `telegram-automation` (berkas `bot-dual-client-sessions.md` + `scripts/qr_login_telegram.py`).

