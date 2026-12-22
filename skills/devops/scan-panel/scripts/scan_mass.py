#!/usr/bin/env python3
"""scan_mass.py — pemindai TCP massal berbasis asyncio (jalur cepat).

  python3 scan_mass.py 3.0.0.0/16 --port 8291,8728 --konkuren 2500 --tembak 1.2 --keluar data/hits.jsonl

Hasil: satu baris JSON per port terbuka + ringkasan akhir. Progres dicetak tiap 2 detik.
Selalu uji dulu ke /32 yang keadaannya sudah diketahui sebelum menembak blok besar.
"""
import argparse
import asyncio
import ipaddress
import json
import time


def daftar_ip(cidr):
    net = ipaddress.ip_network(cidr, strict=False)
    return [str(ip) for ip in net.hosts()]


async def coba(sem, host, port, timeout, hasil, kunci):
    async with sem:
        try:
            r, w = await asyncio.wait_for(asyncio.open_connection(host, port), timeout)
            hasil.append({"ip": host, "port": port, "ts": time.time()})
            try:
                w.close()
                await w.wait_closed()
            except Exception:
                pass
        except Exception:
            pass
        finally:
            kunci["selesai"] += 1


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cidr")
    ap.add_argument("--port", default="8291,8728")
    ap.add_argument("--konkuren", type=int, default=2500)
    ap.add_argument("--tembak", type=float, default=1.2)
    ap.add_argument("--keluar", default="data/hits.jsonl")
    a = ap.parse_args()

    port = [int(p) for p in a.port.split(",")]
    ip = daftar_ip(a.cidr)
    total = len(ip) * len(port)
    print(f"[mulai] {len(ip)} IP x {len(port)} port = {total} probe · konkuren {a.konkuren} · timeout {a.tembak}s", flush=True)

    sem = asyncio.Semaphore(a.konkuren)
    hasil, kunci = [], {"selesai": 0}
    t0 = time.time()

    async def pemantau():
        while kunci["selesai"] < total:
            await asyncio.sleep(2)
            lewat = time.time() - t0
            print(f"[jalan] {kunci['selesai']}/{total} ({kunci['selesai']/lewat:.0f}/s) · terbuka {len(hasil)}", flush=True)

    tugas = [asyncio.create_task(coba(sem, h, p, a.tembak, hasil, kunci)) for h in ip for p in port]
    p = asyncio.create_task(pemantau())
    await asyncio.gather(*tugas)
    p.cancel()

    lewat = time.time() - t0
    hasil.sort(key=lambda x: (x["port"], ipaddress.ip_address(x["ip"])))
    with open(a.keluar, "w") as f:
        for h in hasil:
            f.write(json.dumps(h) + "\n")

    hit = {pt: [x["ip"] for x in hasil if x["port"] == pt] for pt in port}
    print(f"\n[selesai] {total} probe dalam {lewat:.1f} detik ({total/lewat:.0f} probe/s) · terbuka {len(hasil)}")
    for pt in port:
        print(f"  port {pt}: {len(hit[pt])} terbuka")
    print(f"[berkas] {a.keluar}")
    for pt in port:
        if hit[pt]:
            print(f"\nport {pt}:")
            for x in hit[pt]:
                print(" ", x)


if __name__ == "__main__":
    asyncio.run(main())
