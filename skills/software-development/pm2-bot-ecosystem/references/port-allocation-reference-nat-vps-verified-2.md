# Port Allocation Reference (NAT VPS — VERIFIED 2026-09-24 from pm2 list + ss)

## Port Allocation Reference (NAT VPS — VERIFIED 2026-09-24 from pm2 list + ss)

| App | Internal | External (Lubu) | Notes |
|-----|----------|-----------------|-------|
| InterLink-web | 3001 | 23291 | Express dashboard |
| Orbition-dash | 3003 | 20809 | Express dashboard |
| **pm2-office-room** | **3004** | **34243** | Isometric office dashboard — menggantikan Nuxaris (dihapus) |
| rialo-dash | 3005 | 21464 | Express dashboard |
| thor-dash | 3006 | 22307 | Express dashboard |
| — (free) | 3007 | 34753 | Unused |
| — (free) | 3008 | 25921 | Unused |
| — (free) | 3009 | 37119 | Unused |
| **9router** | **20127** | **38943** | Next.js standalone |

**Rule:** Internal port in code MUST match NAT panel internal port mapping. External URL = `http://103.190.0.122:<EXTERNAL_PORT>` (or `http://ip.lubu.biz.id:<EXTERNAL_PORT>`).

### Iptables Port Redirect (saat server perlu listen di port yang cocok dengan NAT)

Ketika NAT panel sudah mapping EXTERNAL→INTERNAL tapi kamu perlu server listen di internal port yang benar:

```bash
# Redirect TCP (wajib)
iptables -t nat -A PREROUTING -p tcp --dport 34243 -j REDIRECT --to-port 3004

# Simpan rules
iptables-save > /etc/iptables.up.rules

# Auto-restore setelah reboot
echo '#!/bin/bash\niptables-restore < /etc/iptables.up.rules' > /etc/network/if-pre-up.d/iptables
chmod +x /etc/network/if-pre-up.d/iptables
# Alternatif: tambah ke rc.local
sed -i '/^exit 0/i iptables-restore < /etc/iptables.up.rules' /etc/rc.local
```

Verifikasi: `ss -tlnp | grep 3004` → harus `LISTEN 0.0.0.0:3004`.

JANGAN lupa bind server ke `'0.0.0.0'` bukan `'127.0.0.1'`.

Detail setup PM2 Office Room + port migration: `references/pm2-office-room.md`.

