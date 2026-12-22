# Validasi pool config OpenVPN sebelum dipakai

Berlaku untuk config dari mirror publik, arsip Wayback, atau unduhan lama: berkasnya bisa "lengkap"
tapi sudah mati. Empat gerbang di bawah dijalankan SEBELUM `pool/` diisi dan sebelum melaporkan apa pun.

## 1. Gerbang berkas (murah, lokal)

```bash
f=pool/kandidat.ovpn
grep -q '<ca>' "$f" && grep -q '<cert>' "$f" && grep -q '<key>' "$f" && grep -qE '^remote ' "$f" \
  || echo "BUANG: tidak lengkap"
```

## 2. Gerbang sertifikat (kedaluwarsa & algoritma lemah)

```bash
python3 - "$f" <<'PY'
import re,sys
t=open(sys.argv[1],errors="replace").read()
m=re.search(r'<ca>(.*?)</ca>',t,re.S)
open('/tmp/ca.pem','w').write(m.group(1).strip()+"\n")
PY
openssl x509 -in /tmp/ca.pem -noout -subject -dates | sed 's/^/  /'
```

- `Not After` sudah lewat ⇒ **buang** (config mati).
- `sha1WithRSAEncryption` + OpenSSL 3 ⇒ proses gagal dengan
  `OpenSSL: error:0A00018E:SSL routines::ca md too weak` → `Cannot load inline certificate file`.
  Tambalan: `--tls-cipher DEFAULT:@SECLEVEL=0` pada perintah openvpn (bukan mengedit config pool).

## 3. Gerbang endpoint (hostname atau IP)

Hostname ⇒ cek lewat DoH (hindari resolver lokal yang menyesatkan):

```bash
curl -s -H 'Accept: application/dns-json' \
  'https://cloudflare-dns.com/dns-query?name=<host>&type=A' | head -c 300
# status=0 ada A; status=3 NXDOMAIN; status=2 SERVFAIL (zona rusak)
```

IP ⇒ uji TCP **dan** UDP (tanpa keduanya, "senyap" tidak bisa dibedakan dari blokir port):

```bash
python3 - <<'PY'
import socket,re,glob
for f in sorted(glob.glob('/opt/hma/pool/*.ovpn'))[:6]:
    for ip,port in re.findall(r'^remote\s+(\S+)\s+(\d+)',open(f,errors='replace').read(),re.M)[:1]:
        s=socket.socket(); s.settimeout(4)
        try: s.connect((ip,int(port))); tcp='TCP buka'
        except Exception as e: tcp=f'TCP {type(e).__name__}'
        s.close()
        u=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); u.settimeout(3)
        try: u.sendto(b'\x00'*8,(ip,int(port))); d,_=u.recvfrom(128); udp=f'UDP BALAS {len(d)}B'
        except socket.timeout: udp='UDP senyap'
        except Exception as e: udp=f'UDP {type(e).__name__}'
        u.close(); print(f'  {ip}:{port} {tcp} · {udp}')
PY
```

Semua remote senyap ⇒ pool mati seluruhnya: **laporkan sebagai endpoint pensiun**, bukan sebagai
"kredensial salah" — dua sebab itu memberi gejala yang sama.

## 4. Gerbang akun (`hma-ctl selftest`)

```bash
hma-ctl selftest   # OK  -> cetak LOGIN OK (akun + config sah)
                   # GAGAL-LOGIN -> AUTH_FAILED (kredensial/kode)
                   # lain -> tampilkan 8 baris log terakhir, jangan menebak
```

## Urutan yang benar saat menyusun pool

1. Ambil kandidat (mirror/arsip/unduhan pemilik) → gerbang 1 → gerbang 2 → gerbang 3.
2. Hanya yang lolos masuk `pool/` (`chmod 600`), lalu `ln -sfn <satu config> active.ovpn`.
3. Gerbang 4 (`selftest`) sebelum `hma-ctl up`.
4. Kalau seluruh pool mati: hentikan, catat bukti (perintah + keluaran), dan sebutkan sumber config baru
   yang dibutuhkan (member area pemilik / config dari aplikasi resmi) — jangan mengulang percobaan buta.
