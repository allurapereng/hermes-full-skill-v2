# Egress relay Worker — clean exit when the local IP is edge-blocked

Use when reconnaissance/target work is blocked by an IP- or ASN-scoped edge rule (Cloudflare error 1006/1020, "Access denied" by
owner, datacenter rule) and no second network is available. The Worker fetch leaves from Cloudflare's edge, so the target sees a
different client IP.

## Worker source (token-guarded fetch proxy)

```js
// src/index.js — wrangler.jsonc: {"name":"egress-relay","main":"src/index.js","compatibility_date":"2025-01-01"}
const TOKEN = "<random-32>"
const HOP = ["host","content-length","connection","accept-encoding","content-encoding","transfer-encoding"]

async function relay(req) {
  let url, method = "GET", hdr = {}, body = null
  if (req.method === "POST") {
    const j = await req.json()
    if (j.k !== TOKEN) return new Response(JSON.stringify({error:"token"}), {status:403})
    url = j.url; method = (j.method || "GET").toUpperCase(); hdr = j.headers || {}
    body = j.body == null ? null : (typeof j.body === "string" ? j.body : JSON.stringify(j.body))
  } else {
    const u = new URL(req.url)
    if (u.searchParams.get("k") !== TOKEN) return new Response(JSON.stringify({error:"token"}), {status:403})
    url = u.searchParams.get("url"); method = (u.searchParams.get("m") || "GET").toUpperCase()
  }
  if (!/^https?:\/\//i.test(url || "")) return new Response(JSON.stringify({error:"url"}), {status:400})
  const kirim = {}
  for (const [k, v] of Object.entries(hdr)) if (!HOP.includes(k.toLowerCase())) kirim[k] = v
  kirim["User-Agent"] ||= "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36"
  const r = await fetch(url, {method, headers: kirim, body: (method === "GET" || method === "HEAD") ? null : body, redirect: "follow"})
  const isi = await r.text()
  const head = {}
  for (const [k, v] of r.headers.entries()) if (!HOP.includes(k.toLowerCase())) head[k] = v
  return new Response(JSON.stringify({status:r.status, headers:head, url:r.url, body: isi.slice(0,262144)}),
                      {headers:{"content-type":"application/json"}})
}

export default { async fetch(req) { return relay(req) } }
```

## Client

```python
req = urllib.request.Request(WORKER + "/", data=json.dumps({"url":u,"method":"GET","headers":{},"k":TOKEN}).encode(),
                             headers={"Content-Type":"application/json",
                                      "User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131 Safari/537.36",
                                      "Accept":"application/json"})
print(json.loads(urllib.request.urlopen(req, timeout=30).read())["body"][:200])
```

## Field notes

- **Allow 30 s timeouts.** A relayed fetch that is itself challenged can take several seconds.
- **The worker's egress is still Cloudflare's ASN.** A site that blocks *all* datacenter/cloud ASNs (not just yours) will answer the
  worker with the same edge error. Confirm by comparing the direct and relayed bodies; if both carry the edge fingerprint, the host is
  BLOCKED for every egress you own — record it that way instead of reporting a clean sweep.
- **Chain, don't replace.** A useful order is: direct → relay Worker → SOCKS5 (a network you control) → real browser for JS
  challenges. Each rung is skipped when the previous one already returned a non-blocked body.
- **Redeploy inside 60 minutes reuses the cached temp account** (same URL), so a relay survives a round of code edits; after that the
  URL dies unless claimed.
