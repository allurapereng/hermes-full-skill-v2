#!/usr/bin/env python3
"""Wiro + Seedream 5.5 — satu pintu untuk membuat dan mengedit gambar.

    python3 wiro_image.py gen  --prompt "..." --out hasil.png [--aspect 1:1] [--resolution 1k]
    python3 wiro_image.py edit --image foto.jpg --prompt "jadikan pixel art" --out hasil.png
    python3 wiro_image.py edit --image a.png --image b.png --prompt "gabungkan" --out hasil.png

Kunci dibaca dari /root/.secrets/wiro.key (atau $WIRO_API_KEY). Jangan pernah menaruh kunci di chat
atau di argumen baris perintah.

Model (slug di wiro.ai):
    bytedance/seedream-5-5            default — teks→gambar dan edit instruksi, 1k/1.5k/2k
    bytedance/seedream-5-5-advanced   kualitas lebih tinggi (lebih lambat/mahal)
    bytedance/seedream-5-5-uncensored / -advanced

Hasil: berkas lokal + URL CDN Wiro. Biaya tercatat di `totalcost` (USD) dan dicetak.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

API = "https://api.wiro.ai/v1"
DEFAULT_MODEL = "bytedance/seedream-5-5"
KEY_PATH = "/root/.secrets/wiro.key"


def api_key() -> str:
    key = os.environ.get("WIRO_API_KEY") or ""
    if not key and os.path.exists(KEY_PATH):
        key = open(KEY_PATH).read().strip()
    if not key:
        sys.exit("kunci Wiro tidak ada: tulis ke /root/.secrets/wiro.key atau set WIRO_API_KEY")
    return key


def post(path: str, payload: dict | None = None, body: bytes | None = None, ctype: str = "application/json", timeout: int = 120):
    headers = {"x-api-key": api_key(), "User-Agent": "Mozilla/5.0 (compatible; hermes-wiro/1.0)"}
    if body is None:
        body = json.dumps(payload).encode()
    headers["Content-Type"] = ctype
    req = urllib.request.Request(f"{API}{path}", data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {"result": False, "http": e.code, "body": e.read().decode(errors="replace")[:400]}


def upload(path: str) -> str:
    """Unggah satu berkas lokal ke folder proyek Wiro, kembalikan URL CDN-nya.

    Nama berkas diberi akhiran acak: folder proyek menolak nama yang sudah ada
    ("filesystem-already-exist"), dan mengedit gambar yang sama dua kali adalah hal biasa.
    """
    boundary = "----wiro" + uuid.uuid4().hex
    stem, ext = os.path.splitext(os.path.basename(path))
    name = f"{stem}-{uuid.uuid4().hex[:8]}{ext or '.bin'}"
    ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
    parts = [
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="file"; filename="{name}"\r\n'.encode(),
        f"Content-Type: {ctype}\r\n\r\n".encode(),
        open(path, "rb").read(),
        f"\r\n--{boundary}--\r\n".encode(),
    ]
    out = post("/File/Upload", body=b"".join(parts), ctype=f"multipart/form-data; boundary={boundary}")
    items = out.get("list") or []
    if not items or not items[0].get("url"):
        sys.exit(f"unggah gagal: {json.dumps(out)[:300]}")
    return items[0]["url"]


def fetch(url: str, out_path: str) -> None:
    """Unduh hasil dari CDN Wiro. CDN menolak permintaan tanpa User-Agent browser."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; hermes-wiro/1.0)"})
    with urllib.request.urlopen(req, timeout=180) as r, open(out_path, "wb") as f:
        f.write(r.read())


def as_url(value: str) -> str:
    return value if value.startswith(("http://", "https://")) else upload(value)


def run(model: str, payload: dict, out_path: str, wait_s: int = 240) -> dict:
    started = post(f"/Run/{model}", payload)
    if not started.get("result") or not started.get("taskid"):
        sys.exit(f"Run ditolak: {json.dumps(started)[:400]}")
    task = started["taskid"]
    print(f"task {task} · model {model} · menunggu", flush=True)
    deadline = time.time() + wait_s
    status = ""
    while time.time() < deadline:
        time.sleep(6)
        detail = post("/Task/Detail", {"taskid": task})
        row = (detail.get("tasklist") or [{}])[0]
        status = row.get("status") or ""
        if status.startswith("task_postprocess_end") or status in {"task_fail", "task_error", "task_cancel"}:
            break
        print(f"  {status}", flush=True)
    row = (post("/Task/Detail", {"taskid": task}).get("tasklist") or [{}])[0]
    outputs = row.get("outputs") or []
    if not outputs:
        sys.exit(f"tidak ada keluaran · status {row.get('status')} · {row.get('debugerror') or ''}")
    url = outputs[0]["url"]
    fetch(url, out_path)
    size = os.path.getsize(out_path)
    print(f"status {row.get('status')} · {row.get('elapsedseconds')}s · ${row.get('totalcost')} · {size} B")
    print(f"berkas {out_path}")
    print(f"url    {url}")
    return {"task": task, "status": row.get("status"), "cost": row.get("totalcost"), "url": url, "path": out_path}


def main() -> int:
    ap = argparse.ArgumentParser(description="Wiro + Seedream 5.5: buat atau edit gambar")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("gen", help="teks → gambar")
    g.add_argument("--prompt", required=True)
    g.add_argument("--out", required=True)

    e = sub.add_parser("edit", help="gambar → gambar (satu atau beberapa gambar input)")
    e.add_argument("--image", action="append", required=True, help="berkas lokal atau URL; boleh diulang")
    e.add_argument("--prompt", required=True)
    e.add_argument("--out", required=True)

    for p in (g, e):
        p.add_argument("--model", default=DEFAULT_MODEL)
        p.add_argument("--resolution", default="1k", choices=["1k", "1.5k", "2k"])
        p.add_argument("--aspect", default="auto")
        p.add_argument("--format", default="png", choices=["png", "jpeg"])
        p.add_argument("--background", default="auto", choices=["auto", "transparent", "opaque"])
        p.add_argument("--watermark", default="false", choices=["false", "true"])
        p.add_argument("--wait", type=int, default=240)

    args = ap.parse_args()
    payload = {
        "prompt": args.prompt,
        "resolution": args.resolution,
        "aspectRatio": args.aspect,
        "background": args.background,
        "outputFormat": args.format,
        "watermark": args.watermark,
    }
    if args.cmd == "edit":
        payload["inputImage"] = [as_url(p) for p in args.image]
    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    run(args.model, payload, args.out, args.wait)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
