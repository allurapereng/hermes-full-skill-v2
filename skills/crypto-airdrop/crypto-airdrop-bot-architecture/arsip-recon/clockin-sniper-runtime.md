
## Shareable package checklist (validated)

A clean handoff was built under a separate `clockin-sniper-share/` directory and packaged as `clockin-sniper-share.tar.gz`.

Validated contents:
- `.env.example` with blank `PRIVATE_KEY`, `TG_API_ID`, `TG_API_HASH`, `BOT_TOKEN`, and `ADMIN_ID`
- `README.md` documenting X polling, CA gating, Dexscreener lookup, RPC/router configuration, PM2, live/monitor modes, exits, and security
- source tree only; no `.env`, database, virtualenv, logs, sessions, or bytecode
- all Python modules passed `py_compile`

The package defaulted to `LIVE_TRADE=0`, while public router/RPC/X-source values remained populated. Before sharing, scan the generated files for recognizable fragments of private keys, bot tokens, API hashes, and account IDs. `zip` may be absent; use tar with exclusions placed before the archive arguments:

```bash
tar --exclude='node_modules' --exclude='__pycache__' --exclude='venv' \\
    --exclude='logs' --exclude='*.pyc' --exclude='*.db' \\
    -czf /root/<name>-share.tar.gz <name>-share/
```

## X trusted-source runtime behavior

The X adapter must gate all execution on both conditions:

```python
cas = list(dict.fromkeys(CA_RE.findall(text)))
db.record_tweet(tweet_id, screen_name, text, cas[0] if cas else None)
if not cas:
    continue
```

A normal project announcement or ticker-only tweet is therefore recorded and skipped; it cannot trigger a buy. Verify this with a live scrape of the configured handle and print recent tweet IDs/text before enabling live trading. Confirm the DB source uses the expected `screen_name`, `enabled=1`, and the `.env` `X_TARGETS` list matches.

## Settings synchronization gotcha

The panel's LIVE/MONITOR label is read from SQLite (`db.get('live_trade')`), while startup's Trader creation is controlled by `.env` (`LIVE_TRADE`). Both must be synchronized. The DB setter is named `set_` (trailing underscore), not `set`:

```bash
python3 -c "from sniper import db; db.init(); db.set_('live_trade', '1')"
```

After changing either setting, restart PM2 and verify both logs and `/start` panel text. A live Trader log alone does not guarantee the panel will show LIVE.
