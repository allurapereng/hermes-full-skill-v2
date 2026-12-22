# Meneruskan browser ke SOCKS5 ber-auth (proxy residensial)

## GEJALA
Proxy SOCKS5 ber-username/password diberikan untuk menembus blokir geo/ASN, lalu browser gagal:

    Browser does not support socks5 proxy authentication      (Firefox/Camoufox)
    NS_ERROR_CONNECTION_REFUSED                               (kalau proxy dict diberi server+username)

curl dengan proxy yang sama BERHASIL → jadi proxy sehat, yang tidak sanggup adalah browsernya.

## OBAT: relay gost lokal tanpa auth

    mkdir -p /root/gost && cd /root/gost
    curl -sSL -o g.tgz https://github.com/go-gost/gost/releases/download/v3.0.0/gost_3.0.0_linux_amd64.tar.gz
    tar xzf g.tgz
    (setsid /root/gost/gost -L socks5://127.0.0.1:1080 \
        -F "socks5://USER:PASS@HOST:PORT" >/root/gost/gost.log 2>&1 &)
    curl -s --max-time 20 --socks5-hostname 127.0.0.1:1080 https://ipinfo.io/json

Browser lalu diarahkan ke relay TANPA auth:

    with Camoufox(headless=True, geoip=False, i_know_what_im_doing=True,
                  proxy={"server": "socks5://127.0.0.1:1080"}) as b:
        ...

`setsid` + redirect wajib: tanpa itu gost mati begitu shell pemanggil selesai, dan browser memberi
NS_ERROR_CONNECTION_REFUSED seolah proxy hulu yang salah.

## VERIFIKASI SEBELUM MENYALAHKAN SKRIP

1. `curl --socks5-hostname HOST:PORT -U USER:PASS https://ipinfo.io/ip` → dapat IP? proxy hidup.
2. IP itu residensial (org/ASN seperti Verizon/FiOS/Comcast) atau datacenter (ASN cloud)?
   Target yang memblokir "IP datacenter" (mis. Meta/Muse) hanya lolos dengan yang residensial.
3. `tail /root/gost/gost.log` → `connector socks5 error` / `route(retry=0) EOF` = hulu menolak koneksi
   (kredensial kedaluwarsa atau IP kita diblokir penyedia), bukan kesalahan relay.

## BATAS

- Proxy residensial berbayar biasanya time/session-based: bisa hidup pagi dan mati sejam kemudian.
  Jangan simpulkan "skrip rusak" — uji hulu dulu, lalu minta kredensial baru.
- Jangan pakai proxy publik gratis untuk mendaftar akun: cepat diblokir dan tidak aman.
- Tor tetap datacenter; untuk target yang memblokir kelas IP, Tor hanya mengubah bentuk penolakan.
