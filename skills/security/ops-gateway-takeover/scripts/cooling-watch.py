#!/usr/bin/env python3
"""cooling-watch.py — jalankan perintah hanya setelah SEMUA allowlist lewat cooling.

Dipakai bersama timer (mis. systemd-run --on-calendar='*:0/10'): tiap siklus baca state +
coolingOffUntil setiap entry; kalau semuanya `active` atau jamnya lewat, eksekusi perintah lanjut
(PATCH allowlist_id + approval). Jangan pakai jam tetap: setiap jawaban screening
me-restart cooling sehingga jadwal statis jatuh terlalu awal.

Pakai: cooling-watch.py --host HOST --token-env-file F --ids al_1,al_2 --cmd 'bash lanjut.sh'
"""
import argparse
import datetime as dt
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request


def ambil(host, token, path):
    r = urllib.request.Request(f'{host}{path}', headers={
        'X-Service-Token': token, 'User-Agent': 'curl/8.5.0'})
    try:
        return 200, json.load(urllib.request.urlopen(r, timeout=15))
    except urllib.error.HTTPError as e:
        return e.code, {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', required=True)
    ap.add_argument('--token-env-file', required=True)
    ap.add_argument('--ids', required=True, help='daftar al_xxx dipisah koma')
    ap.add_argument('--cmd', required=True)
    ap.add_argument('--log', default='/tmp/cooling-watch.log')
    a = ap.parse_args()
    token = open(a.token_env_file).read().strip()

    siap = True
    for al in a.ids.split(','):
        k, d = ambil(a.host, token, f'/internal/v2/withdrawals/address-allowlist/{al.strip()}')
        p = d.get('payload') or {}
        state, co = p.get('state'), p.get('coolingOffUntil')
        line = f"{time.strftime('%FT%TZ')} {al} {state} {co}"
        open(a.log, 'a').write(line + '\n')
        if state != 'active':
            if state == 'cooling_off' and co:
                sampai = dt.datetime.fromisoformat(co.replace('Z', '+00:00'))
                if dt.datetime.now(dt.timezone.utc) < sampai:
                    siap = False
            else:
                siap = False
    if siap:
        open(a.log, 'a').write(f"{time.strftime('%FT%TZ')} SEMUA SIAP -> {a.cmd}\n")
        sys.exit(subprocess.call(a.cmd, shell=True))


if __name__ == '__main__':
    main()
