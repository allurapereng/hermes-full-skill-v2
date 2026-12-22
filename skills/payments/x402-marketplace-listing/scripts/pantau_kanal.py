#!/usr/bin/env python3
"""Pantau status listing lintas kanal x402 — baca-balik, bukan asumsi.

Contoh:
  pantau_kanal.py --domain data-bot.my.id --payto 0x... --post-id 01MA...
  pantau_kanal.py --domain data-bot.my.id --agentpay-code-file /root/.secrets/agentpaystore.env \
                  --wallet-key /root/.secrets/tm-wallet.key --notify

Keluaran: JSON status + state file; notifikasi Telegram hanya bila status berubah.
Kanal yang tidak dikonfigurasi dilewati (bukan dianggap gagal).
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {'User-Agent': 'x402-buyer/1.0'}


def get(url, headers=None, timeout=25):
    h = dict(UA)
    if headers:
        h.update(headers)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
            return r.status, r.read(500000).decode('utf8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read(4000).decode('utf8', 'replace')
    except Exception as e:
        return 0, str(e)[:100]


def post(url, body, headers=None, timeout=30):
    h = dict(UA)
    h['Content-Type'] = 'application/json'
    if headers:
        h.update(headers)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), h), timeout=timeout) as r:
            return r.status, r.read(300000).decode('utf8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read(3000).decode('utf8', 'replace')
    except Exception as e:
        return 0, str(e)[:100]


def kode_agentpay(path):
    if not path or not os.path.exists(path):
        return ''
    for ln in open(path):
        if 'ACCESS_CODE' in ln or 'KODE' in ln.upper():
            return ln.split('=', 1)[-1].strip()
    return ''


def cek_agentpay(path):
    kode = kode_agentpay(path)
    if not kode:
        return {'dilewati': True}
    k, b = get('https://agentpaystore.com/api/directory/me', {'X-Access-Code': kode})
    if k != 200:
        return {'ok': False, 'http': k}
    d = json.loads(b)
    return {'ok': True, 'listing_count': d['owner']['listing_count'],
            'status': [x.get('status') for x in d.get('listings') or []]}


def cek_x402apis(domain):
    k, b = get('https://x402apis.com/browse?q=' + urllib.parse.quote(domain))
    if k != 200:
        return {'ok': False, 'http': k}
    slug = sorted(set(re.findall(re.escape(domain) + r'(?:/x402)?/([a-z0-9_-]+)\.php', b)))
    return {'ok': True, 'terlihat': len(slug), 'slug': slug[:40],
            'catatan': 'hasil crawl + kiriman; bukti kirim = teks Listed saat submit'}


def cek_minia2a(wallet_key):
    if not wallet_key or not os.path.exists(wallet_key):
        return {'dilewati': True}
    from eth_account import Account
    from eth_account.messages import encode_defunct
    pk = open(wallet_key).read().strip()
    akun = Account.from_key(pk)
    sig = Account.sign_message(encode_defunct(text='minia2a my-services: ' + akun.address), private_key=pk).signature.hex()
    k, b = post('https://minia2a.uk/api/v1/my-services', {'wallet': akun.address, 'signature': sig})
    if k != 200:
        return {'ok': False, 'http': k, 'isi': b[:120]}
    d = json.loads(b)
    svc = d.get('services') or d.get('items') or []
    return {'ok': True, 'jumlah': len(svc), 'aktif': sum(1 for x in svc if x.get('active')),
            'catatan': 'active:false = menunggu review'}


def cek_402post(post_id):
    if not post_id:
        return {'dilewati': True}
    k, b = get('https://402post.com/p/%s.json' % post_id)
    if k != 200:
        return {'ok': False, 'http': k}
    d = json.loads(b)
    return {'ok': True, 'status': d.get('status'), 'expires': d.get('expires_at')}


def cek_hive(url):
    if not url:
        return {'dilewati': True}
    k, b = post('https://hive402.scriptmasterlabs.com/api/public/list', {'url': url, 'method': 'GET'})
    try:
        d = json.loads(b)
    except Exception:
        d = {}
    return {'ok': k in (200, 201) and bool(d.get('ok')), 'http': k, 'verified': d.get('verified')}


def kirim(tokfile, teks):
    tok = ''
    if tokfile and os.path.exists(tokfile):
        for ln in open(tokfile):
            if 'TELEGRAM_BOT_TOKEN' in ln:
                tok = ln.split('=', 1)[-1].split()[-1].strip().strip('"').strip("'")
    if not tok:
        return False
    data = urllib.parse.urlencode({'chat_id': os.environ.get('CHAT_ID', '1413126031'), 'text': teks,
                                   'parse_mode': 'HTML', 'disable_web_page_preview': 'true'}).encode()
    try:
        with urllib.request.urlopen('https://api.telegram.org/bot%s/sendMessage' % tok, data, timeout=20) as r:
            return json.loads(r.read()).get('ok')
    except Exception:
        return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--domain', default='data-bot.my.id')
    p.add_argument('--payto', default='')
    p.add_argument('--agentpay-code-file', default='/root/.secrets/agentpaystore.env')
    p.add_argument('--wallet-key', default='/root/.secrets/tm-wallet.key')
    p.add_argument('--post-id', default=os.environ.get('X402_POST_ID', ''))
    p.add_argument('--hive-url', default='')
    p.add_argument('--state', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pantau-keadaan.json'))
    p.add_argument('--notify', action='store_true')
    p.add_argument('--telegram-token-file', default='/root/.hermes/.env')
    a = p.parse_args()
    h = {'agentpaystore': cek_agentpay(a.agentpay_code_file), 'x402apis': cek_x402apis(a.domain),
         'minia2a': cek_minia2a(a.wallet_key), '402post': cek_402post(a.post_id),
         'hive402': cek_hive(a.hive_url), 'ts': time.strftime('%FT%TZ', time.gmtime())}
    inti = json.dumps({k: v for k, v in h.items() if k != 'ts'}, sort_keys=True)
    lama = None
    if os.path.exists(a.state):
        try:
            lama = json.dumps({k: v for k, v in json.load(open(a.state)).items() if k != 'ts'}, sort_keys=True)
        except Exception:
            lama = None
    json.dump(h, open(a.state, 'w'), indent=1)
    print(json.dumps(h, indent=1))
    if a.notify and lama is not None and inti != lama:
        print('notif:', kirim(a.telegram_token_file, '<b>Status kanal berubah</b>\n' + inti[:900]))


if __name__ == '__main__':
    main()
