#!/usr/bin/env python3
"""Jalankan T1..T35 terhadap gateway QA (mock upstream, tanpa credit)."""
import json, os, sqlite3, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import httpx

BASE = os.getenv("QA_BASE", "http://127.0.0.1:8788")
TOK = os.getenv("QA_TOKEN", "")
UPV = os.getenv("QA_UP_VENICE", "http://127.0.0.1:9911")
UPR = os.getenv("QA_UP_RIVER", "http://127.0.0.1:9912")
DB = os.getenv("QA_DB", "/root/.hermes/gateway.qa/qa.db")
MEDIA = os.getenv("QA_MEDIA", "/root/.hermes/gateway.qa/qa-media")
TESTS = []


def c(method="GET", path="/stats", auth=True, body=None, headers=None):
    h = dict(headers or {})
    if auth: h["Authorization"] = "Bearer " + TOK
    return httpx.request(method, BASE + path, headers=h, json=body, timeout=60)


def calls(base): return httpx.get(base + "/_calls", timeout=10).json()["n"]


def reset():
    c("POST", "/purge"); httpx.post(UPV + "/_reset"); httpx.post(UPR + "/_reset")


def q(sql):
    con = sqlite3.connect(DB)
    try: return con.execute(sql).fetchall()
    finally: con.close()


def chat(msg, **kw):
    b = {"model": "venice-uncensored-1-2", "messages": [{"role": "user", "content": msg}], "temperature": 0}
    b.update(kw); return c("POST", "/v1/chat/completions", body=b)


def test(fn): TESTS.append(fn)


@test
def t1(): assert httpx.get(BASE + "/stats").status_code == 401
@test
def t2(): assert c().status_code == 200
@test
def t3():
    reset(); r = c("POST", "/v1/chat/completions", body={"model": "river/deepseek-ai/X", "messages": [{"role": "user", "content": "r"}]})
    assert r.status_code == 200 and httpx.get(UPR + "/_calls").json()["last_model"] == "deepseek-ai/X" and calls(UPV) == 0
@test
def t4():
    reset(); r = c("POST", "/river/v1/chat/completions", body={"model": "m", "messages": [{"role": "user", "content": "p"}]})
    assert r.status_code == 200 and calls(UPR) == 1 and calls(UPV) == 0
@test
def t5():
    reset(); r = c("POST", "/foo/v1/chat/completions", body={"model": "m", "messages": []})
    assert r.status_code == 500 and "provider" in r.text.lower()
@test
def t6():
    reset(); chat("cache-unik"); r = chat("cache-unik")
    assert r.headers.get("x-gateway") == "hit" and calls(UPV) == 1
@test
def t7():
    reset(); chat("hello    world"); assert chat("hello world").headers.get("x-gateway") == "hit"
@test
def t8():
    reset(); chat("maxtok", max_tokens=10); assert chat("maxtok", max_tokens=20).headers.get("x-gateway") == "miss"
@test
def t9():
    reset(); chat("ttl", temperature=0.9)
    row = q("SELECT exp,ts FROM c ORDER BY ts DESC LIMIT 1")[0]; assert row[0] - row[1] <= 300
@test
def t10():
    reset(); chat("waktu 2026-12-18T02:00:00")
    row = q("SELECT exp,ts FROM c ORDER BY ts DESC LIMIT 1")[0]
    assert row[0] - row[1] <= 300
@test
def t11():
    reset(); chat("bust"); n0 = len(q("SELECT k FROM c"))
    b = {"model": "m", "messages": [{"role": "user", "content": "bust"}], "temperature": 0}
    assert c("POST", "/v1/chat/completions", headers={"x-cache-bust": "1"}, body=b).headers.get("x-gateway") == "miss"
    assert c("POST", "/v1/chat/completions", headers={"x-cache-bust": "1"}, body=b).headers.get("x-gateway") == "miss"
    assert len(q("SELECT k FROM c")) == n0
@test
def t12():
    reset(); chat("refresh")
    b = {"model": "m", "messages": [{"role": "user", "content": "refresh"}], "temperature": 0}
    assert c("POST", "/v1/chat/completions", headers={"x-cache-mode": "refresh"}, body=b).headers.get("x-gateway") == "miss"
    assert q("SELECT hit FROM c")[0][0] == 0 and chat("refresh").headers.get("x-gateway") == "hit"
@test
def t13():
    reset(); httpx.get(UPV + "/_mode?status=402"); r = chat("galat-402")
    assert r.status_code == 402 and not q("SELECT k FROM c")
@test
def t14():
    reset(); httpx.get(UPV + "/_mode?status=500")
    assert chat("e500").status_code == chat("e500").status_code == 500 and calls(UPV) == 2
@test
def t15():
    r = httpx.post(BASE + "/v1/chat/completions", headers={"Authorization": "Bearer " + TOK}, content=b"{rusak")
    assert r.status_code == 400
@test
def t16():
    reset(); b = {"model": "m", "stream": True, "messages": [{"role": "user", "content": "sse"}], "temperature": 0}
    r1 = c("POST", "/v1/chat/completions", body=b); r2 = c("POST", "/v1/chat/completions", body=b)
    assert r1.content == r2.content and r2.headers.get("x-gateway") == "hit" and calls(UPV) == 1
@test
def t17():
    reset(); b = {"model": "m", "messages": [{"role": "user", "content": "paralel"}], "temperature": 0}
    with ThreadPoolExecutor(max_workers=10) as ex: list(ex.map(lambda _: c("POST", "/v1/chat/completions", body=b), range(10)))
    n = calls(UPV); print("  [T17] upstream:", n); assert n <= 2
