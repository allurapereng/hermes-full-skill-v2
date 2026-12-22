#!/usr/bin/env python3
"""SCAN KONTRAK — siapkan hunt bug kontrak untuk program yang MEMBAYAR.

Langkah: alamat+chain -> sumber terverifikasi (Sourcify) -> slither (bila ada sumber) -> pola berbahaya
-> daftar kandidat ber-file:line, siap masuk gerbang PoC.

  python3 contract_scan.py --chain 8453 --addr 0x...  [--repo /path/klon]
  python3 contract_scan.py --chain 8453 --addr 0x... --pola-saja

Catatan: ini ALAT TRIASE, bukan exploit. PoC wajib di lokasi/fork sendiri (forge/anvil), tidak pernah ke kontrak hidup.
"""
import argparse, json, os, re, subprocess, sys, time, urllib.error, urllib.request
from pathlib import Path

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0", "Accept": "application/json"}
D = Path("/root/ladang-dana")
KELUARAN = D / "KONTRAK-KANDIDAT.jsonl"

POLA = {
    "withdraw-tanpa-guard": r"function\s+\w*(withdraw|claim|sweep|rescue|drain|emergencyWithdraw)\w*\s*\([^)]*\)[^{]*(?!onlyOwner|onlyRole|onlyGovernance|onlyAdmin|onlyKeeper|requiresAuth|auth\b|restricted\b|require\s*\(\s*msg\.sender)",
    "delegatecall-seterima-input": r"delegatecall\s*\(",
    "selfdestruct": r"selfdestruct\s*\(",
    "init-tanpa-penjaga": r"function\s+(initialize|init)\s*\([^)]*\)[^{]*\{[^}]{0,400}(?!initializer|onlyOwner|reinitializer|require\s*\(_initialized)",
    "oracle-harga-mentah": r"latestAnswer\s*\(|\.getPrice\(\)|slot0\s*\(",
    "transfer-tanpa-cek-balasan": r"\.transfer\s*\([^)]*\)\s*;",
    "rounding-dibulatkan-bawah": r"\/\s*1e\d+|\/\s*10\s*\*\*",
    "upgrade-tanpa-guard": r"function\s+upgradeTo\w*\s*\([^)]*\)[^{]*(?!onlyOwner|onlyRole|onlyProxy)",
    "timestamp-penentu": r"block\.timestamp\s*[<>=]",
}


def get(u, t=25, maks=400000):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t)
        return r.status, r.read(maks).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return 0, type(e).__name__


def sumber_sourcify(chain, addr):
    """Sourcify API v1 SUDAH DIHAPUS (404). Jalur hidup: v2 fields=all (mengembalikan sources[].content)."""
    u = f"https://sourcify.dev/server/v2/contract/{chain}/{addr}?fields=all"
    k, b = get(u, t=40, maks=8_000_000)
    if k != 200:
        return None, None
    try:
        d = json.loads(b)
    except Exception:
        return None, None
    src = d.get("sources") or {}
    if not src:
        return None, None
    jenis = "full_match" if str(d.get("match") or d.get("runtimeMatch")) == "match" else "partial_match"
    return jenis, json.dumps({"sources": {n: {"content": (v or {}).get("content", "")} for n, v in src.items()},
                              "proxyResolution": d.get("proxyResolution")})


def slither(target):
    try:
        r = subprocess.run(["slither", target, "--json", "-"], capture_output=True, text=True, timeout=900)
        out = r.stdout or ""
        i = out.find("{")
        if i >= 0:
            d = json.loads(out[i:])
            det = d.get("results", {}).get("detectors", [])
            return [{"cek": x.get("check"), "dampak": x.get("impact"),
                     "keyakinan": x.get("confidence"), "deskripsi": (x.get("description") or "")[:300]}
                    for x in det]
    except Exception as e:
        return [{"cek": "slither-gagal", "dampak": "-", "keyakinan": "-", "deskripsi": str(e)[:120]}]
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chain", required=True)
    ap.add_argument("--addr", required=True)
    ap.add_argument("--repo")
    ap.add_argument("--pola-saja", action="store_true")
    a = ap.parse_args()
    jenis, meta = sumber_sourcify(a.chain, a.addr)
    print(f"=== SCAN KONTRAK {a.addr} (chain {a.chain}) ===")
    print(f"  Sourcify: {'TIDAK ADA' if jenis is None else jenis + ' (metadata ' + str(len(meta)) + ' B)'}")
    target = a.repo
    if jenis and not a.repo:
        target = str(D / "kontrak-kerja" / f"{a.chain}-{a.addr}")
        Path(target).mkdir(parents=True, exist_ok=True)
        for f in Path(target).glob("*"):
            f.unlink()
        (Path(target) / "metadata.json").write_text(meta)
        try:
            isi = json.loads(meta)
            n = 0
            for nama, v in (isi.get("sources") or {}).items():
                f = Path(target) / nama.replace("../", "_")
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text((v or {}).get("content", ""))
                n += 1
            print(f"  sumber ditulis: {n} berkas · proxy: {json.dumps((isi.get('proxyResolution') or {}))[:120]}")
        except Exception as e:
            print("  gagal menulis sumber:", e)
    kandidat = []
    cakupan = list(Path(target).rglob("*.sol")) if target else []
    if cakupan:
        for p in cakupan[:400]:
            teks = p.read_text(errors="replace")
            for nama, pola in POLA.items():
                for m in re.finditer(pola, teks, re.S | re.I):
                    baris = teks[:m.start()].count("\n") + 1
                    kandidat.append({"file": str(p.relative_to(target)), "baris": baris, "pola": nama,
                                     "cuplik": re.sub(r"\s+", " ", m.group(0))[:160]})
    if not a.pola_saja and target and cakupan:
        print("  menjalankan slither…")
        for d in slither(target):
            kandidat.append({"file": "slither", "baris": 0, "pola": d["cek"],
                             "cuplik": f"{d['dampak']}/{d['keyakinan']}: {d['deskripsi']}"})
    waktu = int(time.time())
    with KELUARAN.open("a") as f:
        for k2 in kandidat:
            f.write(json.dumps({"chain": a.chain, "alamat": a.addr, "ambil": waktu, **k2}, ensure_ascii=False) + "\n")
    print(f"  kandidat: {len(kandidat)}")
    for k2 in kandidat[:20]:
        print(f"     [{k2['pola']}] {k2['file']}:{k2['baris']} · {k2['cuplik'][:110]}")
    print("  GERBANG: kandidat hanya jadi temuan bila (1) masuk scope program yang membayar, "
          "(2) bisa dibuat PoC di fork/lokal, (3) ada kehilangan terukur.")
    if not cakupan:
        print("  CATATAN JUJUR: sumber .sol tidak tersedia di sini — pakai --repo <klon repo program> "
              "atau unduh sumber dari Sourcify/explorer sebelum menyimpulkan apa pun.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
