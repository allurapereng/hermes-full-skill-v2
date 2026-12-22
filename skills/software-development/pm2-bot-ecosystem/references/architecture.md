# Architecture

## Architecture

### PM2 Ecosystem Config

Single source of truth: `/root/ecosystem.config.js`

```js
module.exports = {
  apps: [
    // DAEMON BOTS — autorestart=true, run forever
    { name: 'gxt', script: 'bot.js', cwd: '/root/gxt-bot', autorestart: true, ... },
    { name: 'interlink', script: 'bot.py', cwd: '/root/interlink-bot', autorestart: true, ... },
    { name: 'xreign', script: 'bot.js', cwd: '/root/xreign-bot', autorestart: true, ... },
    { name: 'gram', script: 'ultimate-bot.js', cwd: '/root/gram-bot', autorestart: true, ... },
    { name: 'cashback', script: 'bot.js', cwd: '/root/cashback-bot', autorestart: true, ... },
    { name: 'edel', script: 'runway_worker.py', cwd: '/root/edel-bot', autorestart: true, ... },
    { name: 'grofty', script: 'bot.js', cwd: '/root/grofty-bot', autorestart: true, ... },
    { name: 'grofty-dash', script: 'dashboard-server.js', cwd: '/root/grofty-bot', autorestart: true, ... },
    { name: 'interlink-web', script: 'server.js', cwd: '/root/interlink-bot', autorestart: true, ... },

    // ONE-SHOT BOTS — autorestart=false + cron_restart
    { name: 'cade', script: 'bot.js', cwd: '/root/cade-bot', autorestart: false, cron_restart: '*/2 * * * *', ... },
    { name: 'orbition', script: 'bot.js', cwd: '/root/orbition-bot', autorestart: false, cron_restart: '*/5 * * * *', ... },
  ]
}
```

### Daemon vs One-Shot Classification

| Bot Type | Examples | PM2 Config | Restart Policy |
|----------|----------|------------|----------------|
| Daemon | GXT, InterLink, XREIGN, Gram, Cashback, Edel, Grofty | `autorestart: true` | Always restart on crash/exit |
| One-shot | CADE, Orbition | `autorestart: false` + `cron_restart` | Restart only on cron schedule |

### Systemd Integration

```bash
# PM2 runs as systemd service (survives Hermes gateway restart)
pm2 startup systemd -u root --hp /root
pm2 save --force

# Verify
systemctl status pm2-root
```

### 🔴 `pm2 list` KOSONG padahal daemon hidup — semua proses tumbang serentak

Gejala: seluruh log app berhenti di detik yang SAMA, `uptime` menunjukkan bukan reboot, dan `pm2 list` cuma menampilkan header + host metrics tanpa satu pun baris proses. Ini peristiwa tingkat-daemon, bukan "bot crash" — jangan mulai dari membaca kode bot.

```bash
grep -aE "process tree killed|SIGTERM|PM2 daemon" ~/.pm2/pm2.log | tail -10   # jejak pembunuhan
ls -l ~/.pm2/dump.pm2                                                          # daftar app masih tersimpan?
ps -eo pid,ppid,lstart,cmd | grep "PM2 .*God Daemon" | grep -v grep            # siapa induk daemon
```

Kalau induk daemon (`PPID`) = `/lib/systemd/systemd --user` (sesi systemd user tempat Hermes/gateway hidup), daemon PM2 lahir DI DALAM sesi Hermes: begitu sesi itu daur-ulang (kompaksi/rebuild context/mati), daemon kena SIGTERM dan **semua anaknya mati sekaligus**. Ciri pembeda dari app crash: kolom ↺ tetap 0 dan semua app berhenti pada detik yang sama.

Pemulihan (aman, bukan `pm2 kill`):

```bash
pm2 resurrect     # baca ~/.pm2/dump.pm2 -> semua app kembali dengan path/cwd aslinya
pm2 save          # kunci daftar supaya tahan mati berikutnya
pm2 list          # verifikasi online semua + pastikan log app kembali menulis
```

Penahan permanen: `pm2 startup systemd -u root --hp /root` membuat + meng-enable `pm2-root.service` (jalur system, di luar sesi Hermes) sehingga reboot maupun daur-ulang sesi Hermes tidak menumbangkannya lagi. Verifikasi `systemctl is-enabled pm2-root` = `enabled`. `systemctl is-active pm2-root` boleh tetap `inactive` selama daemon yang berjalan sekarang masih dipegang sesi user — daemon baru pindah ke unit itu pada start/reboot berikutnya, jadi jangan panik dan jangan `pm2 kill` untuk "memindahkan"-nya.

### Log Rotation

```bash
pm2 install pm2-logrotate
pm2 set pm2-logrotate:max_size 10M
pm2 set pm2-logrotate:retain 7
pm2 set pm2-logrotate:compress true
```

