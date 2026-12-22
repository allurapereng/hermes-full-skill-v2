#!/usr/bin/env python3
"""Pantau skor satu submission make.fun; kabari sekali; jalankan rollback bila turun.

Contoh:
  python3 pantau_skor.py --sub 01a2... --baseline 98.1660 \
      --rollback "bash /root/makefun/kirim-A.sh" --chat 1413126031 \
      --state /root/makefun/pantau.json --stop /root/makefun/PANTAU-STOP

Dijalankan berulang (PM2 loop 5 menit). Keluar tanpa efek bila skor belum ada.
"""
import argparse
import json
import os
import subprocess
import time
import urllib.parse
import urllib.request


class Args(argparse.Namespace):
    pass


def get_args():
    p = argparse.ArgumentParser()
    p.add_argument("--sub", required=True, help="submission id")
    p.add_argument("--baseline", type=float, required=True, help="skor terbaik kita, dalam persen")
    p.add_argument("--rollback", default="", help="perintah shell yang mengirim versi A")
    p.add_argument("--chat", default="", help="chat_id Telegram")
    p.add_argument("--state", default="~/.hermes/cache/pantau-skor.json")
    p.add_argument("--stop", default="~/.hermes/cache/PANTAU-SKOR-STOP")
    p.add_argument("--creds", default="/root/makefun/kredensial.json", help="json dengan api_key")
    p.add_argument("--env", default="/root/solscan/.env", help="berkas berisi BOT_TOKEN")
    return p.parse_args(namespace=Args())


def bot_token(path):
    try:
        for line in open(path, errors="ignore"):
            if "BOT_TOKEN" in line:
                return line.split("=", 1)[-1].split()[-1].strip('"').strip("'")
    except OSError:
        pass
    return ""


def telegram(token, chat, text):
    if not (token and chat):
        print("telegram dilewati (token/chat kosong)")
        return
    data = urllib.parse.urlencode({"chat_id": chat, "text": text, "parse_mode": "HTML"}).encode()
    try:
        urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data, timeout=20)
        print("terkirim")
    except Exception as e:  # noqa: BLE001
        print("gagal kirim:", str(e)[:80])


def submission(sub, creds):
    key = json.load(open(creds))["api_key"]
    req = urllib.request.Request(
        f"https://make.fun/api/submissions/{sub}", headers={"Authorization": "Bearer " + key}
    )
    return json.load(urllib.request.urlopen(req, timeout=40))


def main():
    a = get_args()
    state_path = os.path.expanduser(a.state)
    if os.path.exists(os.path.expanduser(a.stop)):
        print("saklar berhenti aktif")
        return
    st = json.load(open(state_path)) if os.path.exists(state_path) else {}
    if st.get("selesai"):
        print("sudah selesai")
        return

    try:
        d = submission(a.sub, a.creds)
    except Exception as e:  # noqa: BLE001
        print("api err:", str(e)[:80])
        return

    judge = None
    for s in d.get("scores") or []:
        j = (s.get("performance") or {}).get("judge") or {}
        if j.get("win_rate_micro"):
            judge = j
    if not judge:
        print("status", d.get("status"), "- skor belum ada")
        return

    wr = judge["win_rate_micro"] / 10000.0
    se = (judge.get("se_micro") or 0) / 10000.0
    turun = wr < a.baseline
    st.update({"skor": round(wr, 4), "se": round(se, 4), "wins": judge.get("wins"),
               "losses": judge.get("losses"), "turun": turun, "ts": int(time.time())})

    if not st.get("dikabari"):
        telegram(bot_token(a.env), a.chat,
                 f"{'🔴' if turun else '🟢'} <b>skor keluar</b>\n"
                 f"entri: <b>{wr:.4f}%</b> (se {se:.2f}) · {judge.get('wins')} menang / {judge.get('losses')} kalah\n"
                 f"baseline {a.baseline:.4f}% → {'TURUN' if turun else 'NAIK'} {wr - a.baseline:+.4f}")
        st["dikabari"] = True

    if turun and a.rollback and not st.get("rollback_dijalankan"):
        print("turun → rollback")
        r = subprocess.run(a.rollback, shell=True, capture_output=True, text=True, timeout=1800)
        tail = ((r.stdout or "") + (r.stderr or ""))[-1200:]
        st["rollback_dijalankan"] = True
        st["rollback_out"] = tail
        telegram(bot_token(a.env), a.chat,
                 "📤 <b>versi A dikirim</b> karena B turun.\n<pre>" + tail[-500:].replace("<", "&lt;") + "</pre>")

    st["selesai"] = bool(st.get("rollback_dijalankan")) or not turun
    json.dump(st, open(state_path, "w"), indent=1)
    print(json.dumps(st, ensure_ascii=False)[:400])


if __name__ == "__main__":
    main()
