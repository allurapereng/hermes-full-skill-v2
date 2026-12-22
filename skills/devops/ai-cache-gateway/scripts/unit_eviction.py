#!/usr/bin/env python3
"""unit_eviction.py minhit|quota|reserve — tes eviction/quota/reserve media_cache."""
import os, shutil, sqlite3, sys, tempfile
from pathlib import Path

mode = sys.argv[1]
tmp = Path(tempfile.mkdtemp(prefix="gwunit-"))
os.environ.update({"GATEWAY_MEDIA_DIR": str(tmp), "GATEWAY_MEDIA_MB": "2" if mode != "minhit" else "1",
                  "GATEWAY_MEDIA_MB_IMAGE": "1", "GATEWAY_MEDIA_MB_VIDEO": "1",
                  "GATEWAY_MEDIA_MB_AUDIO": "1", "GATEWAY_MEDIA_RESERVE_MB": "0"})
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import media_cache as mc  # noqa: E402

mc.DIR = tmp; mc.MAX_MB = 1 if mode == "minhit" else 2; mc.RESERVE_MB = 0
mc.QUOTA = {"/image": 1048576, "/audio": 1048576, "/video": 1048576}
con = sqlite3.connect(":memory:"); mc.init(con)


def insert(nama, path, size, hit=0):
    f = tmp / nama; f.write_bytes(b"x" * size)
    con.execute("INSERT INTO media VALUES(?,?,?,?,?,?,?,?,?)",
                (nama, "venice", path, str(f), "application/octet-stream", size, 0, 9e9, hit))


try:
    if mode == "minhit":
        insert("proteksi", "/image/generate", 600 * 1024, hit=5)
        for i in range(3): insert(f"biasa{i}", "/image/generate", 300 * 1024)
        con.commit()
        mc.store(con, "baru", "venice", "/image/generate", b"y" * (300 * 1024), "image/png")
        assert (tmp / "proteksi").exists(), "entri hit>=2 ikut dibuang"
    elif mode == "quota":
        insert("video1", "/video/retrieve", 700 * 1024); con.commit()
        mc.store(con, "gambar", "venice", "/image/generate", b"y" * (500 * 1024), "image/png")
        assert (tmp / "video1").exists(), "video ikut dibuang oleh gambar"
    elif mode == "reserve":
        mc.free_disk = lambda: 10 * 1048576; mc.RESERVE_MB = 1024
        assert mc.store(con, "x", "venice", "/image/generate", b"z" * 1024, "image/png") == ""
    print("OK")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
