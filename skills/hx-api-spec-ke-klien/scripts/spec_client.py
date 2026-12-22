#!/usr/bin/env python3
"""spec_client.py — dari spesifikasi OpenAPI 3 ke request yang tervalidasi skema.

Alur: parse -> pilih operasi -> susun request -> validasi -> kirim.
Pasif: tidak butuh kunci; base URL selalu bisa ditimpa ke lab lokal.
"""
import argparse
import copy
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

import jsonschema
from openapi_spec_validator import validate as validate_spec
from openapi_spec_validator.readers import read_from_filename

METHODS = ("get", "post", "put", "patch", "delete")


def mati(pesan, kode=2):
    print(f"GAGAL: {pesan}", file=sys.stderr)
    raise SystemExit(kode)


def muat(jalur):
    try:
        dok, _ = read_from_filename(jalur)
    except Exception as e:  # json/yaml rusak
        mati(f"spec tidak terbaca: {e}")
    if not str(dok.get("openapi", "")).startswith("3."):
        mati("bukan dokumen OpenAPI 3.x")
    try:
        validate_spec(dok)
    except Exception as e:
        mati(f"spec tidak lolos validasi OpenAPI: {str(e).splitlines()[0][:160]}")
    return dok


def deref(dok, node, seen=None):
    """Inline $ref lokal; siklus dipotong jadi {} agar tidak rekursif tanpa henti."""
    seen = seen or set()
    if isinstance(node, list):
        return [deref(dok, x, seen) for x in node]
    if not isinstance(node, dict):
        return node
    ref = node.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/"):
        if ref in seen:
            return {}
        target = dok
        for bagian in ref[2:].split("/"):
            target = target.get(bagian.replace("~1", "/"), {})
        return deref(dok, copy.deepcopy(target), seen | {ref})
    return {k: deref(dok, v, seen) for k, v in node.items() if k != "$ref"}


def skema_ke_json(skema):
    """OpenAPI 3.0 -> JSON Schema 2020-12 secukupnya (nullable, contoh format)."""
    if isinstance(skema, list):
        return [skema_ke_json(s) for s in skema]
    if not isinstance(skema, dict):
        return skema
    keluaran = {}
    for k, v in skema.items():
        if k in ("nullable", "example", "examples", "xml", "discriminator", "externalDocs"):
            continue
        if k == "type" and skema.get("nullable") is True:
            keluaran["type"] = [v, "null"] if isinstance(v, str) else v
        else:
            keluaran[k] = skema_ke_json(v)
    return keluaran


def contoh(skema, semua=False, nama=""):
    skema = skema or {}
    if "example" in skema:
        return skema["example"]
    if skema.get("enum"):
        return skema["enum"][0]
    tipe = skema.get("type")
    if tipe == "object" or "properties" in skema:
        props = skema.get("properties", {})
        wajib = set(skema.get("required", []))
        isi = {}
        for nama, anak in props.items():
            if semua or nama in wajib:
                isi[nama] = contoh(anak, semua, nama)
        return isi
    if tipe == "array":
        return [contoh(skema.get("items", {}), semua, nama)]
    if tipe in ("integer", "number"):
        return skema.get("minimum", 1)
    if tipe == "boolean":
        return True
    fmt = skema.get("format")
    if fmt == "email":
        return "contoh@example.com"
    if fmt in ("uri", "url"):
        return "https://example.com/"
    if fmt == "date-time":
        return "2026-01-01T00:00:00Z"
    if fmt == "date":
        return "2026-01-01"
    if "email" in nama.lower():
        return "contoh@example.com"
    if nama.lower().endswith(("id", "token")):
        return "1234567"
    return skema.get("default", "contoh")


def operasi(dok, op_id, metode, jalur):
    hasil = []
    for p, item in (dok.get("paths") or {}).items():
        for m in METHODS:
            op = item.get(m)
            if not isinstance(op, dict):
                continue
            if op_id and op.get("operationId") != op_id:
                continue
            if metode and m != metode:
                continue
            if jalur and p != jalur:
                continue
            hasil.append((p, m, op))
    return hasil


def perintah_parse(a):
    dok = muat(a.spec)
    baris = []
    for p, item in (dok.get("paths") or {}).items():
        for m in METHODS:
            op = item.get(m)
            if not isinstance(op, dict):
                continue
            skema = (((op.get("requestBody") or {}).get("content") or {})
                     .get("application/json", {}).get("schema"))
            wajib = deref(dok, skema or {}).get("required", [])
            baris.append((m.upper(), p, op.get("operationId", "-"), ",".join(wajib) or "-"))
    print(f"SPEC SAH: OpenAPI {dok['openapi']} · {len(baris)} operasi")
    for b in baris:
        print("  %-6s %-56s %-28s wajib=%s" % b)
    return 0


