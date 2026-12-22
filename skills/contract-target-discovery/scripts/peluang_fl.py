#!/usr/bin/env python3
'''PENYAPU PELUANG FLASH LOAN: bandingkan harga token/WETH antar bursa, hitung NET setelah fee, catat yang positif.'''
import json, sys, time, urllib.request
from pathlib import Path
RPCS=["https://mainnet.base.org","https://base.drpc.org","https://1rpc.io/base"]
WETH="0x4200000000000000000000000000000000000006"
UNI_FACTORY="0x33128a8fC17869897dcE68Ed026d694621f6FDfD"
AERO_FACTORY="0x420DD381b31aEf6683db6B902084cB0FFECe40Da"
TOKEN={"cbBTC":"0xcbB7C0000aB88B473b1f5aFd9ef808440eed33Bf","wstETH":"0xc1CBa3fCea344f92D9239c08C0568f6F2F0ee452",
       "AERO":"0x940181a94A35A4569E4529A3CDfB74e38FD98631","DEGEN":"0x4ed4E862860beD51a9570b96d89aF5E1B0Efefed",
       "TOSHI":"0xAc1Bd2486aAf3B5C0fc3Fd868558b082a531B2B4","BRETT":"0x532f27101965dd16442E59d40670FaF5eBB142E4",
       "VIRTUAL":"0x0b3e328455c4059EEb9e3f84b5543F74E24e7Efb","USDC":"0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"}
LOG=Path("/root/ladang-dana/PELUANG-FL.jsonl")
QUOTER="0x3d4e44Eb1374240CE5F1B871ab261CD16335B76a"
def rpc(m,p):
    for u in RPCS:
        try:
            d=json.dumps({"jsonrpc":"2.0","id":1,"method":m,"params":p}).encode()
            j=json.loads(urllib.request.urlopen(urllib.request.Request(u,data=d,headers={"Content-Type":"application/json","User-Agent":"Mozilla/5.0"}),timeout=18).read())
            if "result" in j: return j["result"]
        except Exception: continue
    return None
def pool_uni(tok,fee):
    r=rpc("eth_call",[{"to":UNI_FACTORY,"data":"0x1698ee82"+tok[2:].rjust(64,"0")+WETH[2:].rjust(64,"0")+hex(fee)[2:].rjust(64,"0")},"latest"])
    return "0x"+r[-40:] if r and int(r,16) else None
def pool_aero(tok):
    r=rpc("eth_call",[{"to":AERO_FACTORY,"data":"0xe6a43905"+tok[2:].rjust(64,"0")+WETH[2:].rjust(64,"0")},"latest"])
    try: a="0x"+r[-40:]
    except Exception: return None
    return a if int(a,16) else None
def quote(quoter,tin,tout,amt,fee):
    data=("0xc6a5026a"+tin[2:].rjust(64,"0")+tout[2:].rjust(64,"0")+hex(amt)[2:].rjust(64,"0")+
          hex(fee)[2:].rjust(64,"0")+"0"*64)
    for u in RPCS:
        try:
            j=json.loads(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps({"jsonrpc":"2.0","id":1,"method":"eth_call","params":[{"to":quoter,"data":data},"latest"]}).encode(),headers={"Content-Type":"application/json","User-Agent":"Mozilla/5.0"}),timeout=15).read())
            if "result" in j: return int(j["result"][2:66],16)
        except Exception: continue
    return None

def harga_uni(pool):
    s=rpc("eth_call",[{"to":pool,"data":"0x3850c7bd"},"latest"])
    if not s: return None
    if int(s[:66],16) <= 4295128740: return None          # pool belum diinisialisasi
    liq=rpc("eth_call",[{"to":pool,"data":"0x1a686502"},"latest"])
    if not liq or int(liq,16)==0: return None             # tanpa likuiditas = harga tak bermakna
    t0=rpc("eth_call",[{"to":pool,"data":"0x0dfe1681"},"latest"])
    if not t0: return None
    p=(int(s[:66],16)/2**96)**2
    if not p: return None
    return (1/p) if ("0x"+t0[-40:]).lower()==WETH.lower() else p
def liq_aero(pool):
    r=rpc("eth_call",[{"to":pool,"data":"0x0902f1ac"},"latest"])
    if r:
        _r0=int(r[2:66],16); _r1=int(r[66:130],16)
        if _r0 < 10**15 or _r1 < 10**15: return None
    if not r: return None
    t0=rpc("eth_call",[{"to":pool,"data":"0x0dfe1681"},"latest"])
    r0=int(r[2:66],16); r1=int(r[66:130],16)
    if not r0 or not r1: return None
    if not t0: return None
    weth0 = ("0x"+t0[-40:]).lower()==WETH.lower()
    return (r1/r0) if weth0 else (r0/r1)
def jalankan():
    temuan=0
    for nama,tok in TOKEN.items():
        venue=[]
        for fee,fee_pct in ((500,0.0005),(3000,0.003)):
            pl=pool_uni(tok,fee)
            if pl:
                h=harga_uni(pl)
                if h: venue.append({"venue":f"uni{fee}","pool":pl,"harga":h,"fee":fee_pct,"ppm":fee})
        pa=pool_aero(tok)
        if pa:
            h=liq_aero(pa)
            if h: venue.append({"venue":"aero","pool":pa,"harga":h,"fee":0.003})
        if len(venue)<2: continue
        venue.sort(key=lambda x:x["harga"])
        murah,mahal=venue[0],venue[-1]
        biaya=murah["fee"]+mahal["fee"]
        net=(mahal["harga"]-murah["harga"])/murah["harga"]-biaya
        if net<=0.0005: continue
        # VERIFIKASI: round-trip nyata lewat QuoterV2 pada ukuran kecil
        ukuran=int(0.01*1e18)
        keluar=quote(QUOTER, WETH, tok, ukuran, murah.get("ppm",3000))
        balik=quote(QUOTER, tok, WETH, keluar, mahal.get("ppm",3000)) if keluar else None
        if not balik: net_nyata=-1
        else: net_nyata=(balik-ukuran)/ukuran
        catat={"nyata":round(net_nyata*100,3)}
        net=net_nyata
        if net>0:
            temuan+=1
            catat={"ts":int(time.time()),"token":nama,"net_pct":round(net*100,4),
                   "beli":murah["venue"],"pool_beli":murah["pool"],"jual":mahal["venue"],"pool_jual":mahal["pool"]}
            LOG.open("a").write(json.dumps(catat)+"\n")
            print(f"  PELUANG {nama} net {net*100:.3f}% · beli {murah['venue']} → jual {mahal['venue']}")
        time.sleep(0.2)
    print(f"putaran selesai · {temuan} peluang · {len(TOKEN)} token diperiksa")
    return temuan
if __name__=="__main__":
    while True:
        try: jalankan()
        except Exception as e: print("galat:", e)
        if "--sekali" in sys.argv: break
        time.sleep(60)
