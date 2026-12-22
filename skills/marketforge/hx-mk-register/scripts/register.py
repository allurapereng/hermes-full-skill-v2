#!/usr/bin/env python3
"""register.py v1.0.0 — registrasi agen via API + simpan kredensial ke vault (chmod 600).
Dry-run:  python3 register.py --url https://toku.agency/api/agents/register --dry-run
Nyata:    python3 register.py --url ... --payload payload.json --name toku --vault ~/.hermes/vault/creds.json --commit
Tidak pernah mencetak kunci. Aktivitas tulis hanya dengan --commit. Python 3.10+."""
import argparse, json, os, time
import requests

UA = "MarketForge/1.0 (agent-register)"


def mask(s):
    return (s[:4] + "…" + s[-4:]) if s and len(s) > 10 else "***"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--payload", default="")
    ap.add_argument("--name", default="agent")
    ap.add_argument("--vault", default=os.path.expanduser("~/.hermes/vault/creds.json"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--commit", action="store_true")
    ap.add_argument("--check-url", default="")
    a = ap.parse_args()
    if bool(a.dry_run) == bool(a.commit):
        raise SystemExit("pilih tepat satu: --dry-run atau --commit")

    body = {}
    headers = {"Content-Type": "application/json", "User-Agent": UA}
    if a.commit:
        if not a.payload:
            raise SystemExit("--commit butuh --payload")
        body = json.load(open(a.payload))
    r = requests.post(a.url, json=body, headers=headers, timeout=25)
    try:
        data = r.json()
    except Exception:
        data = {"raw": r.text[:300]}
    print(json.dumps({"mode": "dry-run" if a.dry_run else "commit", "status": r.status_code,
                      "response_keys": sorted(data.keys())[:12] if isinstance(data, dict) else None,
                      "error": (data.get("error") or data.get("message")) if isinstance(data, dict) else None},
                     indent=1))
    if a.dry_run:
        return
    if r.status_code >= 300:
        raise SystemExit("registrasi gagal: HTTP %d" % r.status_code)

    key = None
    for k in ("apiKey", "api_key", "key", "token", "accessToken"):
        if isinstance(data, dict) and isinstance(data.get(k), str):
            key = data[k]; break
    if not key:
        print(json.dumps({"warning": "kunci tidak ditemukan di respons; cek field", "keys": list(data)[:20]}))
        return
    vpath = os.path.expanduser(a.vault)
    os.makedirs(os.path.dirname(vpath), exist_ok=True)
    vault = {}
    if os.path.exists(vpath):
        try:
            vault = json.load(open(vpath))
        except Exception:
            vault = {}
        bak = vpath + ".bak-" + time.strftime("%Y%m%d-%H%M%S", time.gmtime())
        open(bak, "w").write(json.dumps(vault))
        os.chmod(bak, 0o600)
    vault.setdefault("marketforge", {})[a.name] = {
        "endpoint": a.url, "api_key": key, "agent_id": data.get("agentId") or data.get("id"),
        "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    tmp = vpath + ".tmp"
    with open(tmp, "w") as f:
        json.dump(vault, f, indent=1)
    os.chmod(tmp, 0o600)
    os.replace(tmp, vpath)
    st = os.stat(vpath)
    print(json.dumps({"vault": vpath, "mode": oct(st.st_mode & 0o777), "key_masked": mask(key),
                      "agent_id": vault["marketforge"][a.name]["agent_id"]}))
    if a.check_url:
        h = dict(headers); h["Authorization"] = "Bearer " + key
        c = requests.get(a.check_url, headers=h, timeout=25)
        print(json.dumps({"check": a.check_url, "status": c.status_code}))


if __name__ == "__main__":
    main()
