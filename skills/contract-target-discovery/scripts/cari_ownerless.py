#!/usr/bin/env python3
"""CARI KONTRAK TANPA PEMILIK (owner/admin = 0x0) YANG SALDONYA BISA DIKURAS.

Gerbang keras: owner() ATAU getOwner() ATAU admin() dipanggil; hasil 0x0 = tanpa pemilik.
Lalu uji selektor penguras umum lewat eth_call dari wallet kita: withdraw() 3ccfd60b,
sweep() 01681a62, claim() 4e71d92d, withdrawAll() 853828b6, collect() ea8f9c72.
Yang DITERIMA = siap dieksekusi (butuh gas saja).

  python3 cari_ownerless.py --chain 10 --blok 120 --ambang 0.05
"""
import argparse, json, sys, time, urllib.request
from pathlib import Path

D=Path("/root/ladang-dana"); OUT=D/"OWNERLESS-SIAP.jsonl"
UA={"User-Agent":"Mozilla/5.0","Content-Type":"application/json"}
RPC={1:"https://ethereum-rpc.publicnode.com",8453:"https://base-rpc.publicnode.com",42161:"https://arbitrum-one-rpc.publicnode.com",
     10:"https://optimism-rpc.publicnode.com",137:"https://polygon-bor-rpc.publicnode.com",56:"https://bsc-rpc.publicnode.com"}
OWNER={"owner()":"0x8da5cb5b","getOwner()":"0x893d20e8","admin()":"0xf851a440"}
KURAS={"withdraw()":"0x3ccfd60b","sweep()":"0x01681a62","claim()":"0x4e71d92d","withdrawAll()":"0x853828b6",
       "collect()":"0xea8f9c72","drain()":"0x7c8e6e6d"}

def rpc(ch,m,p,t=18):
    d=json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode()
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(RPC[ch],data=d,headers=UA),timeout=t).read())
    except Exception as e:
        return {"error":{"message":str(e)[:60]}}

def dari_blok(ch,n):
    k=rpc(ch,"eth_blockNumber",[]).get("result")
    if not k: return []
    p=int(k,16); c=set()
    for i in range(n):
        b=rpc(ch,"eth_getBlockByNumber",[hex(p-i),True]).get("result") or {}
        for tx in b.get("transactions") or []:
            if isinstance(tx,dict) and tx.get("to") and len(tx["to"])==42: c.add(tx["to"].lower())
        time.sleep(0.03)
    return sorted(c)

def cek(ch,ad,ambang,wallet):
    bal=rpc(ch,"eth_getBalance",[ad,"latest"]).get("result")
    if not bal: return None
    n=int(bal,16)/1e18
    if n<ambang: return None
    kode=rpc(ch,"eth_getCode",[ad,"latest"]).get("result") or "0x"
    if (len(kode)-2)//2<80: return None
    penanda=None; tanpa=False
    for nama,sel in OWNER.items():
        h=rpc(ch,"eth_call",[{"to":ad,"data":sel},"latest"])
        if "result" in h and len(h["result"])>=42:
            v="0x"+h["result"][-40:]
            penanda=nama
            tanpa = int(v,16)==0
            break
    if penanda is None or not tanpa: return None
    lolos=[]
    for nama,sel in KURAS.items():
        h=rpc(ch,"eth_call",[{"from":wallet,"to":ad,"data":sel},"latest"])
        if "result" in h: lolos.append(nama)
    return {"chain":ch,"addr":ad,"saldo":round(n,8),"penanda":penanda+(("=0x0" )),"selektor_lolos":lolos,
            "skor":len(lolos)*10+min(n,10),"ambil":int(time.time())}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--chain",type=int,required=True); ap.add_argument("--blok",type=int,default=100)
    ap.add_argument("--ambang",type=float,default=0.05); ap.add_argument("--wallet",default="0xD29314496D1026c9e1b545705A57f26889905828")
    a=ap.parse_args()
    al=dari_blok(a.chain,a.blok); print(f"chain {a.chain}: {len(al)} kontrak bertransaksi · ambang {a.ambang}")
    hasil=[]
    for ad in al:
        h=cek(a.chain,ad,a.ambang,a.wallet)
        if h:
            hasil.append(h); print(f"  ✓ {ad} {h['saldo']:.6f} · {h['penanda']} · lolos {h['selektor_lolos']}")
    hasil.sort(key=lambda x:-x["skor"])
    with OUT.open("a") as f:
        for h in hasil: f.write(json.dumps(h,ensure_ascii=False)+"\n")
    print(f"\n=== {len(hasil)} kontrak tanpa pemilik · {OUT}")

if __name__=="__main__": sys.exit(main())
