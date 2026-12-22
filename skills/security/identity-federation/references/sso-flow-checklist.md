# Checklist Alur SSO

- [ ] `redirect_uri` cocok persis dengan yang terdaftar
- [ ] `state` terikat sesi; `nonce` ada dan divalidasi
- [ ] PKCE (`S256`) untuk public client
- [ ] Algoritma tanda tangan dan manajemen kunci (rotasi, `kid`)
- [ ] Validasi `aud`/`iss`/`exp` dan `azp`
- [ ] Assertion SAML: signature menutup elemen yang benar-benar dibaca SP
- [ ] Logout mencabut sesi dan refresh token
- [ ] Account linking: verifikasi kepemilikan email
- [ ] IdP-initiated: `RelayState` tidak menjadi open redirect
