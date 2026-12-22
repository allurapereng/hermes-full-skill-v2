## Lolos reCAPTCHA v2-invisible juga (terbukti 2026-11-06, amlbot.com)
- Camoufox **memperoleh token reCAPTCHA v2-invisible yang VALID**: setelah submit form resmi,
  `document.querySelector('[name=g-recaptcha-response]').value` terisi (len ~2382) dan POST ke
  endpoint gated balas **200** (curl/headless dpt "Invalid reCAPTCHA"). Menembus target yang dulu
  "terkunci captcha".
- **Token single-use & terikat action**: pakai SEKALI; reuse → "Invalid reCAPTCHA". Uji endpoint
  gated lewat form halaman (bukan fetch manual dgn token curian).
- Pitfall wizard multi-langkah: reCAPTCHA invisible kadang tak mengeksekusi di bawah klik
  terprogram (textarea tetap kosong → tak ada request). Verifikasi `tokenlen>0` & resource-timing
  `/api/...` SEBELUM menyimpulkan submit berhasil.

