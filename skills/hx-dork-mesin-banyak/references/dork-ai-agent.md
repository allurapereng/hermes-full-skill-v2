# Dork pack — AI automation & agent

Dua kelas: (A) cari kode/proyek agen & otomasi, (B) cari konfigurasi/kunci yang bocor.
Semua di sini untuk GitHub code search (`q=`), Bing (`q=`), atau npm/HF search.

## A. Proyek & konfigurasi agen
```
mcpServers
"mcpServers" filename:*.json
filename:mcp.json
path:.mcp.json
filename:mcp-servers.json
"@modelcontextprotocol/sdk"
filename:SKILL.md path:agent
path:.agents/skills
"tools":["function"]
"function_call" filename:*.py
"langchain" "create_react_agent"
"crewai" "Agent("
"autogen" "AssistantAgent"
"dify" "workflow" filename:*.yml
"n8n" "nodes" filename:*.json
path:.github/workflows "openai"
filename:AGENTS.md
"agent" "workflow" filename:*.md site:github.com
```

## B. Konfigurasi/kunci bocor (sumber publik)
```
"OPENAI_API_KEY" filename:.env
"sk-proj-" (regex lebih jarang kena — pakai uji kontrol)
"ANTHROPIC_API_KEY" path:.env
"GEMINI_API_KEY="
"GROQ_API_KEY"
"api_key" "openai" filename:*.js
"X-Api-Key" path:src
filename:.env path:deploy
"user:pass" filename:docker-compose.yml
filename:id_rsa
filename:credentials.json
```
Jebakan: kunci di repo biasanya sudah dicabut (uji tuntas: 0/149 hidup). Jangan klaim hidup tanpa completion nyata.

## C. Bing (sintaks penuh)
```
site:github.com "mcpServers" filename:*.json
intitle:"index of" "mcp"
site:huggingface.co "spaces" "api_key"
site:github.com "awesome" "agent" "framework"
filetype:json "mcpServers"
```

## D. HF Spaces (yang paling produktif)
- `https://huggingface.co/api/spaces?search=<q>&limit=300` → id
- `https://huggingface.co/api/spaces/<id>/tree/main?recursive=true` → path
- `https://huggingface.co/spaces/<id>/raw/main/.env` → isi
Saring placeholder (`your_api_key`, `sk-123...`) sebelum uji jaringan.