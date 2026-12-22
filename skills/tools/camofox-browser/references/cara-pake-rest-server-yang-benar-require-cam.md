## Cara Pake — REST server (yang benar; `require('camofox-browser')` langsung HANG/silent)

Camofox = REST API server (bukan drop-in module). Start server dulu:
```bash
cd /root/node_modules/camofox-browser
CAMOFOX_PORT=9377 node dist/src/server.js   # background
curl -s http://127.0.0.1:9377/health        # {"running":true,...}
```
Lalu drive via HTTP (python requests). WAJIB `sessionKey` (bukan cuma userId):
```python
S="http://127.0.0.1:9377"; U="agent1"
tab=requests.post(f"{S}/tabs",json={"userId":U,"sessionKey":"s1"}).json()["tabId"]
requests.post(f"{S}/tabs/{tab}/navigate",json={"userId":U,"url":"https://target/"})
requests.post(f"{S}/tabs/{tab}/wait",json={"userId":U})
# JS eval / fetch in-page (page context = punya cf_clearance cookie):
r=requests.post(f"{S}/tabs/{tab}/evaluate-extended",
    json={"userId":U,"expression":"(async()=>{const r=await fetch('/api/x',{credentials:'include'});return await r.text();})()","timeout":90000})
```
Endpoint lain: `/tabs/:id/snapshot|links|stats|screenshot|cookies|console`. `evaluate` butuh
async IIFE (no top-level await).

