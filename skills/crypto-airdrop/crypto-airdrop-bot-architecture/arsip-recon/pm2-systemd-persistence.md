# PM2 + Systemd Persistence for VPS

## Problem
PM2 processes die when Hermes gateway restarts or API key changes.

## Solution: PM2 as Systemd Service

### Setup (run once)
```bash
# Generate systemd unit
pm2 startup systemd -u root --hp /root

# Enable & start
systemctl enable pm2-root
systemctl start pm2-root

# Save current process list
pm2 save
```

### Result
- `/etc/systemd/system/pm2-root.service` - systemd unit
- `/root/.pm2/dump.pm2` - saved process list
- PM2 runs as **independent systemd service** - survives Hermes gateway restart

### Verification
```bash
systemctl status pm2-root   # should be active (running)
pm2 list                    # all processes should show online/stopped (not errored)
```

### After Config Changes
```bash
# Edit ecosystem.config.js
# Then:
pm2 save   # updates dump.pm2
```

### Key Points
- `ExecStop=pm2 kill` only runs on **explicit** `systemctl stop pm2-root`
- Hermes gateway restart ≠ systemd stop → PM2 survives
- API key change in Hermes ≠ PM2 restart
- All bots defined in single `/root/ecosystem.config.js`

## Process Config Best Practices

### Daemon Bots (autorestart: true)
```javascript
{
  name: 'bot-name',
  script: 'bot.js',
  cwd: '/root/bot-folder',
  autorestart: true,
  max_restarts: 10,
  min_uptime: '30s',
  interpreter: '/usr/bin/python3.10',  // or 'node'
  // ...
}
```

### One-Shot Bots (autorestart: false)
```javascript
{
  name: 'bot-setup',
  script: 'register.js',
  cwd: '/root/bot-folder',
  autorestart: false,
  // ...
}
```

## Common Issues

| Issue | Fix |
|-------|-----|
| `pm2 list` empty after reboot | `systemctl enable pm2-root` not run |
| Processes errored on startup | Check `pm2 logs <name>` - usually missing deps or config |
| Port already in use | `ss -tlnp | grep PORT` - kill old process or change port |
| PM2 not saving | Run `pm2 save` as root (same user that runs PM2) |