@test
def t18():
    reset(); b = {"model": "m", "messages": [{"role": "user", "content": "tooltest"}],
                 "tools": [{"type": "function", "function": {"name": "ping", "parameters": {}}}], "temperature": 0}
    r1 = c("POST", "/v1/chat/completions", body=b); r2 = c("POST", "/v1/chat/completions", body=b)
    assert r2.headers.get("x-gateway") == "hit" and r1.json()["choices"][0]["message"]["tool_calls"] == r2.json()["choices"][0]["message"]["tool_calls"]
@test
def t19():
    reset(); b = {"model": "m", "prompt": "kucing", "width": 512, "height": 512, "seed": 1}
    r1 = c("POST", "/venice/v1/image/generate", body=b); r2 = c("POST", "/venice/v1/image/generate", body=b)
    assert r2.headers.get("x-gateway") == "hit" and r1.content == r2.content
@test
def t20():
    reset(); base = {"model": "m", "prompt": "k", "width": 512, "height": 512}
    c("POST", "/venice/v1/image/generate", body={**base, "seed": 1})
    assert c("POST", "/venice/v1/image/generate", body={**base, "seed": 2}).headers.get("x-gateway") == "miss"
@test
def t21():
    reset(); base = {"model": "m", "prompt": "k", "height": 512, "seed": 1}
    c("POST", "/venice/v1/image/generate", body={**base, "width": 512})
    assert c("POST", "/venice/v1/image/generate", body={**base, "width": 768}).headers.get("x-gateway") == "miss"
@test
def t22():
    reset(); jid = c("POST", "/venice/v1/video/queue", body={"model": "v"}).json()["queue_id"]
    r1 = c("POST", "/venice/v1/video/retrieve", body={"queue_id": jid})
    r2 = c("POST", "/venice/v1/video/retrieve", body={"queue_id": jid})
    assert r2.headers.get("x-gateway") == "hit" and r1.content == r2.content
@test
def t23():
    reset(); r = c("POST", "/venice/v1/video/retrieve", body={"queue_id": "x"})
    assert r.status_code == 200 and r.headers.get("x-gateway") == "miss"
@test
def t24():
    reset(); b = {"model": "m", "prompt": "ct", "seed": 9}
    c("POST", "/venice/v1/image/generate", body=b)
    assert c("POST", "/venice/v1/image/generate", body=b).headers["content-type"].startswith("image/png")
    a = {"model": "t", "input": "h"}; c("POST", "/venice/v1/audio/speech", body=a)
    assert c("POST", "/venice/v1/audio/speech", body=a).headers["content-type"].startswith("audio/mpeg")
@test
def t25():
    reset(); n0 = len(q("SELECT k FROM c")); c("GET", "/v1/models"); c("GET", "/v1/models")
    assert len(q("SELECT k FROM c")) == n0
@test
def t26():
    reset()
    for i in range(100): c("POST", "/venice/v1/image/generate", body={"model": "m", "prompt": "e%d" % i, "seed": i})
    assert q("SELECT COALESCE(SUM(size),0) FROM media")[0][0] <= 5 * 1048576
@test
def t27():
    assert subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "unit_eviction.py"), "minhit"]).returncode == 0
@test
def t28():
    assert subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "unit_eviction.py"), "quota"]).returncode == 0
@test
def t29():
    assert subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "unit_eviction.py"), "reserve"]).returncode == 0
@test
def t30():
    j = c().json()["media"]; assert all(k in j for k in ("used_ratio", "free_disk_mb", "degraded", "cap_bytes"))
@test
def t31():
    reset(); c("POST", "/venice/v1/image/generate", body={"model": "m", "prompt": "purge"})
    f = q("SELECT file FROM media")[0][0]; assert os.path.exists(f)
    c("POST", "/purge"); assert not os.path.exists(f) and not q("SELECT k FROM media")
@test
def t32():
    reset(); b = {"model": "m", "prompt": "hilang"}
    c("POST", "/venice/v1/image/generate", body=b); f = q("SELECT file FROM media")[0][0]; os.unlink(f)
    n0 = calls(UPV); assert c("POST", "/venice/v1/image/generate", body=b).status_code == 200 and calls(UPV) == n0 + 1
@test
def t33():
    key = os.getenv("QA_UP_KEYCHECK", "")
    assert key not in c().text + c("POST", "/foo/v1/chat/completions", body={"model": "m", "messages": []}).text
@test
def t34():
    reset(); c("POST", "/venice/v1/image/generate", body={"model": "m", "prompt": "etc/passwd"})
    for (f,) in q("SELECT file FROM media"): assert os.path.realpath(f).startswith(os.path.realpath(MEDIA))
@test
def t35():
    r = httpx.post(BASE + "/v1/chat/completions", headers={"x-cache-bust": "1"}, json={"model": "m", "messages": []})
    assert r.status_code == 401


def main():
    hasil = []
    for fn in TESTS:
        try: fn(); hasil.append((fn.__name__.upper(), "PASS", ""))
        except Exception as e: hasil.append((fn.__name__.upper(), "FAIL", "%s: %s" % (type(e).__name__, str(e)[:140])))
        print(hasil[-1][0], hasil[-1][1], hasil[-1][2])
    lulus = sum(1 for _, s, _ in hasil if s == "PASS")
    json.dump(hasil, open(os.path.join(os.path.dirname(__file__), "hasil.json"), "w"), indent=1)
    print("RINGKAS %d/%d PASS" % (lulus, len(hasil)))
    return 0 if lulus == len(hasil) else 1


if __name__ == "__main__":
    raise SystemExit(main())
