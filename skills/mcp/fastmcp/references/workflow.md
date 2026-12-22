# Workflow

## Workflow

### 1. Pick the Smallest Viable Server Shape

Choose the narrowest useful surface area first:

- API wrapper: start with 1-3 high-value endpoints, not the whole API
- database server: expose read-only introspection and a constrained query path
- file processor: expose deterministic operations with explicit path arguments
- prompts/resources: add only when the client needs reusable prompt templates or discoverable documents

Prefer a thin server with good names, docstrings, and schemas over a large server with vague tools.

### 2. Scaffold from a Template

Copy a template directly or use the scaffold helper:

```bash
python ~/.hermes/skills/mcp/fastmcp/scripts/scaffold_fastmcp.py \
  --template api_wrapper \
  --name "Acme API" \
  --output ./acme_server.py
```

Available templates:

```bash
python ~/.hermes/skills/mcp/fastmcp/scripts/scaffold_fastmcp.py --list
```

If copying manually, replace `__SERVER_NAME__` with a real server name.

### 3. Implement Tools First

Start with `@mcp.tool` functions before adding resources or prompts.

Rules for tool design:

- Give every tool a concrete verb-based name
- Write docstrings as user-facing tool descriptions
- Keep parameters explicit and typed
- Return structured JSON-safe data where possible
- Validate unsafe inputs early
- Prefer read-only behavior by default for first versions

Good tool examples:

- `get_customer`
- `search_tickets`
- `describe_table`
- `summarize_text_file`

Weak tool examples:

- `run`
- `process`
- `do_thing`

### 4. Add Resources and Prompts Only When They Help

Add `@mcp.resource` when the client benefits from fetching stable read-only content such as schemas, policy docs, or generated reports.

Add `@mcp.prompt` when the server should provide a reusable prompt template for a known workflow.

Do not turn every document into a prompt. Prefer:

- tools for actions
- resources for data/document retrieval
- prompts for reusable LLM instructions

### 5. Test the Server Before Integrating It Anywhere

Use the FastMCP CLI for local validation:

```bash
fastmcp inspect acme_server.py:mcp
fastmcp list acme_server.py --json
fastmcp call acme_server.py search_resources query=router limit=5 --json
```

For fast iterative debugging, run the server locally:

```bash
fastmcp run acme_server.py:mcp
```

To test HTTP transport locally:

```bash
fastmcp run acme_server.py:mcp --transport http --host 127.0.0.1 --port 8000
fastmcp list http://127.0.0.1:8000/mcp --json
fastmcp call http://127.0.0.1:8000/mcp search_resources query=router --json
```

Always run at least one real `fastmcp call` against each new tool before claiming the server works.

### 6. Install into a Client When Local Validation Passes

FastMCP can register the server with supported MCP clients:

```bash
fastmcp install claude-code acme_server.py
fastmcp install claude-desktop acme_server.py
fastmcp install cursor acme_server.py -e .
```

Use `fastmcp discover` to inspect named MCP servers already configured on the machine.

When the goal is Hermes integration, register the HTTP server in `~/.hermes/config.yaml`:

```yaml
mcp_servers:
  my-tool:
    url: http://127.0.0.1:8790/mcp
    timeout: 90
```

Back up config.yaml first (`config.yaml.bak-mcp-*`), insert the block right after the existing
`mcp_servers:` line without full YAML re-dump (keeps ordering/comments), then verify with
`hermes mcp list` — the row must show `✓ enabled`, not just parse. Also test the server itself
with the SDK client before blaming Hermes:

```python
from fastmcp import Client
async with Client("http://127.0.0.1:8790/mcp") as c:
    print([t.name for t in await c.list_tools()])
    print((await c.call_tool("my_tool", {"arg": "v"})).data)
```

### 6b. Run It as a systemd Service (always-on)

Use a unit file, not an ad-hoc background process, so a crash/restart does not silently kill the tool:

```ini
[Service]
Environment=HOME=/root
Environment=MY_TOOL_DATA_DIR=/root/.hermes/my-tool
ExecStart=/root/hermes3d/venv/bin/python /path/to/server.py
Restart=always
RestartSec=3
```

- `write_file` refuses `/etc/systemd/system/*`; write the unit to `/tmp/name.service`, `cp` it into place via terminal, then `systemctl daemon-reload && systemctl enable --now name`.
- A service user is not your shell: any state dir derived from `$HOME` or cwd moves under the unit. Set the data dir env explicitly in the unit and start the server with it.
- If an ad-hoc server already holds the port, the unit's process exits status 1 (address in use). Kill the holder by PID read from `ss -ltnp | grep :PORT`, then `systemctl restart`; do not `pkill` by a string that also appears in the shell command doing the killing.
- Verify: `systemctl is-active name`, `ss -ltn | grep :PORT`, then one real MCP call.

### 7. Deploy After the Local Contract Is Stable

For managed hosting, Prefect Horizon is the path FastMCP documents most directly. Before deployment:

```bash
fastmcp inspect acme_server.py:mcp
```

Make sure the repo contains:

- a Python file with the FastMCP server object
- `requirements.txt` or `pyproject.toml`
- any environment-variable documentation needed for deployment

For generic HTTP hosting, validate the HTTP transport locally first, then deploy on any Python-compatible platform that can expose the server port.

