# Lab soft-404 (dua wajah haluan)

Port 8891 = hard-404, ukuran body acak. Port 8893 = semua 200, penanda `soft ` di body.
Temuan yang benar hanya tiga di 8891 (`/admin`, `/backup.zip`, `/.git/config`) dan dua di 8893
(`/admin`, `/backup.zip`).

```bash
mkdir -p /root/.hermes/labs/ffuf-b && cd /root/.hermes/labs/ffuf-b
printf 'admin\nbackup.zip\n.git/config\nlogin\nrobots.txt\nsitemap.xml\napi\nserver-status\n.env\nphpinfo.php\n' > words.txt
python3 srv.py   &   # 8891 hard-404, 404 + panjang acak 80-900
python3 soft.py  &   # 8893 soft-404, 200 + penanda 'soft '
```

Cek hidup: `curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8891/admin` → 200,
`.../zzz` → 404. Pada 8893 semua path 200.

Matikan setelah bukti tercatat: `pkill -f 'labs/ffuf-b/srv.py'; pkill -f 'labs/ffuf-b/soft.py'`.

Catatan: `srv.py` memakai `random.randint(80,900)` supaya filter ukuran tunggal langsung terlihat rapuh.
