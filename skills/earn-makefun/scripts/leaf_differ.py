#!/usr/bin/env python3
"""leaf_differ.py — bandingkan implementasi leaf (Node) dengan biner acuan (jq) per kasus.

Dipakai saat desk membalas `test_failed` dengan hitungan parsial: angka itu tidak menyebut kasus mana,
jadi cari sendiri dengan membandingkan keluaran pada matriks (filter x input).

    python3 leaf_differ.py --filters /tmp/filters.json --values /tmp/values.json \
        --module /root/makefun/spec-jq/src/index.js --ref /tmp/jq182

filters.json : ["add", "any(. > 1)", "range(1;4)"]        (daftar string filter)
values.json  : [null, 1, [1,2], {"a":1}]                    (daftar nilai input JSON)

Keluaran: baris MISMATCH per kasus (filter, input, jq vs kita) + ringkasan `kasus N | beda M`.
Semua kasus dicetak dengan INPUT yang tidak bisa meledak (tanpa repeat/modulo besar) — jaga nilai uji kecil.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys

NODE_HARNESS = """
import { readFileSync } from 'node:fs';
import { jq } from process.argv[1];
const filters = JSON.parse(process.argv[2]);
const values = JSON.parse(process.argv[3]);
const out = [];
for (const f of filters) {
  for (const v of values) {
    try { out.push({ ok: [...jq(f, v)] }); }
    catch (e) { out.push({ err: String(e.value ?? e.message) }); }
  }
}
process.stdout.write(JSON.stringify(out));
"""


def run_ours(node: str, module: str, filters: list, values: list) -> list:
    proc = subprocess.run(
        [node, "--input-type=module", "-e", NODE_HARNESS, module, json.dumps(filters), json.dumps(values)],
        capture_output=True, text=True, timeout=600,
    )
    if not proc.stdout:
        sys.exit("node gagal: " + proc.stderr[-800:])
    return json.loads(proc.stdout)


def run_ref(binary: str, flt: str, value) -> list | dict:
    proc = subprocess.run([binary, "-c", flt], input=json.dumps(value), capture_output=True, text=True, timeout=60)
    if proc.returncode == 0:
        return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    message = ""
    for line in proc.stderr.splitlines():
        if "jq: error" in line:
            message = line.split("): ", 1)[-1].strip()
            break
    return {"err": message}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--filters", required=True)
    ap.add_argument("--values", required=True)
    ap.add_argument("--module", required=True, help="path src/index.js kampanye")
    ap.add_argument("--ref", default="/tmp/jq182", help="biner acuan versi target")
    ap.add_argument("--node", default="/root/.hermes/tools/node-26.7.0-linux-x64/bin/node")
    args = ap.parse_args()

    filters = json.load(open(args.filters))
    values = json.load(open(args.values))
    ours = run_ours(args.node, args.module, filters, values)

    total = bad = 0
    i = 0
    for flt in filters:
        for value in values:
            total += 1
            ref = run_ref(args.ref, flt, value)
            got = ours[i] if i < len(ours) else {"err": "<tidak ada>"}
            i += 1
            if "ok" in got:
                same = isinstance(ref, list) and ref == got["ok"]
            else:
                same = isinstance(ref, dict) and ref.get("err", "") == got.get("err", "")
            if not same:
                bad += 1
                print(f"MISMATCH {flt}  in={json.dumps(value)[:40]}")
                print(f"   jq  : {json.dumps(ref)[:160]}")
                print(f"   kita: {json.dumps(got)[:160]}")
    print(f"kasus {total} | beda {bad}")
    return 0 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
