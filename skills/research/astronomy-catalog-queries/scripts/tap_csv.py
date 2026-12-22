#!/usr/bin/env python3
"""Query a TAP service for CSV rows (stdlib only, with retries and error detection).

Usage:
  tap_csv.py --query "SELECT TOP 5 measid FROM nsc_dr2.meas"
  tap_csv.py --query-file q.adql -o cache/raw-tile-night.csv
  tap_csv.py --query "SELECT ..." --base https://datalab.noirlab.edu/tap --timeout 420 --tries 6

Exit codes: 0 rows returned, 2 service refused/errored after all tries.
For many small boxes against a saturated service, do NOT loop this per target:
issue one padded bounding-box query per natural group and slice locally
(see references/data-lab-tap.md, "pola fan-in").
"""
import argparse
import sys
import time
import urllib.parse
import urllib.request

DEFAULT_BASE = "https://datalab.noirlab.edu/tap"
UA = "tap-csv/1.0 (public-data query)"


def run(query, base=DEFAULT_BASE, timeout=300, tries=6, gap=6, log=print):
    """POST a sync ADQL query, return the CSV text. Raises RuntimeError after `tries`."""
    body = urllib.parse.urlencode(
        {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}
    ).encode()
    last = None
    for i in range(1, tries + 1):
        try:
            req = urllib.request.Request(base + "/sync", data=body,
                                         headers={"User-Agent": UA})
            out = urllib.request.urlopen(req, timeout=timeout).read().decode("utf-8", "replace")
            if 'QUERY_STATUS' in out and 'value="ERROR"' in out:
                last = out[out.find('value="ERROR">') + 14:][:160].strip()
                log("try %d/%d tap error: %s" % (i, tries, last[:120]))
            else:
                return out
        except Exception as exc:  # noqa: BLE001 - report raw cause, keep retrying
            last = "%s: %s" % (type(exc).__name__, exc)
            log("try %d/%d %s" % (i, tries, str(last)[:120]))
        if i < tries:
            time.sleep(gap)
    raise RuntimeError("TAP refused after %d tries: %s" % (tries, str(last)[:200]))


def main(argv=None):
    ap = argparse.ArgumentParser(description="TAP ADQL -> CSV with retries")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--query", help="ADQL text")
    src.add_argument("--query-file", help="file containing the ADQL text")
    ap.add_argument("--base", default=DEFAULT_BASE)
    ap.add_argument("-o", "--out", help="write CSV here (default: stdout)")
    ap.add_argument("--timeout", type=int, default=300, help="per-try timeout seconds")
    ap.add_argument("--tries", type=int, default=6)
    ap.add_argument("--gap", type=int, default=6, help="seconds between tries")
    args = ap.parse_args(argv)

    query = args.query if args.query else open(args.query_file).read().strip()
    try:
        csv_text = run(query, base=args.base, timeout=args.timeout,
                       tries=args.tries, gap=args.gap)
    except RuntimeError as exc:
        print("FAILED: %s" % exc, file=sys.stderr)
        return 2

    rows = max(0, len(csv_text.rstrip("\n").split("\n")) - 1)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(csv_text.replace("\r", ""))
        print("wrote %s (%d rows)" % (args.out, rows))
    else:
        sys.stdout.write(csv_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
