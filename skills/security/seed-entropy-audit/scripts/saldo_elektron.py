#!/usr/bin/env python3
"""saldo_elektron.py — cek saldo BTC massal lewat batch Electrum publik.

  python3 saldo_elektron.py panen              # panen + uji server -> servers.txt
  printf 'addr1\naddr2\n' | python3 saldo_elektron.py cek

Masukan cek: satu alamat P2PKH per baris (stdin). Keluaran: addr<TAB>sat untuk yang > 0.
Hanya P2PKH (script 76a914<h160>88ac); P2PK/genesis akan tampak 0.
"""
import concurrent.futures as cf
import hashlib
import json
import os
import queue
import random
import socket
import ssl
import sys
import threading
import time
import urllib.request

SERVER = os.environ.get("ELEK_SERVER", "/tmp/electrum-servers.txt")
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
PANEN = "https://1209k.com/bitcoin-eye/ele.php?chain=btc"
KANARI = "12ib7dApVFvg82TXKycWBNpN8kFyiAN1dr"


def b58dec(s):
    try:
        import base58
        return base58.b58decode(s).rjust(25, b"\x00")
    except ImportError:
        n = 0
        for c in s:
            n = n * 58 + B58.index(c)
        return n.to_bytes((n.bit_length() + 7) // 8, "big").rjust(25, b"\x00")


def sh(addr):
    return hashlib.sha256(b"\x76\xa9\x14" + b58dec(addr)[1:21] + b"\x88\xac").digest()[::-1].hex()


def sambung(host, port, proto):
    s = socket.create_connection((host, port), 8)
    return ssl.create_default_context().wrap_socket(s, server_hostname=host) if proto == "ssl" else s


def uji(item):
    host, port, proto = item
    t = time.time()
    try:
        s = sambung(host, port, proto)
        s.sendall(('{"id":1,"method":"blockchain.scripthash.get_balance","params":["%s"]}\n' % sh(KANARI)).encode())
        d = json.loads(s.recv(4096).split(b"\n")[0])
        s.close()
        return (host, port, proto, round(time.time() - t, 3)) if "result" in d else None
    except Exception:
        return None


def panen():
    import re
    html = urllib.request.urlopen(PANEN, timeout=25).read().decode()
    kand = []
    for tr in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        td = re.findall(r"<td>(.*?)</td>", tr)
        if len(td) >= 11 and td[10] == "OK" and td[2] in ("tcp", "ssl") and not td[0].endswith(".onion"):
            kand.append((td[0], int(td[1]), td[2]))
    hasil = []
    with cf.ThreadPoolExecutor(40) as ex:
        for h in ex.map(uji, kand):
            if h:
                hasil.append(h)
    hasil.sort(key=lambda x: x[3])
    with open(SERVER, "w") as f:
        for h, p, pr, lat in hasil:
            f.write(f"{h}\t{p}\t{pr}\t{lat}\n")
    print(f"hidup {len(hasil)} -> {SERVER}")


def cek():
    server = [l.rstrip("\n").split("\t") for l in open(SERVER)][:8]
    baris = [x.strip() for x in sys.stdin if x.strip()]
    q = queue.Queue()
    for a in baris:
        q.put(a)
    kunci = threading.Lock()

    def kerja():
        while True:
            try:
                isi = [q.get_nowait()]
            except queue.Empty:
                return
            while len(isi) < 200:
                try:
                    isi.append(q.get_nowait())
                except queue.Empty:
                    break
            for _ in range(6):
                host, port, proto, _ = random.choice(server)
                try:
                    s = sambung(host, port, proto)
                    req = '\n'.join('{"id":%d,"method":"blockchain.scripthash.get_balance","params":["%s"]}' % (i, sh(a)) for i, a in enumerate(isi))
                    s.sendall((req + "\n").encode())
                    buf = b""
                    s.settimeout(8)
                    while buf.count(b"\n") < len(isi):
                        try:
                            d = s.recv(1 << 18)
                        except socket.timeout:
                            break
                        if not d:
                            break
                        buf += d
                    s.close()
                    for b in buf.split(b"\n"):
                        if b:
                            r = json.loads(b)
                            h = r.get("result") or {}
                            sat = h.get("confirmed", 0) + h.get("unconfirmed", 0)
                            if sat > 0:
                                with kunci:
                                    print(f"{isi[r['id']]}\t{sat}", flush=True)
                    break
                except Exception:
                    time.sleep(1)

    ts = [threading.Thread(target=kerja, daemon=True) for _ in range(20)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()


if __name__ == "__main__":
    {"panen": panen, "cek": cek}[sys.argv[1]]()
