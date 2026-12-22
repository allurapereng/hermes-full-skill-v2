#!/usr/bin/env python3
"""recon.py - passive surface harvest for API reverse-engineering.

Fetches the target, fingerprints the stack, collects bundle and sourcemap URLs,
saves every asset, and greps them for endpoint literals and gate constants.
Stdlib only. Sends no auth unless you pass --header/--cookie.

    python3 recon.py https://target.example --out ./recon

Writes <out>/recon.json and <out>/findings.md. Exit 0 even on partial failure.
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)
MAX_BODY = 8 * 1024 * 1024

FINGERPRINTS = {
    "cloudflare": r"__cf_bm|cdn-cgi/challenge-platform|cf-mitigated",
    "turnstile": r"challenges\.cloudflare\.com/turnstile|cf-turnstile",
    "hcaptcha": r"hcaptcha\.com|h-captcha",
    "recaptcha": r"recaptcha/api\.js|g-recaptcha",
    "nextjs": r"/_next/static/|__NEXT_DATA__",
    "vite": r"/assets/[A-Za-z0-9_.-]+\.js|__vite",
    "webpack": r"webpackChunk|webpackJsonp",
    "nuxt": r"__NUXT__|/_nuxt/",
    "supabase": r"supabase\.co|supabase-js",
    "firebase": r"firebaseio\.com|firebase/app|firestore",
    "clerk": r"clerk\.(dev|accounts)|clerk-js",
    "auth0": r"auth0\.com|cdn\.auth0",
    "nextauth": r"next-auth",
    "stripe": r"js\.stripe\.com|stripe-js",
    "sentry": r"sentry\.io|@sentry",
    "posthog": r"posthog",
    "segment": r"cdn\.segment\.(com|io)",
    "vercel": r"vercel\.app|x-vercel",
}

GREPS = [
    ("fetch", r"fetch\(\s*[`'\"]([^`'\"\s)]{2,300})"),
    ("axios", r"axios\.(?:get|post|put|patch|delete|request)\(\s*[`'\"]([^`'\"\s)]{2,300})"),
    ("xhr", r"\.open\(\s*[`'\"](?:GET|POST|PUT|PATCH|DELETE)[`'\"],\s*[`'\"]([^`'\"\s)]{2,300})"),
    ("api-path", r"[`'\"](/(?:api|v\d|graphql|rest|internal|trpc|rpc)[^`'\"\s)]{0,300})"),
    ("abs-url", r"[`'\"](https?://[^`'\"\s)]{4,300})[`'\"]"),
    ("base-url", r"(?:baseURL|baseUrl|API_URL|API_BASE|apiBase|apiHost)\s*[:=]\s*[`'\"]([^`'\"]{2,300})"),
    ("gql-op", r"(?:query|mutation|subscription)\s+([A-Za-z][A-Za-z0-9_]{2,60})\s*[({$]"),
    ("route", r"path:\s*[`'\"](/[^`'\"]{1,200})[`'\"]"),
    ("gate", r"\b(402|429|upgrade|paywall|isPro|isPaid|is_premium|credits|remaining|quota|trial|free_prompts|limit|plan|tier)\b"),
]

ASSET_RES = [
    r"<script[^>]+src=[\"']([^\"']+)[\"']",
    r"<link[^>]+href=[\"']([^\"']+\.(?:js|mjs|json|css))[\"']",
    r"[`'\"]([^`'\"\s]+?\.(?:js|mjs))[`'\"]",
    r"//#\s*sourceMappingURL=([^\s]+)",
]

SKIP_SCHEMES = ("data:", "blob:", "mailto:", "javascript:", "tel:")


def text(raw):
    if isinstance(raw, str):
        return raw
    return raw.decode("utf-8", "replace")


def fetch(url, headers, timeout=25):
    req = urllib.request.Request(url, headers={"user-agent": UA, "accept": "*/*"})
    for k, v in headers.items():
        req.add_header(k, v)
    chain = []

    class Rec(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            chain.append([code, newurl])
            return super().redirect_request(req, fp, code, msg, headers, newurl)

    opener = urllib.request.build_opener(Rec)
    base = {"url": url, "final_url": url, "status": 0, "headers": {}, "redirects": chain, "body": b""}
    try:
        with opener.open(req, timeout=timeout) as resp:
            base.update(
                status=resp.status,
                final_url=resp.geturl(),
                headers=dict(resp.headers.items()),
                body=resp.read(MAX_BODY),
            )
    except urllib.error.HTTPError as exc:
        base.update(
            status=exc.code,
            headers=dict(exc.headers.items()) if exc.headers else {},
            body=exc.read(MAX_BODY) if exc.fp else b"",
            error=str(exc),
        )
    except Exception as exc:
        base["error"] = "%s: %s" % (type(exc).__name__, exc)
    return base


def fingerprint(body):
    hits = [name for name, pat in FINGERPRINTS.items() if re.search(pat, body, re.I)]
    return sorted(set(hits))


def extract_assets(html, page_url):
    found = []
    for pat in ASSET_RES:
        for m in re.finditer(pat, html, re.I):
            found.append(urllib.parse.urljoin(page_url, m.group(1)))
    out = []
    for url in found:
        if url.startswith(SKIP_SCHEMES) or url in out:
            continue
        out.append(url.split("#")[0])
    return out


def grep(body):
    hits = {}
    for label, pat in GREPS:
        for m in re.finditer(pat, body):
            val = m.group(1) if m.groups() else m.group(0)
            hits.setdefault(label, set()).add(val)
    return {k: sorted(v)[:200] for k, v in hits.items()}


def main():
    ap = argparse.ArgumentParser(description="Passive API surface harvest.")
    ap.add_argument("url")
    ap.add_argument("--out", default="./recon")
    ap.add_argument("--max-assets", type=int, default=40)
    ap.add_argument("--maps", action="store_true", help="also try <asset>.map")
    ap.add_argument("--header", action="append", default=[], metavar="K:V")
    ap.add_argument("--cookie", default=None)
    ap.add_argument("--delay", type=float, default=0.3)
    args = ap.parse_args()

    headers = {}
    for raw in args.header:
        if ":" in raw:
            k, v = raw.split(":", 1)
            headers[k.strip()] = v.strip()
    if args.cookie:
        headers["cookie"] = args.cookie

    os.makedirs(os.path.join(args.out, "assets"), exist_ok=True)
    page = fetch(args.url, headers)
    html = text(page.pop("body"))
    stack = fingerprint(html)
    assets = extract_assets(html, page["final_url"])[: args.max_assets]

    findings = {}
    findings["page"] = grep(html)
    saved = []

    for asset in assets:
        urls = [asset]
        if args.maps:
            urls.append(asset + ".map")
        for url in urls:
            got = fetch(url, headers)
            body = text(got.pop("body"))
            name = hashlib.sha1(url.encode()).hexdigest()[:12] + "_" + (
                os.path.basename(urllib.parse.urlparse(url).path) or "asset"
            )
            path = os.path.join(args.out, "assets", name)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(body)
            saved.append({"url": url, "status": got["status"], "file": path, "bytes": len(body)})
            for label, vals in grep(body).items():
                findings.setdefault(label, set()).update(vals)
            if args.maps and url.endswith(".map"):
                try:
                    srcs = json.loads(body).get("sources", [])
                    findings.setdefault("sourcemap-sources", set()).update(srcs)
                except Exception:
                    pass
            time.sleep(args.delay)

    merged = {k: sorted(v)[:400] for k, v in findings.items()}
    report = {"target": args.url, "page": page, "stack": stack, "assets": saved, "findings": merged}
    with open(os.path.join(args.out, "recon.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)

    lines = ["# Recon: %s" % args.url, "", "Status: %s -> %s" % (page["status"], page["final_url"]), ""]
    lines.append("Stack fingerprint: %s" % (", ".join(stack) or "none"))
    if page.get("error"):
        lines.append("Fetch error: %s" % page["error"])
    lines.append("")
    for label in sorted(merged):
        lines.append("## %s (%d)" % (label, len(merged[label])))
        for val in merged[label]:
            lines.append("- `%s`" % val)
        lines.append("")
    with open(os.path.join(args.out, "findings.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(json.dumps({
        "status": page["status"],
        "final_url": page["final_url"],
        "stack": stack,
        "assets_saved": len(saved),
        "out": args.out,
        "counts": {k: len(v) for k, v in merged.items()},
    }, indent=2))


if __name__ == "__main__":
    sys.exit(main())
