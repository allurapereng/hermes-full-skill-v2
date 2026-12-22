# Verifikasi — CVE-2025-23167

Tanggal uji: 2026-12-19 · Lab `~/.hermes/labs/smuggle23167` · Docker, loopback saja.

Versi terpasang (dibuktikan, bukan diasumsikan):
```
v20.11.1 llhttp 8.1.1   <- backend rentan :8886
v22.24.0 llhttp 9.5.0   <- backend kontrol :8887
```

## Kontrol ACL (front)
`GET /admin` langsung ke front `:8895` ditolak, jadi jalur normal memang tertutup:
```
GET /admin direct => 403
```

## Bukti utama — payload lewat front, backend rentan
Satu kiriman, dua status line, rahasia `/admin` keluar:
```
HTTP/1.1 200 OK
...
ADMIN /admin secret=FLAG{smuggled_23167}
--- status lines: 2 | FLAG present: True
```
Rangkaian lengkap: `evidence/pos-b.txt` (24 baris, dua blok respons utuh, `Connection: close` di blok kedua).

## Kontrol negatif — payload byte-identik, backend fixed (llhttp 9.5.0)
```
HTTP/1.1 400 Bad Request
Connection: close
--- status lines: 1 | FLAG present: False
```
Parser v9 menuntut `\r\n\r\n`, menolak `\rX`, sehingga tidak ada request kedua — bukti bahwa desync
memang berasal dari llhttp v8, bukan dari front atau dari `Connection: keep-alive`.

## Kestabilan
3 kiriman berurutan ke `:8895` → `status lines: 2 | FLAG present: True` tiga kali.

## Catatan
Front ketat (`nginx 1.31`, `haproxy 2.9`, `caddy`) semuanya membalas 400 untuk payload yang sama —
dicatat di `SKILL.md` bagian Jebakan sebagai syarat hop depan byte-forwarding.
