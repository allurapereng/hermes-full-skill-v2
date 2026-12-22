## "Terhubung" di dashboard ≠ VPN sehat (ping 10.128.0.3 100% loss)

Agen yang melapor "Terhubung/baru saja" hanya membuktikan **agent punya internet**, bukan bahwa jalur VPN ke
BGN Pusat bekerja. Kalau `ping -c 4 10.128.0.3` balas **100% packet loss**, segmen VPN BELUM hijau —
jangan lanjut ke Tahap 5 seolah-olah aman.

Tiga sebab yang paling sering, urut dari yang paling gampang dibetulkan:

1. **Klien belum menerima rute (accept-routes).** Bila BGN Pusat adalah *subnet router*, klien harus
   menerima rute; interface `tailscale0` bisa tetap naik walau rutenya tidak dipakai. Betulkan tanpa
   mengganggu setelan lain:
   ```bash
   sudo tailscale set --accept-routes
   tailscale debug prefs | grep -i route
   ip route get 10.128.0.3          # harus lewat tailscale0, bukan gateway lokal
   ```
2. **Kunci node expired / node offline di tailnet** — cek `tailscale status` PENUH (jangan dipotong `head`)
   dan `journalctl -u tailscaled | grep -iE "expire|denied"`. Perpanjangan = BGN.
3. **Jalur DERP/UDP diblokir ISP** — `tailscale netcheck` (lihat apakah DERP terpakai / UDP 41641 diblok).

Uji pemisah yang menentukan:
```bash
tailscale ping 10.128.0.3     # lewat jalur tailnet
ping -c 4 10.128.0.3          # lewat rute IP biasa
```
`tailscale ping` jalan tetapi `ping` gagal → masalah **rute** (poin 1). Dua-duanya gagal → masalah
node/enrollment (poin 2) ⇒ eskalasi BGN dengan status penuh + hasil keduanya.

