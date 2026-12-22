#!/usr/bin/env python3
"""Probe setiap host di atlas/DAFTAR.txt: status, judul, llms.txt, openapi, manifest x402, MCP."""
import concurrent.futures as cf
import json
import re
import urllib.request
import urllib.error

BASE = '/root/ladang-dana/x402-new/atlas'
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36',
      'Accept-Language': 'en-US,en;q=0.9'}
JALUR = ['/', '/llms.txt', '/openapi.json', '/.well-known/x402.json', '/.well-known/agent-card.json', '/mcp']


def ambil(url, timeout=8):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
            body = r.read(200000).decode('utf8', 'replace')
            return r.status, dict(r.headers), body
    except urllib.error.HTTPError as e:
        try:
            return e.code, dict(e.headers), e.read(20000).decode('utf8', 'replace')
        except Exception:
            return e.code, {}, ''
    except Exception:
        return 0, {}, ''


def judul(html):
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip()[:90] if m else ''


def satu(host):
    out = {'host': host, 'status': 0, 'title': '', 'llms': False, 'openapi': False,
           'x402': False, 'card': False, 'mcp': False, 'ct': ''}
    st, hd, body = ambil('https://' + host + '/')
    if st == 0:
        st, hd, body = ambil('http://' + host + '/')
    out['status'] = st
    out['title'] = judul(body)
    out['ct'] = (hd.get('content-type') or '')[:30]
    if st and st < 500:
        for j in ('llms.txt', 'openapi.json', '.well-known/x402.json', '.well-known/agent-card.json', 'mcp'):
            s2, h2, b2 = ambil('https://' + host + '/' + j, timeout=6)
            if s2 == 200 and len(b2) > 20 and '<html' not in b2[:300].lower():
                kunci = {'llms.txt': 'llms', 'openapi.json': 'openapi', '.well-known/x402.json': 'x402',
                         '.well-known/agent-card.json': 'card', 'mcp': 'mcp'}[j]
                out[kunci] = True
    return out


def main():
    host = []
    for ln in open(BASE + '/DAFTAR.txt'):
        ln = ln.strip()
        if not ln or ln[0].isupper() and ' ' in ln and '.' not in ln.split()[0]:
            continue
        if re.match(r'^[a-z0-9.-]+\.[a-z]{2,}(/.*)?$', ln):
            host.append(ln.split('/')[0])
    host = list(dict.fromkeys(host))
    print('host unik:', len(host))
    hasil = []
    with cf.ThreadPoolExecutor(24) as ex:
        for r in ex.map(satu, host):
            hasil.append(r)
    hasil.sort(key=lambda x: (0 if x['status'] == 200 else 1, x['host']))
    with open(BASE + '/PROBE.jsonl', 'w') as f:
        for r in hasil:
            f.write(json.dumps(r) + '\n')
    hidup = [r for r in hasil if r['status'] and r['status'] < 400]
    print('hidup <400:', len(hidup), '· 4xx:', sum(1 for r in hasil if 400 <= r['status'] < 500),
          '· mati/0:', sum(1 for r in hasil if r['status'] == 0), '· 5xx:', sum(1 for r in hasil if r['status'] >= 500))
    for k in ('llms', 'openapi', 'x402', 'card', 'mcp'):
        print('  punya %-8s %d' % (k, sum(1 for r in hasil if r[k])))
    print('\ncontoh hidup:')
    for r in hidup[:15]:
        print('  %-32s %s  %s' % (r['host'], r['status'], r['title'][:60]))


if __name__ == '__main__':
    main()
