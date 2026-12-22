#!/usr/bin/env python3
"""Skor risiko takeover dependensi npm dari fakta publik (0-100, makin tinggi makin rawan)."""
import json, sys, datetime
import requests

UA = {'User-Agent': 'dep-triage/1.0'}
now = datetime.datetime.now(datetime.timezone.utc)

def get(u, t=25):
    r = requests.get(u, headers=UA, timeout=t)
    return r.status_code, (r.json() if r.headers.get('content-type', '').startswith('application/json') else r.text)

def nilai(pkg):
    skor, alasan = 0, []
    st, d = get(f'https://registry.npmjs.org/{pkg}')
    if st != 200:
        return None, ['paket tidak ada di registry']
    m = d.get('maintainers') or []
    if len(m) <= 1:
        skor += 25; alasan.append(f'maintainer {len(m)} (satu titik kegagalan)')
    w = d.get('time', {}).get('modified')
    if w:
        umur = (now - datetime.datetime.fromisoformat(w.replace('Z', '+00:00'))).days
        if umur > 730:
            skor += 20; alasan.append(f'tak diperbarui {umur} hari')
        elif umur > 365:
            skor += 10; alasan.append(f'tak diperbarui {umur} hari')
    repo = ((d.get('repository') or {}).get('url') or '')
    if not repo:
        skor += 15; alasan.append('tanpa URL repo')
    else:
        slug = repo.replace('git+', '').replace('.git', '').split('github.com/')[-1].strip('/')
        st2, rd = get(f'https://api.github.com/repos/{slug}')
        if st2 == 200:
            if rd.get('archived'):
                skor += 15; alasan.append('repo diarsipkan')
            sec = get(f'https://api.github.com/repos/{slug}/contents/.github/SECURITY.md')[0] == 200 \
                or get(f'https://api.github.com/repos/{slug}/contents/SECURITY.md')[0] == 200
            if not sec:
                skor += 10; alasan.append('tanpa SECURITY.md')
        else:
            skor += 15; alasan.append(f'repo tidak terbaca ({st2})')
    st3, dl = get(f'https://api.npmjs.org/downloads/point/last-week/{pkg}')
    if st3 == 200 and (dl.get('downloads') or 0) < 5000:
        skor += 10; alasan.append(f"unduhan mingguan rendah ({dl.get('downloads')})")
    if not d.get('dist-tags', {}).get('latest'):
        skor += 5; alasan.append('tanpa tag rilis')
    return min(skor, 100), alasan

def banding(s):
    if s is None: return 'TIDAK-ADA'
    return 'TINGGI' if s >= 60 else 'SEDANG' if s >= 30 else 'RENDAH'

hasil = []
for p in sys.argv[1:]:
    s, a = nilai(p)
    hasil.append({'paket': p, 'skor': s, 'banding': banding(s), 'alasan': a[:3]})
for r in sorted(hasil, key=lambda x: -(x['skor'] or -1)):
    print(json.dumps(r, ensure_ascii=False))
