#!/usr/bin/env python3
"""Read-only MikroTik lag audit (ROS 6.x). Never writes to the router.

Usage:
  python3 audit_lag.py --config /root/mikrotik/data/setelan.json
  python3 audit_lag.py --config cfg.json --json      # only save, no summary

cfg.json: {"host": "...", "user": "...", "sandi": "...", "port": 8728, "tls": false}

Needs a RouterOS API client exposing `RouterosAPI(host, user, password, port, pakai_tls=...)`
with `.jalankan(cmd, *attrs)` (see the mikrotik-netops skill's app/routeros.py). Snapshot JSON is
written next to the config as audit-lag-<stamp>.json. Every command below is a /print or /ping.
"""
import argparse
import json
import os
import sys
import time

CMDS = {
    "resource": ("/system/resource/print", "=.proplist=cpu-load,cpu-count,free-memory,total-memory,version,board-name,uptime"),
    "dns": ("/ip/dns/print", None),
    "dns_static": ("/ip/dns/static/print", "=.proplist=name"),
    "dns_cache": ("/ip/dns/cache/print", "=.proplist=name"),
    "queues_simple": ("/queue/simple/print", "=.proplist=name,disabled"),
    "queue_types": ("/queue/type/print", None),
    "queue_tree": ("/queue/tree/print", None),
    "filter": ("/ip/firewall/filter/print", "=.proplist=chain,action,comment,disabled,protocol,dst-port,log"),
    "mangle": ("/ip/firewall/mangle/print", "=.proplist=chain,action,disabled"),
    "nat": ("/ip/firewall/nat/print", "=.proplist=chain,action,out-interface,out-interface-list,disabled"),
    "conntrack": ("/ip/firewall/connection/tracking/print", None),
    "connections": ("/ip/firewall/connection/print", "=.proplist=src-address"),
    "ether_stats": ("/interface/ethernet/print", "=.proplist=name,rx-error,tx-error,rx-drop,tx-drop"),
    "ip_settings": ("/ip/settings/print", None),
    "services": ("/ip/service/print", "=.proplist=name,port,disabled,address"),
    "ppp_profiles": ("/ppp/profile/print", "=.proplist=name,rate-limit,queue-type"),
    "ppp_active": ("/ppp/active/print", "=.proplist=name"),
    "hotspot_profiles": ("/ip/hotspot/profile/print", "=.proplist=name,login-by,http-cookie-lifetime,transparent-proxy"),
    "hotspot_active": ("/ip/hotspot/active/print", "=.proplist=user,address,bytes-in"),
    "bridge_filter": ("/interface/bridge/filter/print", "=.proplist=chain,action"),
}


def load_client():
    for p in ("/root/mikrotik", os.path.dirname(os.path.abspath(__file__))):
        if p not in sys.path:
            sys.path.insert(0, p)
    from app.routeros import RouterosAPI  # noqa: PLC0415
    return RouterosAPI


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    RouterosAPI = load_client()

    out = {"stamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with RouterosAPI(cfg["host"], cfg["user"], cfg["sandi"], cfg["port"],
                     pakai_tls=bool(cfg.get("tls"))) as r:
        for k, (cmd, attr) in CMDS.items():
            try:
                out[k] = r.jalankan(cmd, attr) if attr else r.jalankan(cmd)
            except Exception as e:  # noqa: BLE001
                out[k] = {"error": str(e)[:120]}
        # resolver health measured FROM the router, not assumed
        out["ping"] = {}
        dns = out.get("dns")
        servers = (dns[0].get("servers") if isinstance(dns, list) and dns else "") or ""
        for ip in [s.strip() for s in servers.split(",") if s.strip()]:
            try:
                res = r.jalankan("/ping", f"=address={ip}", "=count=4")
                out["ping"][ip] = [x.get("time") for x in res if isinstance(x, dict) and x.get("time")]
            except Exception as e:  # noqa: BLE001
                out["ping"][ip] = f"ERR {e}"[:60]

    path = os.path.join(os.path.dirname(os.path.abspath(a.config)), f"audit-lag-{out['stamp'].replace(':', '')}.json")
    json.dump(out, open(path, "w"), indent=1)
    print("SIMPAN", path)
    if a.json:
        return 0

    def one(key):
        v = out.get(key)
        return v[0] if isinstance(v, list) and v else v

    res, d, ct = one("resource"), one("dns"), one("conntrack")
    filt = [f for f in (out.get("filter") or []) if isinstance(f, dict)]
    print("CPU", res.get("cpu-load"), "% /", res.get("cpu-count"), "core · mem free", res.get("free-memory"))
    print("DNS servers", d.get("servers"), "| allow-remote", d.get("allow-remote-requests"),
          "| cache", d.get("cache-size"), "KiB")
    print("DNS cache entries", len(out.get("dns_cache") or []), "| ping:", out["ping"])
    print("queue simple", len(out.get("queues_simple") or []), "| tree", len(out.get("queue_tree") or []))
    print("queue types", [(t.get("name"), t.get("kind"), t.get("pfifo-limit"), t.get("pcq-limit")) for t in (out.get("queue_types") or []) if isinstance(t, dict)])
    print("filter", len(filt), "| 53 rules", [(f.get("chain"), f.get("action")) for f in filt if f.get("dst-port") == "53"],
          "| fasttrack", [f.get("disabled") for f in filt if f.get("action") == "fasttrack-connection"],
          "| log=yes", len([f for f in filt if f.get("log") == "yes"]))
    print("conntrack", {k: ct.get(k) for k in ("active-connections", "max-connections", "tcp-established-timeout", "udp-timeout")} if isinstance(ct, dict) else ct,
          "| total", len(out.get("connections") or []))
    for n in (out.get("nat") or []):
        if isinstance(n, dict) and n.get("action") == "masquerade":
            print("NAT masquerade out-interface =", n.get("out-interface"), "| out-interface-list =", n.get("out-interface-list"))
    print("services", [(s.get("name"), s.get("port"), s.get("disabled"), s.get("address")) for s in (out.get("services") or []) if isinstance(s, dict)])
    print("ppp active", len(out.get("ppp_active") or []), "| hotspot active", len(out.get("hotspot_active") or []))
    for p in (out.get("ppp_profiles") or []):
        if isinstance(p, dict) and p.get("rate-limit"):
            print("  ppp", p.get("name"), "|", p.get("rate-limit"), "| qtype", p.get("queue-type"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
