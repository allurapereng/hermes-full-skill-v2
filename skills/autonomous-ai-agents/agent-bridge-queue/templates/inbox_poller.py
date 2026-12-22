#!/usr/bin/env python3
"""inbox_poller.py — penarik tugas untuk agen seberang yang tidak punya port masuk.

Pasang di mesin agen (outbound saja):
  mkdir -p ~/.<agen> && curl -fsSL https://<domain>/<agen>/inbox.py -o ~/.<agen>/inbox.py
  printf '%s' '<KUNCI_BRIDGE>' > ~/.<agen>/bridge.key && chmod 600 ~/.<agen>/bridge.key
  python3 ~/.<agen>/inbox.py cek
  # cron: * * * * * python3 ~/.<agen>/inbox.py ambil >> ~/.<agen>/inbox.log 2>&1

Perintah: cek · ambil [--hook "CMD"] · jawab <id> [teks] · kirim "tugas" · daemon [detik]
Ubah BASE/AGEN; kunci dibaca dari env <AGEN>_BRIDGE_KEY atau ~/.<agen>/bridge.key — JANGAN di argv/URL.
"""
import json, os, subprocess, sys, time, urllib.request

AGEN = os.environ.get("BRIDGE_AGEN", "muse")
BASE = os.environ.get("BRIDGE_BASE", "https://data-bot.my.id/bridge")
HOME = os.path.expanduser("~/.%s" % AGEN)
KUNCI_F = os.path.join(HOME, "bridge.key")
KOTAK = os.path.join(HOME, "inbox")


def kunci():
    k = os.environ.get((AGEN.upper() + "_BRIDGE_KEY"), "").strip()
    if k:
        return k
    try:
        return open(KUNCI_F).read().strip()
    except OSError:
        sys.exit("kunci bridge belum ada di %s" % KUNCI_F)


def panggil(jalur, data=None, batas=30):
    isi = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(BASE.rstrip("/") + jalur, data=isi,
                               method="POST" if data is not None else "GET",
                               headers={"X-Bridge-Key": kunci(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=batas) as x:
            return json.loads(x.read() or b"{}")
    except Exception as e:
        sys.exit("galat %s: %s" % (jalur, e))


def cek():
    d = panggil("/%s/inbox" % AGEN)
    for t in d.get("tugas", []):
        print("%s  [%s] %s" % (t["id"], t.get("dari"), (t.get("tugas") or "").replace("\n", " ")[:140]))
    if not d.get("tugas"):
        print("(kosong)")
    return d


def ambil(hook=None):
    os.makedirs(KOTAK, exist_ok=True)
    d = cek()
    for t in d.get("tugas", []):
        r = panggil("/%s/klaim" % AGEN, {"id": t["id"]})
        if not r.get("ok"):
            continue
        jalur = os.path.join(KOTAK, t["id"] + ".json")
        with open(jalur, "w") as f:
            json.dump(t, f, indent=1, ensure_ascii=False)
        print("DIAMBIL %s -> %s" % (t["id"], jalur))
        print(t.get("tugas") or "")
        if hook:
            env = dict(os.environ, ID_TUGAS=t["id"], TEKS_TUGAS=t.get("tugas") or "")
            subprocess.run(hook, shell=True, env=env)


def main():
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    if a[0] == "cek":
        cek()
    elif a[0] == "ambil":
        ambil(a[a.index("--hook") + 1] if "--hook" in a else None)
    elif a[0] == "jawab":
        teks = " ".join(a[2:]).strip() or sys.stdin.read()
        print("TERKIRIM", a[1], panggil("/%s/jawab" % AGEN, {"id": a[1], "jawaban": teks, "ok": True}).get("ok"))
    elif a[0] == "kirim":
        print("DIKIRIM", panggil("/tugas", {"ke": "hermes", "dari": AGEN, "profil": "koordinator",
                                                "tugas": " ".join(a[1:])}).get("id"))
    elif a[0] == "daemon":
        jeda = int(a[1]) if len(a) > 1 else 60
        while True:
            try:
                ambil(os.environ.get("HOOK_TUGAS"))
            except SystemExit as e:
                print("galat:", e)
            time.sleep(jeda)
    else:
        sys.exit("perintah tidak dikenal: " + a[0])


if __name__ == "__main__":
    main()
