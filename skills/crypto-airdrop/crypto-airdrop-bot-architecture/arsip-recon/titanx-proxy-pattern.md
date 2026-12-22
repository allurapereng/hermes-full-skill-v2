# TitanX — Proxy Pattern & SSL Notes

## Masalah
Proxy HTTP biasa (non-tunnel) **GAGAL** untuk koneksi **HTTPS** ke `testnet-api.titanx.cc`.

## Error yang Muncul
```
write EPROTO 800857CEE27F0000:error:0A00010B:SSL routines:tls_validate_record_header:wrong version number
```
Ini terjadi karena proxy HTTP hanya bisa handle koneksi HTTP biasa. Saat axios/Node.js mencoba `https://` lewat proxy HTTP biasa, SSL handshake gagal karena proxy gak handle CONNECT tunnel.

## Solusi

### Opsi 1: Gunakan proxy HTTPS / SOCKS5
Proxy yang support **HTTPS CONNECT tunnel** atau **SOCKS5** akan jalan untuk koneksi HTTPS.

### Opsi 2: Fallback tanpa proxy untuk akun tertentu
Jika proxy gagal, fallback ke koneksi langsung (tanpa proxy). Contoh:
```js
function getProxyFor(idx) {
  const proxyUrl = PROXY_LIST[idx % PROXY_LIST.length];
  try {
    const agent = new HttpsProxyAgent(proxyUrl);
    // Test dl kalo perlu
    return agent;
  } catch {
    return null; // Fallback langsung
  }
}
```

### Opsi 3: Filter proxy yang support HTTPS
Sebelum dipake, test dulu proxy-nya dengan koneksi HTTPS singkat.

## Proxy Source Notes
- **Flashproxy.io** — proxy HTTP, **tidak support HTTPS CONNECT tunnel**
- Untuk bot yang butuh HTTPS API (kayak TitanX), cari proxy dengan label **HTTPS** atau **SOCKS5**
- Format proxy: `http://user:pass@host:port` — hanya protokol HTTP, koneksi target-nya HTTPS

## Catatan Khusus TitanX
Akun yang gagal pake proxy HTTP: session auth langsung error karena SSL.
Akun yang berhasil (23 dari 30): berhasil karena lewat koneksi langsung atau proxy yang support HTTPS.