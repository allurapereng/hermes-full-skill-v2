#!/usr/bin/env python3
"""Ukur gateway: cache hit, miss, campuran, burst serentak, pembanding hulu langsung.
Jalankan setelah server.py hidup di 127.0.0.1:8588."""
import http.client, json, statistics, threading, time


def panggil(path, body):
    c = http.client.HTTPConnection('127.0.0.1', 8588, timeout=15)
    t = time.monotonic()
    c.request('POST', path, json.dumps(body), {'Content-Type': 'application/json'})
    c.getresponse().read()
    c.close()
    return (time.monotonic() - t) * 1000


def stat(nama, arr):
    arr = sorted(arr)
    print('  %-28s n=%-4d p50=%6.1f ms  p95=%6.1f ms' % (nama, len(arr), statistics.median(arr),
                                                          arr[int(len(arr) * 0.95) - 1]))


if __name__ == '__main__':
    blok = {'jsonrpc': '2.0', 'id': 1, 'method': 'eth_blockNumber', 'params': []}
    panggil('/base', blok)
    stat('base blockNumber (cache)', [panggil('/base', blok) for _ in range(300)])
    stat('base getBalance (hulu)', [panggil('/base', {'jsonrpc': '2.0', 'id': 1, 'method': 'eth_getBalance',
                                                     'params': ['0x%040x' % (0x1000 + i), 'latest']}) for i in range(120)])
    stat('solana getSlot', [panggil('/sol', {'jsonrpc': '2.0', 'id': 1, 'method': 'getSlot', 'params': []}) for _ in range(150)])
    kunci = {'jsonrpc': '2.0', 'id': 1, 'method': 'eth_getStorageAt',
             'params': ['0x' + '0' * 40, '0x0', 'latest']}
    hasil, err = [], []

    def kerja():
        try:
            hasil.append(panggil('/eth', kunci))
        except Exception as e:
            err.append(str(e)[:40])

    ts = [threading.Thread(target=kerja) for _ in range(200)]
    t0 = time.monotonic()
    [t.start() for t in ts]
    [t.join() for t in ts]
    print('  burst 200: sukses %d gagal %d total %.0f ms' % (len(hasil), len(err), (time.monotonic() - t0) * 1000))
    if hasil:
        stat('ethereum storage (serentak)', hasil)
