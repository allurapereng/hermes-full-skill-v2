#!/usr/bin/env python3
"""spec_audit.py — audit keamanan DESAIN dokumen OpenAPI 3.x, murni statis.

Tidak memanggil host, tidak butuh kunci. Membaca spec lalu menandai:
  SEC-OPS    operasi tanpa skema keamanan efektif
  SEC-PUBLIK API dinyatakan publik total (security: [] di akar)
  SEC-QUERY  parameter sensitif (token/kunci/secret/email/telepon) di query
  SEC-SKEMA  securityScheme apiKey yang dikirim lewat query
  VER-BOCOR  versi server/API di teks manusia (description/summary)
  RATE-NO429 tidak ada respons 429 sama sekali
  RATE-HDR   429 ada tetapi tanpa Retry-After / X-RateLimit-*
  HTTP-KASAR servers[].url memakai http://

Kode keluar: 0 = bersih (0 temuan), 1 = ada temuan, 2 = spec tak terbaca.
"""
import argparse
import json
import re
import sys

METHODS = ("get", "post", "put", "patch", "delete", "head", "options", "trace")
WRITE = ("post", "put", "patch", "delete")

SENS_HIGH = re.compile(
    r"(?i)^(api[-_]?key|apikey|key|token|access[-_]?token|id[-_]?token|refresh[-_]?token|"
    r"secret|client[-_]?secret|password|passwd|pwd|sig|signature|auth|bearer|session[-_]?id)$"
)
SENS_MED = re.compile(
    r"(?i)^(e?mail|phone|phone[-_]?number|msisdn|ip|ip[-_]?addr(?:ess)?|otp|code|"
    r"verification[-_]?code|user(?:name)?|account|callback|redirect[-_]?uri)$"
)
VER = re.compile(
    r"(?i)\b(?:new in|since|added in|introduced in|deprecated in)\s+(?:version\s+)?v?\d+\.\d+(?:\.\d+)?\b"
    r"|\b(?:api|server|engine|build|release)\s*(?:version|ver)?\s*[:=]?\s*v?\d+\.\d+(?:\.\d+)?\b"
    r"|\b(?:nginx|apache|openresty|iis|kestrel|gunicorn|uvicorn|tomcat|jetty|werkzeug|caddy|php|node|express)\s*/\s*\d+(?:\.\d+)+",
)
RATE_HDR = re.compile(r"(?i)^(retry-after|x-ratelimit-|ratelimit-)")

FINDINGS = []


def mati(msg):
    print(msg)
    sys.exit(2)


def add(rule, sev, where, detail):
    FINDINGS.append({"rule": rule, "sev": sev, "where": where, "detail": detail})


def load(path):
    raw = open(path, "rb").read()
    text = raw.decode("utf-8", "replace")
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml  # type: ignore
        except ImportError:
            mati("GAGAL: PyYAML tidak ada; pakai .json atau pip install pyyaml")
        return yaml.safe_load(text)
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        mati(f"GAGAL: spec tidak terbaca ({exc})")


def deref(root, obj):
    """Selesaikan $ref lokal sebatas parameters/responses; $ref luar dibiarkan."""
    if not isinstance(obj, dict) or "$ref" not in obj:
        return obj
    ref = obj["$ref"]
    if not ref.startswith("#/"):
        return obj
    cur = root
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(cur, dict) or part not in cur:
            return obj
        cur = cur[part]
    return cur if isinstance(cur, dict) else obj


def has_rate_header(resp):
    for h in (resp.get("headers") or {}).keys():
        if RATE_HDR.match(h):
            return True
    return False


def scan_text(where, text):
    if not isinstance(text, str):
        return
    for m in VER.finditer(text):
        add("VER-BOCOR", "LOW", where, m.group(0).strip()[:80])