def susun(dok, p, m, op):
    jalur = p
    kueri = {}
    header = {"Content-Type": "application/json"}
    for par in op.get("parameters", []):
        nama, letak = par.get("name"), par.get("in")
        skema_par = par.get("schema", {})
        nilai = (par.get("example") or skema_par.get("example")
                 or (skema_par.get("enum") or [None])[0]
                 or skema_par.get("default"))
        if nilai is None:
            if "email" in nama.lower():
                nilai = "contoh@example.com"
            elif nama.lower().endswith(("id", "token")):
                nilai = "1234567"
            else:
                nilai = f"<{nama}>"
        if letak == "path":
            jalur = jalur.replace("{" + nama + "}", urllib.parse.quote(str(nilai), safe="@"))
        elif letak == "query":
            kueri[nama] = nilai
        elif letak == "header":
            header[nama] = nilai
    body = None
    rb = op.get("requestBody") or {}
    skema = ((rb.get("content") or {}).get("application/json") or {}).get("schema")
    if skema:
        body = contoh(deref(dok, skema))
    return {"operationId": op.get("operationId"), "method": m.upper(), "path": jalur,
            "query": kueri, "headers": header, "body": body}


def perintah_build(a):
    dok = muat(a.spec)
    calon = operasi(dok, a.op, (a.method or "").lower() or None, a.path)
    if not calon:
        mati("operasi tidak ditemukan (pakai --op <operationId> atau --method/--path)")
    if len(calon) > 1 and not a.op:
        print("operasi ganda, pakai --op:", ", ".join(c[2].get("operationId", "?") for c in calon),
              file=sys.stderr)
        return 2
    p, m, op = calon[0]
    req = susun(dok, p, m, op)
    with open(a.out, "w") as f:
        json.dump(req, f, indent=1, ensure_ascii=False)
    print(f"REQUEST TERSUSUN: {req['method']} {req['path']} -> {a.out}")
    return 0


def skema_body(dok, op):
    skema = ((((op.get("requestBody") or {}).get("content") or {})
              .get("application/json") or {}).get("schema"))
    return skema_ke_json(deref(dok, skema)) if skema else None


def periksa(dok, req):
    calon = operasi(dok, req.get("operationId"), None, None)
    if not calon:
        calon = operasi(dok, None, None, req.get("path"))
    if not calon:
        mati("request menunjuk operasi yang tidak ada di spec")
    _, _, op = calon[0]
    galat = []
    skema = skema_body(dok, op)
    if skema is not None:
        if isinstance(skema, list):
            skema = {"anyOf": skema}
        validator = jsonschema.Draft202012Validator(skema)
        for e in sorted(validator.iter_errors(req.get("body")), key=lambda x: list(x.path)):
            jalur = "/".join(str(x) for x in e.path) or "(root)"
            galat.append(f"{jalur}: {e.message}")
    elif req.get("body") is not None:
        galat.append("(root): operasi tidak menerima body")
    for par in op.get("parameters", []):
        if par.get("required") and par.get("in") == "path":
            if "{" + par["name"] + "}" in req.get("path", ""):
                galat.append(f"path:{par['name']} belum diisi")
    return galat


def perintah_validate(a):
    dok = muat(a.spec)
    req = json.load(open(a.req))
    galat = periksa(dok, req)
    if galat:
        print(f"VALIDASI GAGAL: {len(galat)} pelanggaran skema")
        for g in galat:
            print("  -", g)
        return 1
    print("VALIDASI LULUS: request sesuai JSON Schema operasi")
    return 0


def perintah_send(a):
    dok = muat(a.spec)
    req = json.load(open(a.req))
    galat = periksa(dok, req)
    if galat:
        print(f"KIRIM DITOLAK: {len(galat)} pelanggaran skema")
        for g in galat:
            print("  -", g)
        return 1
    base = a.base or (dok.get("servers") or [{}])[0].get("url", "")
    url = base.rstrip("/") + req["path"]
    if req.get("query"):
        url += "?" + urllib.parse.urlencode(req["query"])
    data = json.dumps(req["body"]).encode() if req.get("body") is not None else None
    r = urllib.request.Request(url, data=data, method=req["method"], headers=req.get("headers", {}))
    try:
        with urllib.request.urlopen(r, timeout=10) as resp:
            teks = resp.read(600).decode("utf-8", "replace")
            print(f"KIRIM: {req['method']} {url} -> HTTP {resp.status}")
            print("BODY:", teks)
            return 0 if resp.status < 400 else 1
    except urllib.error.HTTPError as e:
        print(f"KIRIM: {req['method']} {url} -> HTTP {e.code}")
        print("BODY:", e.read(600).decode("utf-8", "replace"))
        return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("parse")
    p1.add_argument("--spec", required=True)
    p1.set_defaults(fn=perintah_parse)
    p2 = sub.add_parser("build")
    p2.add_argument("--spec", required=True)
    p2.add_argument("--op")
    p2.add_argument("--method")
    p2.add_argument("--path")
    p2.add_argument("--out", required=True)
    p2.set_defaults(fn=perintah_build)
    p3 = sub.add_parser("validate")
    p3.add_argument("--spec", required=True)
    p3.add_argument("--req", required=True)
    p3.set_defaults(fn=perintah_validate)
    p4 = sub.add_parser("send")
    p4.add_argument("--spec", required=True)
    p4.add_argument("--req", required=True)
    p4.add_argument("--base", default="")
    p4.set_defaults(fn=perintah_send)
    a = ap.parse_args()
    raise SystemExit(a.fn(a))


if __name__ == "__main__":
    main()
