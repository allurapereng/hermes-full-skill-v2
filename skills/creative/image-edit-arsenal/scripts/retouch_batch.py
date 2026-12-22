#!/usr/bin/env python3
"""retouch_batch.py — upscale + pertajam + lapor metrik (PSNR & acutance), CPU-only.

Resep yang paling sering diminta dan paling aman: perbesar 2x (LANCZOS), pertajam
(UnsharpMask), lalu CETAK metrik supaya klaim kualitas tidak dikarang. Asli tidak
pernah ditimpa (semua keluaran ke --out).

Contoh:
  /root/hermes3d/venv/bin/python retouch_batch.py --in foto.jpg --scale 2 --out hasil/
  /root/hermes3d/venv/bin/python retouch_batch.py --in ./in --scale 2 --out ./out --quality 92
  # mode cutout PNG transparan: pertahankan alpha, jangan di-sharpen di tepi alpha
  /root/hermes3d/venv/bin/python retouch_batch.py --in cutout.png --out hasil/ --alpha

Interpretasi angka:
  - acutance = rata-rata |gradien luma| (Sobel-like, tanpa scipy). Naik = lebih tajam.
  - PSNR di sini membandingkan hasil-akhir vs upscale-LANCZOS polos (tanpa sharpen).
    PSNR 30-40 dB = sharpening wajar; <28 dB = halo berlebihan, turunkan percent.
"""
import os
import sys
import time
import glob
import json
import argparse
import hashlib
import numpy as np
from PIL import Image, ImageFilter

SUPPORTED = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff")


def sha256(path, nbytes=1 << 16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(nbytes), b""):
            h.update(b)
    return h.hexdigest()


def acutance(im):
    g = np.asarray(im.convert("L"), dtype=np.float32)
    gx = np.abs(np.diff(g, axis=1))[:-1, :]
    gy = np.abs(np.diff(g, axis=0))[:, :-1]
    return float((gx.mean() + gy.mean()) / 2.0)


def psnr(a, b):
    a = np.asarray(a, dtype=np.float32)
    b = np.asarray(b, dtype=np.float32)
    mse = float(((a - b) ** 2).mean())
    return 99.0 if mse == 0 else 10.0 * np.log10(255.0 ** 2 / mse)


def sharpen(im, radius, percent, threshold):
    """Sharpen luma/chroma; kalau RGBA, jangan sentuh kanal alpha."""
    if im.mode == "RGBA":
        r, g, b, a = im.split()
        rgb = Image.merge("RGB", (r, g, b)).filter(
            ImageFilter.UnsharpMask(radius, percent, threshold))
        r, g, b = rgb.split()
        return Image.merge("RGBA", (r, g, b, a))
    return im.filter(ImageFilter.UnsharpMask(radius, percent, threshold))


def collect(src):
    if os.path.isdir(src):
        files = []
        for ext in SUPPORTED:
            files += glob.glob(os.path.join(src, "*" + ext))
            files += glob.glob(os.path.join(src, "*" + ext.upper()))
        return sorted(set(files))
    return [src]


def process(path, outdir, scale, radius, percent, threshold, quality, alpha):
    t = time.time()
    im = Image.open(path)
    im = im.convert("RGBA") if alpha else im.convert("RGB")
    base = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    up = sharpen(base, radius, percent, threshold)
    stem = os.path.splitext(os.path.basename(path))[0]
    ext = ".png" if (alpha or path.lower().endswith(".png")) else ".jpg"
    out = os.path.join(outdir, f"{stem}-{scale}x{ext}")
    if ext == ".jpg":
        up.convert("RGB").save(out, quality=quality, subsampling=0, optimize=True)
    else:
        up.save(out, optimize=(up.mode != "RGBA"))
    dt = time.time() - t
    # verifikasi: buka ulang, jangan percaya objek memori
    chk = Image.open(out)
    # acutance dibandingkan pada RESOLUSI SAMA: LANCZOS-2x vs hasil-sharpen-2x
    # (metrik tepi tidak sebanding antar resolusi -> jangan bandingkan sumber vs 2x)
    ac_base = acutance(base)
    ac_up = acutance(up)
    rec = {
        "file": os.path.basename(path),
        "out": out,
        "src_px": list(im.size),
        "out_px": list(chk.size),
        "mode": chk.mode,
        "bytes_before": os.path.getsize(path),
        "bytes_after": os.path.getsize(out),
        "acutance_lanczos": round(ac_base, 3),
        "acutance_sharpened": round(ac_up, 3),
        "acutance_gain_pct": round((ac_up / ac_base - 1.0) * 100.0, 1) if ac_base else 0.0,
        "psnr_vs_lanczos_db": round(psnr(base, up), 2),
        "seconds": round(dt, 3),
        "sha256_after": sha256(out)[:16],
    }
    if chk.mode == "RGBA":
        rec["alpha_extrema"] = list(chk.getchannel("A").getextrema())
    return rec


def main():
    ap = argparse.ArgumentParser(description="Upscale + sharpen + metrics (CPU).")
    ap.add_argument("--in", dest="src", required=True, help="berkas atau folder masukan")
    ap.add_argument("--out", dest="out", required=True, help="folder keluaran (dibuat bila absen)")
    ap.add_argument("--scale", type=int, default=2, help="faktor perbesaran (default 2)")
    ap.add_argument("--radius", type=float, default=1.6)
    ap.add_argument("--percent", type=float, default=120, help="kekuatan sharpen 50-150")
    ap.add_argument("--threshold", type=float, default=3)
    ap.add_argument("--quality", type=int, default=92)
    ap.add_argument("--alpha", action="store_true", help="masukan PNG transparan (cutout)")
    ap.add_argument("--report", default=None, help="tulis laporan JSON ke path ini")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    files = collect(args.src)
    if not files:
        print("Tidak ada berkas didukung di", args.src)
        sys.exit(1)

    results, fails = [], []
    for f in files:
        try:
            r = process(f, args.out, args.scale, args.radius, args.percent,
                        args.threshold, args.quality, args.alpha)
            results.append(r)
            print(f"{r['file']}: {r['src_px']}->{r['out_px']} "
                  f"{r['bytes_before']}->{r['bytes_after']}B "
                  f"acutance {r['acutance_lanczos']}->{r['acutance_sharpened']} "
                  f"(+{r['acutance_gain_pct']}%) "
                  f"psnr {r['psnr_vs_lanczos_db']}dB {r['seconds']}s sha={r['sha256_after']}"
                  + (f" alpha={r.get('alpha_extrema')}" if "alpha_extrema" in r else ""))
        except Exception as e:  # satu gagal jangan hentikan batch
            fails.append((f, repr(e)))
            print(f"GAGAL {f}: {e}")

    print(f"\nSelesai: {len(results)} ok, {len(fails)} gagal, masukan {len(files)} berkas")
    if fails and len(fails) == len(files):
        sys.exit(1)
    if args.report:
        with open(args.report, "w") as fh:
            json.dump({"ok": results, "fail": fails}, fh, indent=2)
        print("laporan:", args.report)


if __name__ == "__main__":
    main()
