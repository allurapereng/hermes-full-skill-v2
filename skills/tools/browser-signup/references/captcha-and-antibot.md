# CAPTCHA & anti-bot — tangga tembus (gabungan browser-signup + captcha-blokir-bypass)

## Deteksi

`snapshot` mencetak `CHALLENGE terdeteksi …` bila judul/isi memuat:
"Just a moment", "Checking your browser", "Verify you are human", "Performing security verification",
"Attention Required", "Access denied", "unusual traffic".

## Tangga (berhenti di rung pertama yang tembus)

1. **bypass** — klik kotak Turnstile di iframe (`f2:` dst.) lalu tunggu judul berubah (≤25 dtk).
   Skrip `browse.py bypass` melakukan ini otomatis.
2. **bypass --auto** — bunuh browserd, hidupkan lagi dengan `HERMES_PROXY=1`
   (proxy utama `/root/.secrets/proxy-utama.txt` → IP keluar US 89.42.82.181, Patriot Broadband),
   buka ulang URL, coba Turnstile lagi.
3. **headful Xvfb** — `HERMES_HEADLESS=0 xvfb-run -a … browserd.py` lalu ulangi bypass.
4. **Camoufox** — dari skill `captcha-blokir-bypass`: headless+humanize menembus managed challenge
   yang Chrome headless gagal; rung proxy residensial (`egress-ctl use res|hma|pool`).
5. **pause** — captcha gambar / SMS OTP / 2FA perangkat: serahkan ke manusia, jangan klik submit ulang.

## Proxy utama (ingat selalu)

```
/root/.secrets/proxy-utama.txt   (0600)  isi: host:port:user:pass
uji: curl --socks5-hostname 'user:pass@host:port' https://api.ipify.org → 89.42.82.181
     curl … https://ipinfo.io/json → US, Ada/Oklahoma, AS402236 Patriot Broadband LLC
```
Dipakai sebagai `HERMES_PROXY=1` (browserd) atau `curl --socks5-hostname`. Jangan pernah
mencetak kredensialnya ke chat/log/argv.

## Pencegahan

- Profil persisten, satu tab, jangan paralel.
- Jeda manusia 150–550 ms antar aksi (sudah di `human()`).
- Jangan isi semua field <1 dtk; jangan klik ulang submit saat challenge terbuka.
- Jangan pakai UA/flag otomasi; browserd sudah memasang stealth init script.
