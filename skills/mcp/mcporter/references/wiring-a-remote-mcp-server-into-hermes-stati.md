# Wiring a remote MCP server into Hermes (static Bearer)

## Wiring a remote MCP server into Hermes (static Bearer)

When the user pastes a provider block (URL + `Authorization: Bearer <key>`), verify the connection by hand
BEFORE touching config — otherwise a provider-side denial gets misread as a bad token or a broken Hermes.

```bash
# 1. reachability + handshake. Save the key 0600 first and read it from the file, never from argv.
K=$(cat ~/.secrets/<provider>-mcp.key)
curl -sS --http1.1 -X POST "$URL" \
  -H "Authorization: Bearer $K" -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" -D /tmp/h.txt -o /tmp/i.json \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"hermes","version":"1.0"}}}'

# 2. tools/list REQUIRES the session id returned by initialize
SID=$(grep -i mcp-session-id /tmp/h.txt | tr -d '\r' | awk '{print $2}')
curl -sS --http1.1 -X POST "$URL" -H "Authorization: Bearer $K" -H "Content-Type: application/json" \
  -H "Accept: application/json, text/event-stream" -H "Mcp-Session-Id: $SID" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | head -c 400
```

Read the failure by its shape:

- `sslv3 alert handshake failure` → the server only offers legacy ciphers: retry `--http1.1` or
  `--ciphers 'DEFAULT@SECLEVEL=1'`. 200 means the network is fine.
- `{"message": "Access denied by …bot-protection. IPs used for automation should be whitelisted"}` with HTTP 403 →
  **the provider's WAF blocks this host's IP**, not the key. Changing User-Agent, forcing HTTP/1.1, or driving a real
  browser all still 403. The fix is provider-side (whitelist the agent IP, or open a support ticket); say so with the
  exact denial text instead of retrying variations.
- `tools: []` with a JSON-RPC `error` → token/scope problem. `tools: []` with a plain-text/HTML body → wrong URL
  (needs the MCP endpoint path, not the site root).
- **A 200 with a full `tools/list` does NOT prove the token works.** Hosted MCP servers may treat `initialize` and
  `tools/list` as public metadata and only authenticate at call time (measured: a one-off dummy token returned the
  server's 37 tools). Before declaring the integration alive, make one **authenticated** call the provider actually
  guards — either a real `tools/call`, or the provider's own REST endpoint with the same token (e.g. `GET /accounts`
  → 401 reveals a bad token while the MCP handshake still looks perfect). Wire the token into Hermes only after that
  call returns data, and say which of the two you tested when reporting.

Register it in Hermes (the agent cannot patch `~/.hermes/config.yaml` directly — the file is refused as
security-sensitive):

```bash
hermes config set 'mcp_servers.<name>.url' 'https://host/mcp/'
hermes config set 'mcp_servers.<name>.headers.Authorization' 'Bearer <key>'
hermes config set 'mcp_servers.<name>.timeout' 120
hermes config get 'mcp_servers'      # verify the block landed, key printed masked
```

State plainly that the tools appear only after Hermes reloads its MCP servers (new session / reload), and never echo
the key back into chat once it is stored.

