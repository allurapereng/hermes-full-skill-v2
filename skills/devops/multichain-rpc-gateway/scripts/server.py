#!/usr/bin/env python3
"""rpc-pintu: satu pintu RPC semua rantai (EVM+Solana) dengan cache, single-flight, hulu keep-alive.

Jalankan: python3 server.py   (baca recon.json di direktori yang sama)
Rute    : POST /<rantai>  ·  GET /health /chains /stats
"""
import hashlib, http.client, json, os, ssl, threading, time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
BIND = ('127.0.0.1', int(os.environ.get('RPC_PORT', '8588')))
ALIAS = {'eth': 'ethereum', 'ethereum': 'ethereum', 'sol': 'solana', 'solana': 'solana', 'arb': 'arbitrum',
         'op': 'optimism', 'matic': 'polygon', 'bnb': 'bsc', 'avax': 'avalanche'}
TTL = {'eth_chainId': 86400, 'net_version': 86400, 'web3_clientVersion': 3600, 'eth_blockNumber': 0.8,
       'eth_getBalance': 1.5, 'eth_getCode': 5, 'eth_getStorageAt': 3, 'eth_call': 1.5, 'eth_estimateGas': 1.0,
       'eth_gasPrice': 1.0, 'eth_maxPriorityFeePerGas': 1.0, 'eth_getTransactionCount': 1.5,
       'eth_getTransactionByHash': 3, 'eth_getTransactionReceipt': 3, 'eth_getBlockByNumber': 0.8,
       'eth_getBlockByHash': 2, 'eth_getLogs': 2, 'eth_feeHistory': 2, 'getSlot': 0.8, 'getBlockHeight': 0.8,
       'getBalance': 1.5, 'getAccountInfo': 2, 'getTokenAccountBalance': 2, 'getSignatureStatuses': 0.5,
       'getLatestBlockhash': 0.8, 'getVersion': 86400, 'getHealth': 0.5}
TANPA_CACHE = {'eth_sendRawTransaction', 'sendTransaction', 'sendRawTransaction'}

stats = defaultdict(lambda: defaultdict(int))
stats_lock = threading.Lock()
cache, cache_lock = {}, threading.Lock()
inflight, inflight_lock = {}, threading.Lock()
hulu_mati, hulu_lock = {}, threading.Lock()
ctx = ssl.create_default_context()
MULAI = time.time()


class Hulu:
    def __init__(self, url):
        u = urlparse(url)
        self.url, self.host, self.port = url, u.hostname, u.port or 443
        self.path = u.path or '/'
        self.lock, self.conn, self.ms_median = threading.Lock(), None, None

    def panggil(self, badan):
        with self.lock:
            for percobaan in (1, 2):
                t = time.monotonic()
                try:
                    if self.conn is None:
                        self.conn = http.client.HTTPSConnection(self.host, self.port, timeout=8, context=ctx)
                    self.conn.request('POST', self.path, badan,
                                      {'Content-Type': 'application/json', 'User-Agent': 'rpc-pintu/1.0'})
                    r = self.conn.getresponse()
                    isi = r.read()
                    if r.status >= 400:
                        raise RuntimeError('HTTP %s' % r.status)
                    dt = (time.monotonic() - t) * 1000
                    self.ms_median = dt if self.ms_median is None else 0.7 * self.ms_median + 0.3 * dt
                    return isi
                except Exception:
                    try:
                        if self.conn:
                            self.conn.close()
                    except Exception:
                        pass
                    self.conn = None
                    if percobaan == 2:
                        raise


HULU = {}
if os.path.exists(os.path.join(HERE, 'recon.json')):
    for rantai, daftar in json.load(open(os.path.join(HERE, 'recon.json'))).items():
        HULU[rantai] = [Hulu(x['url']) for x in daftar]


