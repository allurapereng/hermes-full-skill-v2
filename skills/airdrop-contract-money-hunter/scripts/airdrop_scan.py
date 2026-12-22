#!/usr/bin/env python3
"""PANEN AIRDROP — cek reward/airdrop yang jadi hak alamat kita (bukan milik orang lain).

Sumber terverifikasi hidup dari VPS ini:
  - Merkl: GET https://api.merkl.xyz/v3/rewards?user=<alamat>  (per kampanye; {} = tidak ada)
  - Discovery: RSS https://airdrops.io/feed/

Cara pakai:
  python3 airdrop_scan.py                 # pakai daftar alamat bawaan
  python3 airdrop_scan.py --alamat 0x.. [--alamat 0x..]
  python3 airdrop_scan.py --geledah      # sekalian tarik daftar airdrop baru dari RSS

Keluaran: AIRDROP-HASIL.jsonl + ringkasan di layar (+ Telegram bila ada reward > 0).
"""
import argparse, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

D = Path("/root/ladang-dana")
KELUARAN = D / "AIRDROP-HASIL.jsonl"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0", "Accept": "application/json"}
ALAMAT_BAWAAN = [
    "0x40019aeB0eD55914aa25429160a40691507434a0",   # taskmarket worker
    "0xD29314496D1026c9e1b545705A57f26889905828",   # wallet EVM kita (14 Des)
    "0xf79b9b25240e5994e34792c922cdbc5b75513dce",   # agentic wallet operator
]


def get(u, t=25, maks=300000, jeda=1.0):
    """GET dengan pace + backoff 429 (Merkl membatasi laju)."""
    for percobaan in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
            return r.status, r.read(maks).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(20 + percobaan * 15)
                continue
            return e.code, ""
        except Exception as e:
            if percobaan == 3:
                return 0, type(e).__name__
            time.sleep(3)
    return 429, ""


def merkl(alamat):
    k, b = get(f"https://api.merkl.xyz/v3/rewards?user={alamat}")
    if k != 200:
        return {"http": k, "ada": None, "kampanye": 0, "reward": []}
    try:
        d = json.loads(b)
    except Exception:
        return {"http": k, "ada": None, "kampanye": 0, "reward": [], "catatan": "respons bukan JSON"}
    kampanye, baris = 0, []
    if isinstance(d, dict):
        for chain, isi in d.items():
            for tipe, nilai in (isi or {}).items() if isinstance(isi, dict) else []:
                for item in (nilai if isinstance(nilai, list) else [nilai]):
                    if not isinstance(item, dict):
                        continue
                    kampanye += 1
                    amt = item.get("amount") or item.get("claimable") or item.get("unclaimed") or 0
                    baris.append({"chain": chain, "jenis": tipe,
                                  "id": (item.get("campaignId") or item.get("id")),
                                  "token": item.get("token") or item.get("symbol"),
                                  "amount_raw": amt,
                                  "claimable": item.get("claimable")})
    return {"http": k, "ada": bool(baris), "kampanye": kampanye, "reward": baris}


def geledah_rss(maks=40):
    k, b = get("https://airdrops.io/feed/", maks=800000)
    if k != 200:
        return {"http": k, "item": []}
    judul = re.findall(r"<title><!\[CDATA\[(.*?)\]\]></title>|<title>(.*?)</title>", b)
    link = re.findall(r"<link>(https?://[^<]+)</link>", b)
    out = []
    for i, (a, bb) in enumerate(judul[:maks]):
        t = (a or bb or "").strip()
        if not t or t.lower().startswith("airdrops.io"):
            continue
        out.append({"judul": t, "link": link[i] if i < len(link) else None})
    return {"http": k, "item": out}


def telegram(p):
    try:
        env = Path("/root/.hermes/.env").read_text(errors="replace")
        tok = None
        for l in env.split("\n"):
            if l.startswith("TELEGRAM_BOT_TOKEN"):
                tok = l.split("=", 1)[-1].strip() if "=" in l else l.split()[-1].strip()
                break
        if not tok:
            return False
        body = urllib.parse.urlencode({"chat_id": "1413126031", "text": p,
                                       "disable_web_page_preview": "true"}).encode()
        urllib.request.urlopen(urllib.request.Request(
            f"https://api.telegram.org/bot{tok}/sendMessage", data=body), timeout=20).read()
        return True
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--alamat", action="append", default=[])
    ap.add_argument("--geledah", action="store_true")
    a = ap.parse_args()
    alamat = a.alamat or ALAMAT_BAWAAN
    print(f"=== PANEN AIRDROP · {len(alamat)} alamat (milik kita saja) ===")
    hasil, ada = [], False
    for ad in alamat:
        m = merkl(ad)
        waktu = int(time.time())
        for r in m["reward"]:
            hasil.append({"alamat": ad, "sumber": "merkl", "ambil": waktu, **r})
        print(f"  {ad[:14]}… merkl HTTP {m['http']} · kampanye {m['kampanye']} · reward {len(m['reward'])}")
        if m["ada"]:
            ada = True
        time.sleep(1.2)
    if a.geledah:
        g = geledah_rss()
        print(f"  airdrops.io RSS HTTP {g['http']} · {len(g['item'])} airdrop terdaftar")
        for it in g["item"][:12]:
            print(f"     • {it['judul'][:78]}")
    with KELUARAN.open("a") as f:
        for r in hasil:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"=== selesai · reward tercatat: {len(hasil)} (baris ditulis ke {KELUARAN.name}) ===")
    if ada:
        telegram("💧 AIRDROP: ada reward belum diklaim di wallet kita — "
                  + ", ".join(sorted({r['alamat'][:10] for r in hasil})))
    return 0


if __name__ == "__main__":
    sys.exit(main())
