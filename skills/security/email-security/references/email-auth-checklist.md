# Checklist Autentikasi Email

- [ ] Record SPF ada dan berakhir `-all`/`~all`; jumlah lookup <= 10
- [ ] Selector DKIM valid (kunci tidak kedaluwarsa, >= 1024 bit)
- [ ] DMARC: `p=` (none/quarantine/reject), `sp=`, `rua=`, `pct=`
- [ ] Alignment relaxed/strict sesuai kebijakan
- [ ] `_dmarc` berupa TXT (bukan CNAME)
- [ ] Spoofing display name dan Reply-To diperiksa
- [ ] Gateway keluar dan relay (mailing list, forwarder) diketahui
- [ ] Header `Authentication-Results` berasal dari authserv-id tepercaya
