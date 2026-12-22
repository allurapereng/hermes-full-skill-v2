#!/usr/bin/env python3
"""Registri money-farm (pengganti sqlite3 CLI yang tidak ada di VPS ini).

Pemakaian: mf.py <cmd> [args]
  init
  add <domain> <name> <type> <source> <notes>
  list
  score <domain> <skor>
  status <domain> <status>
  attempt <domain> <biaya> <hasil> <outcome> <catatan>
  spend <amplop> <biaya> <catatan>
  earn <jumlah> <catatan>
  day
  report
"""
from __future__ import annotations

import os
import sqlite3
import sys

DB = os.path.expanduser("~/.hermes/skills/money-farm/registry/mf.db")

SKEMA = """
CREATE TABLE IF NOT EXISTS platforms(
  id INTEGER PRIMARY KEY, domain TEXT UNIQUE, name TEXT, type TEXT, source TEXT,
  discovered_at TEXT DEFAULT (date('now')), status TEXT DEFAULT 'candidate', score REAL,
  tier TEXT, payout_method TEXT, capital_needed REAL DEFAULT 0, auto_feas REAL, ban_risk REAL,
  kyc INTEGER DEFAULT 0, card_path TEXT, last_review TEXT, notes TEXT);
CREATE TABLE IF NOT EXISTS attempts(
  id INTEGER PRIMARY KEY, platform_id INT, started_at TEXT DEFAULT (datetime('now')), ended_at TEXT,
  cost REAL DEFAULT 0, revenue REAL DEFAULT 0, net REAL, outcome TEXT, note TEXT);
CREATE TABLE IF NOT EXISTS ledger(
  id INTEGER PRIMARY KEY, ts TEXT DEFAULT (datetime('now')), kind TEXT, amount REAL,
  platform_id INT, note TEXT);
CREATE TABLE IF NOT EXISTS budget(day TEXT PRIMARY KEY, envelope REAL, spent REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS reviews(
  id INTEGER PRIMARY KEY, platform_id INT, week TEXT, verdict TEXT, action TEXT);
"""


def sambung() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    c = sqlite3.connect(DB)
    c.executescript(SKEMA)
    c.commit()
    return c


def tampil(c: sqlite3.Connection, sql: str, params: tuple = ()) -> None:
    c.row_factory = sqlite3.Row
    baris = c.execute(sql, params).fetchall()
    if not baris:
        print("  (kosong)")
        return
    kunci = baris[0].keys()
    print("  " + " | ".join(kunci))
    for b in baris:
        print("  " + " | ".join("" if b[k] is None else str(b[k]) for k in kunci))


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    a = sys.argv[2:]
    c = sambung()
    if cmd == "init":
        print(f"DB siap: {DB}")
    elif cmd == "add":
        c.execute("INSERT OR IGNORE INTO platforms(domain,name,type,source,notes) VALUES(?,?,?,?,?)", tuple(a[:5]))
        c.commit()
        print(f"ditambah: {a[0]}")
    elif cmd == "list":
        tampil(c, "SELECT id,domain,tier,score,status FROM platforms ORDER BY score DESC")
    elif cmd == "score":
        s = float(a[1])
        tier = "A" if s >= 7 else ("B" if s >= 4.5 else "C")
        c.execute("UPDATE platforms SET score=?, tier=? WHERE domain=?", (s, tier, a[0]))
        c.commit()
        print(f"{a[0]}: skor {s} → Tier {tier}")
    elif cmd == "status":
        c.execute("UPDATE platforms SET status=? WHERE domain=?", (a[1], a[0]))
        c.commit()
        print(f"{a[0]} → status {a[1]}")
    elif cmd == "attempt":
        biaya, hasil = float(a[1]), float(a[2])
        c.execute("INSERT INTO attempts(platform_id,cost,revenue,net,outcome,note) "
                  "SELECT id,?,?,?,?,? FROM platforms WHERE domain=?", (biaya, hasil, hasil - biaya, a[3], a[4], a[0]))
        c.commit()
        print(f"percobaan dicatat: {a[0]} biaya ${biaya} hasil ${hasil} net ${hasil - biaya:.4f}")
    elif cmd == "spend":
        amplop, biaya = float(a[0]), float(a[1])
        c.execute("INSERT INTO budget(day,envelope,spent) VALUES(date('now'),?,0) "
                  "ON CONFLICT(day) DO UPDATE SET envelope=excluded.envelope", (amplop,))
        c.execute("UPDATE budget SET spent=spent+? WHERE day=date('now')", (biaya,))
        c.execute("INSERT INTO ledger(kind,amount,note) VALUES('spend',?,?)", (biaya, a[2] if len(a) > 2 else ""))
        c.commit()
        print(f"belanja dicatat: ${biaya}")
    elif cmd == "earn":
        c.execute("INSERT INTO ledger(kind,amount,note) VALUES('earn',?,?)", (float(a[0]), a[1] if len(a) > 1 else ""))
        c.commit()
        print(f"pemasukan dicatat: ${a[0]}")
    elif cmd == "day":
        tampil(c, "SELECT day,envelope,spent,envelope-spent AS sisa FROM budget WHERE day=date('now')")
    elif cmd == "report":
        tampil(c, "SELECT p.domain,COALESCE(SUM(t.cost),0) biaya,COALESCE(SUM(t.revenue),0) hasil,"
                  "COALESCE(SUM(t.revenue-t.cost),0) net FROM attempts t JOIN platforms p ON p.id=t.platform_id "
                  "GROUP BY p.domain ORDER BY net DESC")
        tampil(c, "SELECT kind,SUM(amount) jumlah FROM ledger GROUP BY kind")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