def audit(root):
    if not isinstance(root, dict) or not str(root.get("openapi", "")).startswith("3."):
        mati("GAGAL: bukan dokumen OpenAPI 3.x")
    info = root.get("info") or {}
    if not (info.get("title") and info.get("version")):
        mati("GAGAL: info.title / info.version tidak lengkap")

    paths = root.get("paths") or {}
    if not paths:
        mati("GAGAL: paths kosong")

    root_sec = root.get("security", "ABSEN")
    if root_sec == []:
        add("SEC-PUBLIK", "MEDIUM", "#/security",
            "seluruh API dinyatakan publik (security: []); tidak ada autentikasi di kontrak")

    schemes = ((root.get("components") or {}).get("securitySchemes") or {})
    for name, sch in schemes.items():
        sch = deref(root, sch) or {}
        if str(sch.get("type", "")).lower() == "apikey" and sch.get("in") == "query":
            add("SEC-SKEMA", "HIGH", f"#/components/securitySchemes/{name}",
                f"apiKey '{sch.get('name')}' dikirim lewat query string (tercatat di log/proxy)")

    for srv in root.get("servers") or []:
        if str(srv.get("url", "")).startswith("http://"):
            add("HTTP-KASAR", "MEDIUM", "#/servers", f"server tanpa TLS: {srv.get('url')}")
        scan_text("#/servers/description", srv.get("description"))

    scan_text("#/info/description", info.get("description"))
    scan_text("#/info/title", info.get("title"))

    total_429 = 0
    public_ops = 0
    total_ops = 0

    for path, item in sorted(paths.items()):
        if not isinstance(item, dict):
            continue
        shared = [deref(root, p) for p in (item.get("parameters") or [])]
        for method in METHODS:
            op = item.get(method)
            if not isinstance(op, dict):
                continue
            total_ops += 1
            where = f"{method.upper()} {path}"

            op_sec = op.get("security", "ABSEN")
            if op_sec == []:
                public_ops += 1
                if root_sec != []:
                    add("SEC-OPS", "MEDIUM", where, "operasi ditandai publik eksplisit (security: [])")
            elif op_sec == "ABSEN" and root_sec == "ABSEN":
                sev = "HIGH" if method in WRITE else "MEDIUM"
                add("SEC-OPS", sev, where, "tanpa security global maupun per-operasi")

            params = shared + [deref(root, p) for p in (op.get("parameters") or [])]
            for p in params:
                if not isinstance(p, dict) or p.get("in") != "query":
                    continue
                name = str(p.get("name", ""))
                if SENS_HIGH.search(name):
                    add("SEC-QUERY", "HIGH", where, f"parameter sensitif di query: {name}")
                elif SENS_MED.search(name):
                    add("SEC-QUERY", "MEDIUM", where, f"parameter semi-sensitif di query: {name}")

            responses = op.get("responses") or {}
            if "429" in responses:
                total_429 += 1
                if not has_rate_header(deref(root, responses["429"]) or {}):
                    add("RATE-HDR", "LOW", where, "429 ada tanpa header Retry-After/X-RateLimit")
            scan_text(where + " description", op.get("description"))
            scan_text(where + " summary", op.get("summary"))

    if total_429 == 0:
        add("RATE-NO429", "MEDIUM", "#/paths",
            f"{total_ops} operasi, nol respons 429 — batas laju tak terdokumentasi")
    elif total_429 < total_ops:
        add("RATE-NO429", "LOW", "#/paths",
            f"hanya {total_429}/{total_ops} operasi mendokumentasikan 429")

    return total_ops, public_ops


def main():
    ap = argparse.ArgumentParser(description="Audit keamanan desain spec OpenAPI (statis)")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--json", action="store_true", help="keluaran JSON")
    ap.add_argument("--min-sev", choices=["LOW", "MEDIUM", "HIGH"], default="LOW")
    ap.add_argument("--maks", type=int, default=40, help="batas baris per aturan")
    a = ap.parse_args()

    root = load(a.spec)
    total_ops, public_ops = audit(root)
    urut = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
    lolos = [f for f in FINDINGS if urut[f["sev"]] <= urut[a.min_sev]]

    n = {s: sum(1 for f in lolos if f["sev"] == s) for s in urut}
    if a.json:
        print(json.dumps({"spec": a.spec, "operasi": total_ops, "publik": public_ops,
                          "ringkas": n, "temuan": lolos}, indent=1))
    else:
        print(f"SPEC: {a.spec}")
        print(f"OPERASI: {total_ops} · publik eksplisit: {public_ops} · temuan: {len(lolos)} "
              f"(H={n['HIGH']} M={n['MEDIUM']} L={n['LOW']})")
        seen = {}
        for f in lolos:
            seen[f["rule"]] = seen.get(f["rule"], 0) + 1
            if seen[f["rule"]] > a.maks:
                continue
            print(f"[{f['sev']:6}] {f['rule']:11} {f['where']} :: {f['detail']}")
        print("RINGKAS:", " ".join(f"{k}={v}" for k, v in sorted(seen.items())) or "0")
        print("PUTUSAN:", "BERSIH — 0 temuan" if not lolos else f"TIDAK LOLOS — {len(lolos)} temuan")

    sys.exit(0 if not lolos else 1)


if __name__ == "__main__":
    main()
