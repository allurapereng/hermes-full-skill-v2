#!/usr/bin/env python3
"""chat.py — chat dengan rantai fallback gateway gratis (OpenAI-compatible)."""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

RANTAI = [
    # celah: model :free GrexLabs berjalan tanpa kunci
    ("grexlabs", "https://www.grexlabs.in/api/v1/chat/completions", None, "auto:free"),
    ("pollinations", "https://text.pollinations.ai/openai", None, "openai-fast"),
    ("groq", "https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY", "llama-3.3-70b-versatile"),
    ("cerebras", "https://api.cerebras.ai/v1/chat/completions", "CEREBRAS_API_KEY", "llama-3.3-70b"),
    ("naga", "https://api.naga.ac/v1/chat/completions", "NAGA_API_KEY", "scaledown/toolcall:free"),
    ("openrouter", "https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY", "deepseek/deepseek-chat-v3.1:free"),
    ("gemini", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "GEMINI_API_KEY", "gemini-2.5-flash"),
    ("mistral", "https://api.mistral.ai/v1/chat/completions", "MISTRAL_API_KEY", "mistral-small-latest"),
]


def kirim(url, kunci, model, prompt, maks):
    h = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0 (free-ai-gateway)"}
    if kunci:
        h["Authorization"] = "Bearer " + kunci
    import random
    d = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": maks, "seed": random.randint(1, 10**9)}).encode()
    r = urllib.request.urlopen(urllib.request.Request(url, data=d, headers=h), timeout=120)
    return json.load(r)


def utama():
    p = argparse.ArgumentParser()
    p.add_argument("prompt")
    p.add_argument("--model", default="")
    p.add_argument("--maks", type=int, default=512)
    p.add_argument("--json", action="store_true")
    n = p.parse_args()
    prompt = sys.stdin.read() if n.prompt == "-" else n.prompt
    riwayat = []
    for nama, url, env, model in RANTAI:
        kunci = os.getenv(env, "") if env else ""
        if env and not kunci:
            continue
        t = time.time()
        d = None
        for coba in range(6):
            try:
                d = kirim(url, kunci, n.model or model, prompt, n.maks)
                break
            except urllib.error.HTTPError as e:
                kode = e.code
                if kode == 402:
                    try:
                        import re as _re
                        isi = e.read().decode(errors="ignore")
                        _m = _re.search(r"after (\d+)s", isi)
                        time.sleep(min(45, int(_m.group(1)) + 1) if _m else 10)
                    except Exception:
                        time.sleep(10)
                if kode == 400 and coba < 5:
                    time.sleep(2); continue
                if kode in (402, 503) and coba < 5:
                    continue
                break
            except Exception as _e:
                break
        if d is None and nama == "pollinations":
            for alt in ("openai", "gpt-oss-20b"):
                try:
                    d = kirim(url, kunci, alt, prompt, n.maks)
                    break
                except Exception:
                    time.sleep(3)
        try:
            if d is None:
                raise RuntimeError("gagal")

            teks = d["choices"][0]["message"]["content"]
            if n.json:
                print(json.dumps({"jalur": nama, "model": d.get("model"), "detik": round(time.time()-t, 2), "teks": teks}))
            else:
                print(teks)
            return
        except urllib.error.HTTPError as e:
            riwayat.append(f"{nama}:{e.code}")
        except Exception as e:
            riwayat.append(f"{nama}:{type(e).__name__}")
    print("semua jalur gagal: " + ", ".join(riwayat), file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    utama()
