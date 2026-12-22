#!/usr/bin/env python3
"""Edit gambar lewat Leonardo AI — CADANGAN ketika saldo Wiro/Seedream habis.

Urutan wajib: model `bytedance/seedream-5-5` di Wiro (utama) -> skrip ini (cadangan).
Kunci dibaca dari /root/.secrets/leonardo.key (0600), tidak pernah dicetak.

Contoh:
  leo_edit.py edit foto.jpg "make the sky stormy, keep the building" -o hasil.jpg
  leo_edit.py edit foto.jpg "add a red banner" --model 1dd50843-d483-4328-a727-c110dbc09c4e
  leo_edit.py sisa
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import sys
import subprocess
import time
import urllib.request

API = "https://cloud.leonardo.ai/api/rest/v1"
BASE = "https://cloud.leonardo.ai/api/rest/v1"
KEY_FILE = "/root/.secrets/leonardo.key"
# photoreal / image-to-image yang mendukung init_image kuat
DEFAULT_MODEL = "aa77f04e-3eec-4034-9c07-d0f619684628"  # Leonardo Phoenix 1.0


def key() -> str:
    k = os.environ.get("LEONARDO_API_KEY") or ""
    if not k and os.path.exists(KEY_FILE):
        k = open(KEY_FILE).read().strip()
    if not k:
        sys.exit("kunci Leonardo tidak ada (env LEONARDO_API_KEY atau /root/.secrets/leonardo.key)")
    return k


def _curl(method, path, body=None):
    cmd = ["curl", "-sS", "-X", method, BASE + path,
           "-H", "accept: application/json",
           "-H", "authorization: Bearer " + key()]
    if body is not None:
        cmd += ["-H", "content-type: application/json", "-d", json.dumps(body)]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if p.returncode != 0:
        sys.exit(f"curl gagal {path}: {p.stderr[:200]}")
    try:
        return json.loads(p.stdout or "{}")
    except json.JSONDecodeError:
        sys.exit(f"balasan bukan JSON {path}: {p.stdout[:200]}")


def post(path, body):
    return _curl("POST", path, body)


def get(path):
    return _curl("GET", path)


def upload(path: str) -> str:
    ext = (os.path.splitext(path)[1].lstrip(".") or "png").lower()
    r = post("/init-image", {"extension": ext})
    up = r.get("uploadInitImage") or {}
    url, iid, fields = up.get("url"), up.get("id"), up.get("fields") or {}
    if not url or not iid:
        sys.exit(f"init-image gagal: {str(r)[:300]}")
    if isinstance(fields, str):
        fields = json.loads(fields or "{}")
    cmd = ["curl", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "-X", "POST", url]
    for k, v in fields.items():
        cmd += ["-F", f"{k}={v}"]
    cmd += ["-F", f"file=@{path};type={mimetypes.guess_type(path)[0] or 'image/png'}"]
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    code = p.stdout.strip()
    if p.returncode != 0 or code not in ("200", "201", "204"):
        sys.exit(f"unggah gagal (http={code}): {p.stderr[:200]}")
    print(f"unggah OK ({code}) · init id {iid}", flush=True)
    time.sleep(5)
    return iid


def edit(src: str, prompt: str, out: str, model: str, strength: float, w: int, h: int,
         steps: int, count: int) -> str:
    image_id = upload(src)
    body = {
        "prompt": prompt,
        "modelId": model,
        "init_image_id": image_id,
        "init_strength": strength,
        "width": w,
        "height": h,
        "num_images": count,
        "alchemy": True,
        "guidance_scale": 7,
        "num_inference_steps": steps,
    }
    r = None
    for _ in range(4):  # init image kadang belum siap: jeda lalu ulang
        time.sleep(6)
        try:
            r = post("/generations", body)
            break
        except SystemExit as e:
            if "init image unavailable" not in str(e):
                raise
            print("  init belum siap, ulang…", flush=True)
    gid = ((r.get("sdGenerationJob") or {}).get("generationId")) if r else None
    if not gid:
        sys.exit(f"generation gagal: {str(r)[:400]}")
    print(f"generation {gid} · model {model} · strength {strength}", flush=True)
    for i in range(90):
        time.sleep(4)
        st = get(f"/generations/{gid}")
        job = (st.get("generations_by_pk") or {})
        if job.get("status") == "COMPLETE":
            imgs = job.get("generated_images") or []
            if not imgs:
                sys.exit("selesai tanpa gambar")
            url = imgs[0]["url"]
            subprocess.run(["curl","-sSL","-o",out,imgs[0]["url"]], check=True, timeout=180)
            print(f"OK {out} ({os.path.getsize(out)} B) · {len(imgs)} gambar")
            return out
        if job.get("status") == "FAILED":
            sys.exit(f"FAILED: {job.get('statusReason')}")
        if i % 5 == 0:
            print(f"  … {job.get('status')}", flush=True)
    sys.exit("timeout menunggu generation")


def main() -> None:
    ap = argparse.ArgumentParser(description="Edit gambar via Leonardo AI (cadangan Seedream)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    e = sub.add_parser("edit", help="edit gambar (image-to-image)")
    e.add_argument("sumber")
    e.add_argument("prompt")
    e.add_argument("-o", "--out", default="leo-edit.png")
    e.add_argument("--model", default=DEFAULT_MODEL)
    e.add_argument("--strength", type=float, default=0.45, help="0.1 = ikut asli, 0.9 = banyak ubah")
    e.add_argument("--width", type=int, default=1024)
    e.add_argument("--height", type=int, default=1024)
    e.add_argument("--steps", type=int, default=30)
    e.add_argument("--count", type=int, default=1)

    sub.add_parser("sisa", help="sisa token/kuota akun")

    a = ap.parse_args()
    if a.cmd == "sisa":
        d = (get("/me").get("user_details") or [{}])[0]
        print(json.dumps({k: d.get(k) for k in (
            "paidTokens", "subscriptionTokens", "apiPaidTokens", "apiSubscrTokens",
            "apiConcurrencySlots", "tokenRenewalDate")}, indent=1))
        return
    edit(a.sumber, a.prompt, a.out, a.model, a.strength, a.width, a.height, a.steps, a.count)


if __name__ == "__main__":
    main()
