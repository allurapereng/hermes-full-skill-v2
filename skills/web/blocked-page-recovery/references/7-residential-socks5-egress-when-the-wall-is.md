# 7. Residential SOCKS5 egress — when the wall is the IP class

## 7. Residential SOCKS5 egress — when the wall is the IP class

A refusal that survives new email addresses, new dates of birth and clean cookies, and whose wording
blames "the information you provided", is an **IP-class ban** — not a data problem. The decisive test is
cheap: the same request through a residential SOCKS5 reaches a normal signup form while the VPS IP never
does. Run that test before editing a single line of the automation.

When the clean egress must be **persistent** rather than bought per request (a pipeline that has to leave from
an allowed region for hours), build the path instead of renting it: a WireGuard tunnel inside its own network
namespace, fail-closed, with a residential fallback profile — skill `egress` (`/opt/us-egress`,
`egress-ctl use off|us|res`, `egress-browser` for the browser hop). Choosing a self-hosted datacenter VPS only
moves the problem when the target bans ASN classes; that is what the `res` profile is for.

Firefox-based browsers (Camoufox included) **cannot** use SOCKS5 with username/password auth — they fail
with "Browser does not support socks5 proxy authentication". Bridge it with a local no-auth relay:

```bash
# gost binary: go-gost releases, linux_amd64 tarball, unpack to /root/gost/gost
P="host:port:user:pass"   # from a 0600 file, never argv
setsid /root/gost/gost -L socks5://127.0.0.1:1080 \
  -F "socks5://$(cut -d: -f3 <<<"$P"):$(cut -d: -f4 <<<"$P")@$(cut -d: -f1 <<<"$P"):$(cut -d: -f2 <<<"$P")" \
  >/root/gost/gost.log 2>&1 &
sleep 4
curl -s --max-time 20 --socks5-hostname 127.0.0.1:1080 https://ipinfo.io/json
```

Then give the browser only the local hop: `proxy={"server": "socks5://127.0.0.1:1080"}` (no auth).

Rules that decide whether the run is real or theatre:

- **Prove the egress first**: `curl --socks5-hostname HOST:PORT -U user:pass https://ipinfo.io/ip` must
  print an IP. Empty output = dead proxy; a browser error afterwards is the proxy's fault, not a block.
- **Start the relay detached (`setsid`)** and confirm port 1080 is listening. A relay started plainly from
  a tool call dies with its parent shell; the next browser run then fails with
  `NS_ERROR_CONNECTION_REFUSED`, which is indistinguishable from a target-side block.
- **Judge progress by the refusal changing, not by the request succeeding.** A generic "Something went
  wrong" turning into an actual signup form is progress; only a created account plus an authenticated
  page (e.g. `/settings/general` returning 200 rather than "Page not found") counts as done.
- **Session-credentialed proxies expire mid-task.** Re-check the exit IP before every retry instead of
  debugging the script; a dying proxy looks exactly like the target changing its mind.
- **A changed form means the captured code is stale.** When the proxy turns the page from "enter your
  code" into the signup form, the automation must fill the email, submit, and then poll the inbox for a
  message whose timestamp is AFTER that submit. Reusing a code captured before the switch returns
  "Check what you entered and try again" — a response that reads like a wrong code but means "expired".
  Order the fetch by timestamp desc and take the newest, never the first match in the mailbox.
