# Classify the block before spending routes

## Classify the block before spending routes

Read the refusal body, not just the status code — several different walls all
surface as `403`:

| Signature in the body | What it is | What works |
|---|---|---|
| 17 bytes, `error code: 1006` | Target banned the requesting IP/ASN at Cloudflare | Nothing from this host. Archives only. |
| 17 bytes, `error code: 1009` | Country/region ban | A relay or browser in an allowed region; archives. |
| `<title>Attention Required! | Cloudflare</title>`, ~4.5 KB | WAF firewall rule (commonly datacenter-ASN block) | A Cloudflare Worker relay usually hits the same rule; archives only. |
| `cf-mitigated: challenge` header, or `Just a moment` | Managed challenge — solvable, but gated by **egress reputation** | A real browser passes it only when the exit IP is clean. Measured: a headful Chrome on a virtual display and a stealth Firefox both loop on the challenge from a datacenter IP, while the same pages load normally through a residential egress. Change the EGRESS, not the browser. |

A 403 whose body is a Cloudflare block page is **not** "nothing found" — it is
"surface unread, blocked by the target". Say which one it is, name the
signature you observed, and list the classes that therefore remain untested.
Never let a blocked host slide into an all-clean summary.

### Blocked SPAs: rebuild the API map from archived bundles

A blocked Next.js/React app still ships its build output as static, crawled
files. When the HTML host is unreachable:

```bash
curl -sL "http://web.archive.org/cdx/search/cdx?url={HOST}*&output=text\
&fl=timestamp,original,mimetype,statuscode&collapse=urlkey&limit=200"
```

1. Take the newest `_next/static/chunks/*.js` and `/_next/data/<buildId>/*.json`
   entries in that listing — they carry the client's real API base URL.
2. Fetch each one as `http://web.archive.org/web/<timestamp>id_/<original-url>`
   (`id_` returns the raw bytes, not the Wayback wrapper).
3. Grep the bundles for the endpoint inventory:
   `grep -ohE "https?://[a-zA-Z0-9._-]*(domain)[a-zA-Z0-9./_-]*"` and
   `grep -ohE '"/(api|v[0-9])/[a-zA-Z0-9/_-]+"'`.
4. The extracted base URL plus paths is the map; the downloaded bundles are the
   evidence artifact. Mark the endpoints as *recovered, untested* until a live
   request actually reaches them from a permitted egress.

