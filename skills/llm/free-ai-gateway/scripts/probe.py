#!/usr/bin/env python3
"""probe.py — uji jalur gateway gratis; cetak status + latensi, simpan JSON."""
import concurrent.futures as cf
import json
import os
import time
import urllib.request
import urllib.error

JALUR = [
    ("grexlabs", "https://www.grexlabs.in/api/v1", None, "free"),
    ("pollinations", "https://text.pollinations.ai/openai", None, None),
    ("g4f-groq", "https://g4f.space/api/groq/v1", None, "models"),
    ("g4f-nvidia", "https://g4f.space/api/nvidia/v1", None, "models"),
    ("airforce", "https://api.airforce/v1", "AIRFORCE_API_KEY", "models"),
    ("naga", "https://api.naga.ac/v1", "NAGA_API_KEY", "models"),
    ("groq", "https://api.groq.com/openai/v1", "GROQ_API_KEY", "models"),
    ("cerebras", "https://api.cerebras.ai/v1", "CEREBRAS_API_KEY", "models"),
    ("openrouter", "https://openrouter.ai/api/v1", "OPENROUTER_API_KEY", "models"),
    ("gemini", "https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY", "models"),
    ("mistral", "https://api.mistral.ai/v1", "MISTRAL_API_KEY", "models"),
]


def uji(j):
    nama, base, env, mode = j
    kunci = os.getenv(env, "") if env else ""
    h = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (free-ai-gateway)"}
    if kunci:
        h["Authorization"] = "Bearer " + kunci
    t = time.time()
    try:
        if mode == "free":
            r = urllib.request.urlopen(urllib.request.Request(base + "/models", headers=h), timeout=10)
            d = json.load(r).get("data", [])
            return {"jalur": nama, "kode": r.status, "model": sum(1 for m in d if m.get("free")), "detik": round(time.time()-t, 2)}
        if mode:
            u = base + "/models"
            r = urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=10)
            n = len(json.load(r).get("data", []))
            return {"jalur": nama, "kode": r.status, "model": n, "detik": round(time.time()-t, 2)}
        d = json.dumps({"model": "gpt-oss", "messages": [{"role": "user", "content": "hi"}], "max_tokens": 3}).encode()
        r = urllib.request.urlopen(urllib.request.Request(base, data=d, headers=h), timeout=20)
        return {"jalur": nama, "kode": r.status, "model": 1, "detik": round(time.time()-t, 2)}
    except urllib.error.HTTPError as e:
        return {"jalur": nama, "kode": e.code, "model": 0, "detik": round(time.time()-t, 2)}
    except Exception as e:
        return {"jalur": nama, "kode": type(e).__name__, "model": 0, "detik": round(time.time()-t, 2)}


def utama():
    with cf.ThreadPoolExecutor(len(JALUR)) as ex:
        hasil = list(ex.map(uji, JALUR))
    for h in sorted(hasil, key=lambda x: x["detik"]):
        tanda = "HIDUP" if h["kode"] == 200 else "—"
        print(f"{h['jalur']:<14} {str(h['kode']):<12} {h['detik']:>6}s  model={h['model']}  {tanda}")
    open("/root/.hermes/free-ai-probe.json", "w").write(json.dumps(hasil, indent=1))
    hidup = [h for h in hasil if h["kode"] == 200]
    print(f"\nhidup {len(hidup)}/{len(hasil)} · tanpa kunci {sum(1 for h in hidup if h['jalur'] == 'pollinations')}")


if __name__ == "__main__":
    utama()
