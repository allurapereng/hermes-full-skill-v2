#!/usr/bin/env python3
"""Uji cepat daftar proxy: IP keluar, tipe ASN (hosting/proxy), MITM TLS.
Pakai: uji_proxy.py <file-daftar|socks5://ip:port> [maks] [--pekerja N]
"""
import sys, json, subprocess, concurrent.futures as cf


def curl(args, t=12):
    try:
        p = subprocess.run(["curl", "-sS", "--max-time", str(t)] + args, capture_output=True, text=True)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except Exception as e:
        return 1, "", str(e)


def uji(px, t=10):
    raw = px.split("//")[-1]
    rc, ip, err = curl(["-x", px, "https://api.ipify.org"], t)
    if rc != 0 or not ip:
        reason = "MITM" if rc == 60 or "certificate" in err.lower() else f"gagal({rc})"
        return {"proxy": px, "ok": False, "sebab": reason}
    q = subprocess.run(["curl", "-sS", "--max-time", "10",
                        f"http://ip-api.com/json/{ip}?fields=country,as,isp,proxy,hosting"],
                       capture_output=True, text=True).stdout
    try:
        d = json.loads(q)
    except Exception:
        d = {}
    return {"proxy": px, "ok": True, "ip": ip, "country": d.get("country"),
            "asn": d.get("as"), "isp": d.get("isp", "")[:28],
            "hosting": d.get("hosting"), "flag_proxy": d.get("proxy"),
            "kelas": "residential" if d.get("hosting") is False else "datacenter"}


if __name__ == "__main__":
    arg = sys.argv[1]
    maks = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 50
    pekerja = 8
    if "--pekerja" in sys.argv:
        pekerja = int(sys.argv[sys.argv.index("--pekerja") + 1])
    daftar = [arg] if "://" in arg else [l.strip() for l in open(arg) if l.strip()][:maks]
    with cf.ThreadPoolExecutor(pekerja) as ex:
        for r in ex.map(uji, daftar):
            print(json.dumps(r))