def panggil_hulu(rantai, badan):
    daftar = HULU.get(rantai)
    if not daftar:
        raise RuntimeError('rantai tidak dikenal: %s' % rantai)
    galat, now = [], time.time()
    for h in daftar:
        with hulu_lock:
            if hulu_mati.get(h.url, 0) > now:
                continue
        try:
            return h.panggil(badan)
        except Exception as e:
            galat.append('%s:%s' % (h.host, str(e)[:40]))
            with hulu_lock:
                hulu_mati[h.url] = time.time() + 30
    raise RuntimeError('semua hulu gagal: ' + ' | '.join(galat))


def proses_satu(rantai, req):
    metode, params = req.get('method') or '', req.get('params') or []
    with stats_lock:
        stats[rantai]['minta'] += 1
    if metode not in TTL or metode in TANPA_CACHE:
        isi = panggil_hulu(rantai, json.dumps(req, separators=(',', ':')).encode())
        with stats_lock:
            stats[rantai]['hulu'] += 1
        return json.loads(isi)
    k = hashlib.sha256(json.dumps([rantai, metode, params], sort_keys=True).encode()).hexdigest()
    with cache_lock:
        e = cache.get(k)
        if e and e[0] > time.time():
            with stats_lock:
                stats[rantai]['cache'] += 1
            return e[1]
    with inflight_lock:
        ev = inflight.get(k)
        pemilik = ev is None
        if pemilik:
            ev = inflight[k] = threading.Event()
    if not pemilik:
        ev.wait(timeout=9)
        with cache_lock:
            e = cache.get(k)
        if e:
            return e[1]
    try:
        hasil = json.loads(panggil_hulu(rantai, json.dumps(req, separators=(',', ':')).encode()))
        with stats_lock:
            stats[rantai]['hulu'] += 1
        if 'result' in hasil and TTL.get(metode, 0) > 0:
            with cache_lock:
                cache[k] = (time.time() + TTL[metode], hasil)
        return hasil
    finally:
        with inflight_lock:
            ev = inflight.pop(k, None)
        if ev:
            ev.set()


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *a):
        pass

    def _kirim(self, kode, obj):
        isi = obj if isinstance(obj, bytes) else json.dumps(obj, separators=(',', ':')).encode()
        self.send_response(kode)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(isi)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(isi)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'content-type')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == '/health':
            return self._kirim(200, {'ok': True, 'rantai': sorted(HULU), 'uptime': int(time.time() - MULAI)})
        if u.path == '/chains':
            return self._kirim(200, {'rantai': {k: [h.url for h in v] for k, v in HULU.items()}})
        if u.path == '/stats':
            out = {k: dict(v) for k, v in stats.items()}
            for v in out.values():
                n = v.get('minta', 0) or 1
                v['cache_pct'] = round(100.0 * v.get('cache', 0) / n, 1)
            with cache_lock:
                out['_cache_entri'] = len(cache)
            return self._kirim(200, out)
        return self._kirim(404, {'error': 'rute tidak ada'})

    def do_POST(self):
        panjang = int(self.headers.get('Content-Length') or 0)
        badan = self.rfile.read(panjang) if panjang else b''
        u = urlparse(self.path)
        seg = u.path.strip('/').split('/')[0].lower() if u.path.strip('/') else ''
        rantai = ALIAS.get(seg) or ALIAS.get((parse_qs(u.query).get('chain') or ['base'])[0].lower())
        if not rantai:
            return self._kirim(400, {'error': 'rantai tidak dikenal'})
        try:
            req = json.loads(badan or b'{}')
        except Exception:
            return self._kirim(400, {'error': 'body bukan JSON'})
        try:
            hasil = [proses_satu(rantai, r) for r in req] if isinstance(req, list) else proses_satu(rantai, req)
            return self._kirim(200, hasil)
        except Exception as e:
            return self._kirim(502, {'jsonrpc': '2.0', 'id': req.get('id') if isinstance(req, dict) else None,
                                     'error': {'code': -32000, 'message': str(e)[:200]}})


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 512


if __name__ == '__main__':
    print('  rpc-pintu http://%s:%d · %s' % (BIND[0], BIND[1], ','.join(sorted(HULU))))
    Server(BIND, Handler).serve_forever()
