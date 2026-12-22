#!/usr/bin/env python3
"""tembus.py — tangga penembus blokir: langsung → jina → wayback → worker → proxy SOCKS → browser → tor.

Pakai:  /root/hermes3d/venv/bin/python tembus.py <url> [--json hasil.json] [--simpan out.html]
Verdict per tangga: OK / BLOK(challenge) / HTTP<kode> / MATI.
"""
import argparse
import json
import os
import random
import re
import socket
import ssl
import time
import urllib.error
import urllib.request

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
CHALLENGE = [b'just a moment', b'performing security verification', b'attention required',
             b'captcha', b'checking your browser', b'one moment, please', b'cf-challenge',
             b'enable javascript and cookies']
BLOK_KODE = {401, 403, 405, 429, 451, 503}
PROXY_LIST = '/root/ladang/proxy/socks-us-siap.txt'


def baca(url, timeout=25):
    r = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'})
    with urllib.request.urlopen(r, timeout=timeout) as x:
        return x.status, x.read(800_000), dict(x.headers)


def verdict(status, body):
    low = body[:20000].lower()
    if any(t in low for t in CHALLENGE) and len(body) < 60_000:
        return 'BLOK(challenge)'
    if status in BLOK_KODE:
        return 'HTTP%d' % status
    if status == 200 and len(body) > 500:
        return 'OK'
    return 'TIPIS'


def lewat_wayback(url):
    try:
        d = json.loads(baca('http://archive.org/wayback/available?url=' + urllib.parse.quote(url))[1])
        snap = (d.get('archived_snapshots') or {}).get('closest') or {}
        if not snap.get('url'):
            return None, b'', 'tidak ada arsip'
        return baca(snap['url'])
    except Exception as e:
        return None, b'', 'wayback: %s' % str(e)[:40]


def lewat_proxy(url):
    try:
        import socks
    except ImportError:
        return None, b'', 'PySocks tidak ada'
    if not os.path.exists(PROXY_LIST):
        return None, b'', 'daftar proxy tidak ada'
    calon = [l.strip() for l in open(PROXY_LIST) if l.strip() and not l.startswith('#')]
    random.shuffle(calon)
    batas = time.time() + 35
    for hostport in calon[:5]:
        if time.time() > batas:
            break
        host, _, port = hostport.partition(':')
        try:
            sock = socks.socksocket()
            sock.set_proxy(socks.SOCKS5, host, int(port))
            sock.settimeout(20)
            sock.connect((host.split('/')[0], 443)) if False else None
            ctx = ssl.create_default_context()
            host_url = re.sub(r'^https?://', '', url).split('/')[0]
            raw = socks.socksocket()
            raw.set_proxy(socks.SOCKS5, host, int(port))
            raw.settimeout(8)
            raw.connect((host_url, 443))
            tls = ctx.wrap_socket(raw, server_hostname=host_url)
            jalur = '/' + '/'.join(re.sub(r'^https?://', '', url).split('/')[1:])
            tls.sendall(('GET %s HTTP/1.1\r\nHost: %s\r\nUser-Agent: %s\r\nAccept-Language: en\r\nConnection: close\r\n\r\n'
                         % (jalur, host_url, UA)).encode())
            data = b''
            while True:
                potong = tls.recv(65536)
                if not potong:
                    break
                data += potong
            tls.close()
            kepala, _, isi = data.partition(b'\r\n\r\n')
            kode = int(kepala.split(b' ')[1])
            return kode, isi, 'proxy %s' % hostport
        except Exception as e:
            continue
    return None, b'', 'semua proxy gagal'


def lewat_browser(url):
    try:
        from camoufox.sync_api import Camoufox
    except Exception as e:
        return None, b'', 'camoufox tidak ada: %s' % str(e)[:40]
    try:
        with Camoufox(headless=True, humanize=True, i_know_what_im_doing=True) as b:
            p = b.new_page()
            p.goto(url, wait_until='domcontentloaded', timeout=60_000)
            for _ in range(6):
                time.sleep(2)
                jdl = p.title().lower()
                if 'just a moment' not in jdl and 'attention' not in jdl:
                    break
            isi = p.content().encode()
            return 200, isi, 'browser'
    except Exception as e:
        return None, b'', 'browser gagal: %s' % str(e)[:60]


def lewat_tor(url):
    for port in (9052, 9050):
        try:
            import socks
            render = urllib.request.build_opener(urllib.request.ProxyHandler(
                {'http': 'socks5h://127.0.0.1:%d' % port, 'https': 'socks5h://127.0.0.1:%d' % port}))
            r = urllib.request.Request(url, headers={'User-Agent': UA})
            with render.open(r, timeout=40) as x:
                return x.status, x.read(800_000), 'tor:%d' % port
        except Exception:
            continue
    return None, b'', 'tor mati'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('url')
    ap.add_argument('--json')
    ap.add_argument('--simpan')
    a = ap.parse_args()
    hasil = []
    isi_terbaik = b''
    for nama, fungsi in (
            ('langsung', lambda: baca(a.url)),
            ('jina', lambda: baca('https://r.jina.ai/' + a.url)),
            ('wayback', lambda: lewat_wayback(a.url)),
            ('worker', lambda: baca(json.load(open('/root/egress/relay.json'))['worker'] + '/?u=' + urllib.parse.quote(a.url))
             if os.path.exists('/root/egress/relay.json') else (None, b'', 'worker tidak ada')),
            ('proxy', lambda: lewat_proxy(a.url)),
            ('browser', lambda: lewat_browser(a.url)),
            ('tor', lambda: lewat_tor(a.url)),
    ):
        mulai = time.time()
        try:
            status, body, info = fungsi()
        except urllib.error.HTTPError as e:
            status, body, info = e.code, e.read(300_000), 'http error'
        except Exception as e:
            status, body, info = None, b'', str(e)[:70]
        if status is None:
            v = 'MATI'
            status = 0
        else:
            v = verdict(status, body)
        hasil.append({'tangga': nama, 'verdict': v, 'status': status, 'byte': len(body),
                      'detik': round(time.time() - mulai, 1), 'info': info})
        print('  %-9s %-16s %4s %8d B %5.1fs %s' % (nama, v, status or '-', len(body), time.time() - mulai, info))
        if v == 'OK' and len(body) > len(isi_terbaik):
            isi_terbaik = body
        if v == 'OK' and nama in ('langsung', 'browser', 'proxy'):
            break
    lulus = [h for h in hasil if h['verdict'] == 'OK']
    print('\n  LULUS lewat: %s' % (', '.join(h['tangga'] for h in lulus) or 'TIDAK ADA'))
    if a.json:
        open(a.json, 'w').write(json.dumps(hasil, indent=1))
    if a.simpan and isi_terbaik:
        open(a.simpan, 'wb').write(isi_terbaik)
    raise SystemExit(0 if lulus else 2)


if __name__ == '__main__':
    import urllib.parse
    main()
