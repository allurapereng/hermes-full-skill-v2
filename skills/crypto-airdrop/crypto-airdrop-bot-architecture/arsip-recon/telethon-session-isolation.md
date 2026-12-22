# Telethon Session Isolation Patterns

## Problem
Running multiple Telegram userbot processes (PM2) with the same `.session` file causes:
```
sqlite3.OperationalError: database is locked
```

## Root Cause
Telethon uses SQLite for session storage. Concurrent access from multiple processes = lock contention.

## Solution: Separate Session Files Per Process

### Pattern
```python
# monitor.py
SESSION = "/root/bot-folder/bot_monitor_session"

# auto_claim.py  
CLAIM_SESSION = "/root/bot-folder/bot_claim_session"
```

Each PM2 process gets its own session file:
- `bot_monitor_session.session` - for monitoring/notifications
- `bot_claim_session.session` - for claim automation
- `bot_xyz_session.session` - for any other process

## Login Flow
1. Delete old session files: `rm /root/bot-folder/*.session*`
2. Run login script for EACH session file (interactive, one-time)
3. Session persists - no OTP needed on restart

## Login Script Template
```python
import asyncio
from telethon import TelegramClient

API_ID = YOUR_API_ID
API_HASH = "YOUR_API_HASH"
SESSION_PATH = "/root/bot-folder/unique_session_name"

async def main():
    client = TelegramClient(SESSION_PATH, API_ID, API_HASH)
    await client.start()  # prompts for phone + OTP
    me = await client.get_me()
    print(f"Logged in as: {me.first_name} ({me.phone})")
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
```

## Best Practices
- **Never share sessions** between PM2 processes
- **Name sessions clearly**: `{bot}_{role}_session`
- **Store in bot folder**: `/root/bot-name/`
- **Backup sessions** before major changes
- **Auto-detect notify target**: `me.id` after login (not hardcoded)

## Debugging
- `ls -la /root/bot-folder/*.session*` - verify separate files exist
- `sqlite3 session.session ".schema"` - inspect session DB
- Lock error = check `pm2 list` for duplicate processes using same session