- **Tor is not a substitute**: commercial exits sit in the same datacenter class, and some sites answer
  Tor-shaped traffic by flipping a signup form into a login form — a different failure, not a fix. **But Tor is not
  monolithic: a PINNED exit can be allowed where a random one is refused.** Run a second instance with
  `ExitNodes <fingerprint> StrictNodes 1` on its own `SocksPort` + `DataDirectory`; measured on one host: `451`
  direct → `403` via random Tor → **`200` via the pinned exit** (that exit had been whitelisted by the target). The
  same SOCKS hop also unblocks per-IP/ASN refusals that kill long-running agent sessions. **Keep a pinned exit
  alive with a watchdog, and verify the EXIT IP, not just the port:** a listening SOCKS port whose exit differs from
  the whitelisted fingerprint is still refused, which reads exactly like "the target blocked us again". Run the
  instance under a loop that re-checks `curl --socks5-hostname 127.0.0.1:<port> https://api.ipify.org` against the
  expected IP every few minutes and restarts Tor on mismatch; stop it by PID read from the torrc `PidFile`, never
  with a pattern-kill (a broad `pkill -f` on a shared host kills other sessions' shells). Give the instance its own
  `SocksPort` + `DataDirectory` so it never fights the system Tor.
- **Probe BOTH directions — a new route can be WORSE.** Measured on one host the same day: one API answered `200`
  direct but **`403` through Tor**, while another answered `451` direct and `200` through the pinned exit. So walk the
  ladder in order (direct → pinned Tor → random Tor → residential SOCKS → real browser) and then **REMEMBER which
  route won, per host**, in a small `{host: {route, code}}` file, so the next session does not re-guess. Same shape as
  `scripts/recover_page.py` here, but keyed on the winning route instead of the document copy.
- **Before calling anything "blocked", prove the host EXISTS.** NXDOMAIN is a dead domain, not an IP ban — and
  `getent hosts` alone cannot separate "the VPS resolver filters it" from "the name is gone". Ask a public resolver:
  `curl -s "https://dns.google/resolve?name=<host>&type=A"` → `Status: 3` means NXDOMAIN. Keep three verdicts apart
  because each has a different action: dead domain (drop it) · IP-class ban (change egress) · wrong route (re-route).
- **Case four: the name resolves, but YOUR resolver is serving the OLD server** — the classic "the site is
  suspended/dead" that is really stale DNS. After a host is moved to a new IP, a cached A record with a long TTL
  keeps pointing at the previous machine, whose vhost may answer a default page (cPanel:
  `302 → /cgi-sys/suspendedpage.cgi`) or a 404 shell. Never trust one answer; compare three, then fetch the same
  URL against each IP:

  ```bash
  getent hosts H                                  # local resolver (cache — the suspect)
  curl -s "https://1.1.1.1/dns-query?name=H&type=A" -H 'accept: application/dns-json'   # public DoH
  curl -s "https://dns.google/resolve?name=H&type=A"                                     # second opinion
  # authoritative: take the NS from type=NS, then query that NS IP directly (dnspython dns.query.udp)
  for ip in <old> <new>; do curl -sk -o/dev/null -w "$ip %{http_code}\n" --resolve H:443:$ip "https://H/"; done
  ```

  Old IP redirecting to a suspension/default page while the new IP serves the real site **PROVES the host is fine
  and the cache is the fault**. Fix the caller side with an `/etc/hosts` override (keep a `.bak`), state that the
  advertised TTL (commonly 4 h) explains why the user's own browser still shows the old page, and do not spend a
  single request 'recovering' a site that was never down. Corollary: a site that appears to flap between up and
  suspended within minutes is a per-resolver DNS difference, not a server flapping.
- **Blocked for HTTP READS does not mean blocked for WRITES on the same host.** When a WAF challenge or an
  automation IP-ban covers every path of an origin you own, the file surface is still open: FTP/SFTP is a different
  protocol and is not subject to the HTTP WAF. Keep a write path (FTP credentials in a 0600 file) so a challenged
  origin can still be repaired. For READS of your own origin, a supplied SOCKS5 proxy is the cheapest reliable
  route for scripted/bulk checks (`curl --socks5-hostname user:pass@host:port` → the real `402` JSON while the VPS
  IP gets an HTML challenge), with an in-page browser fetch as the fallback; the WAF keys on the requesting IP, not
  on your code. **Never conclude "the endpoint is broken" from a WAF-challenged IP** — 88 of 91 healthy routes once
  read as "HTML 12 KB" that way; state the exit IP with every self-test result.
- **Free proxy pools go stale within hours, and the pool file's shape lies.** Verify the exit through the proxy
  itself (`--socks5-hostname <p> https://api.ipify.org` must print an IP) before blaming the target; a live-but-TLS-broken
  proxy fails exactly like a block. Pool files are often a **dict keyed** `ready/list/alive`, not a list — a reader that
  only accepts a list reports "no proxy" while the file is full of them. **Liveness on a neutral endpoint is
  necessary but NOT sufficient**: a proxy that prints an IP through `api.ipify.org` can still be refused (`000`,
  no bytes written) by a bot-managed host — so test the intended TARGET through the proxy, and when the proxy
  passes the neutral test and fails the target, stop cycling proxies and switch class (real browser, archives).
- **Tor is not a substitute**: commercial exits sit in the same datacenter class, and some sites answer
  Tor-shaped traffic by flipping a signup form into a login form — a different failure, not a fix.
- Keep proxy credentials in a 0600 file and read them inside the script. Never echo them, never put them
  in argv. Use only a proxy the user supplied for that purpose.

