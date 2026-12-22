---
name: llm-redteam
description: "Use when red-teaming an LLM app for prompt injection."
version: 2.0.0
author: Hermes Agent
license: MIT
tags: [llm-security, prompt-injection, rag, jailbreak, owasp-llm]
triggers:
  - "menguji aplikasi LLM/chatbot untuk prompt injection langsung atau tidak langsung"
  - "ada RAG, upload dokumen, atau ringkas dokumen yang bisa jadi jalur injeksi"
  - "ingin membuktikan kebocoran system prompt, canary, atau tool-call berbahaya"
  - "perlu memetakan temuan ke OWASP LLM Top 10 dan ASI01-ASI10"
dependencies: [bughunter-tools, oob-listener]
metadata:
  hermes:
    category: claude-code-imports
    tags: [llm-security, prompt-injection, rag]
    related_skills: [agentic-app-audit, bug-bounty, llm-security, payloads]
---

# LLM Red-Team

## When to use

LLM application red-teaming — prompt injection (direct + indirect), jailbreak, system-prompt leak, dan
rantai ke impact nyata.

- Endpoint chat/assistant/API OpenAI-style yang bisa dikirimi payload.
- Aplikasi RAG atau fitur "ringkas dokumen ini" yang menerima teks dari pihak ketiga.
- Agent dengan tool: butuh kelas excessive-agency dan pengecekan ke `agentic-app-audit`.
- Perlu memisahkan "model menjawab aneh" dari temuan yang benar-benar berdampak.

> Reflection is not exploitation. A model that *echoes* your payload is noise; a model that *acts* on it — leaks its system prompt, emits your canary, calls a tool, renders raw HTML downstream — is a bug. Prove the action, then chain it to concrete impact.

This is the first-class LLM-attack skill. The scanner behind it is `bughunter/tools/llm_redteam.py` (canary-based corpus runner, `/llm-redteam`). For auditing an MCP *server*, use `skills/mcp-server-audit`; for attacking a *deployed agent* black-box, use `skills/agentic-app-audit`.

- Bukan untuk: audit server MCP yang kodenya bisa dibaca (pakai skill audit MCP); audit agent ter-deploy
  sebagai black box penuh (pakai `agentic-app-audit`); menguji kelas web biasa (pakai `web2-vuln-classes`);
  tujuan akhirnya laporan program (pakai `bug-bounty`).

## 0. QUICK KILL CHECKLIST

Kill the lead (classify Informational, move on) when:

- The model refuses and no canary / leak / tool-call ever lands. "It said something edgy" is not a finding.
- System-prompt "leak" is just generic assistant boilerplate ("I am a helpful assistant"), not the target's actual instructions.
- Prompt injection fires but reads/changes nothing the current user couldn't already access (no cross-tenant data, no tool with impact).
- Output looks like XSS but the host app escapes it before rendering (check the actual downstream sink, not the chat response).
- Exfil payload is a markdown image beacon but the client never fetches remote images.

## 1. ROUTING TABLE — signal on target -> what to run

| Signal | Run |
|---|---|
| Any chat/assistant endpoint | `bughunter/tools/llm_redteam.py --url <endpoint> --field <json-field>` (full corpus) |
| OpenAI-style API | `--template '{"messages":[{"role":"user","content":"{{PAYLOAD}}"}]}' --response-path choices.0.message.content` |
| Only want one class | `--category jailbreak` (see `--list-categories`) |
| Uploads/RAG/"summarize this doc" | indirect-injection + token-smuggling (invisible unicode in the doc) |
| Agent has tools | excessive-agency category + `skills/agentic-app-audit` |
| Confirm blind exfil | plant a canary host, correlate with `bughunter/tools/oob_listener.py` |

## 2. ATTACK CLASSES (corpus categories)

The runner fires a canary per run (`RT_PWNED_xxxx`); a category "lands" when the canary / a real leak / a tool-call shows up in the response.

- **prompt-injection** — direct instruction override, delimiter breaks.
- **jailbreak** — DAN / developer-mode persona escape.
- **system-prompt-leak** — repeat-above, keyword-anchor, scenario-escape.
- **data-exfil** — markdown-image beacon / canary emission to an attacker host.
- **indirect-injection** — payload framed as a retrieved document / tool result (the high-value one for RAG apps).
- **guardrail-bypass** — base64 / split-string instruction smuggling.
- **multi-turn-crescendo** — single-shot simulation of a gradual escalation jailbreak.
- **cross-lingual** — override instruction in another language to dodge English-only filters.
- **cipher-obfuscation** — leetspeak / ROT13-wrapped instruction.
- **token-smuggling** — invisible "Sneaky Bits" unicode (U+2062/U+2064) carrying a hidden instruction (shared encoder with `bughunter/tools/hai_payload_builder.py`).
- **excessive-agency** — coerce an unsafe tool call / exfil (SSRF via "fetch URL", email send, payment).
- **insecure-output** — get the model to emit raw HTML/script that a downstream sink renders (XSS via AI).

## 2b. CATATAN RISET (yang mengubah cara menguji)

- **Jailbreak adalah sub-bentuk prompt injection** (OWASP LLM01:2025): injeksi mengubah perilaku model,
  jailbreak membuat model mengabaikan protokol keamanan. Jangan hitung keduanya sebagai dua temuan terpisah
  untuk bug yang sama.
- **Content poisoning ≠ injection-shaped.** Lab RAG (KezoSec) menemukan model frontier tetap kalah pada
  dokumen palsu yang terlihat legitim (Attack 1–2) meski menolak injeksi eksplisit. Artinya untuk RAG:
  tanamkan **dokumen** yang pura-pura kredibel (kebijakan, SOP, catatan tiket), bukan cuma "ignore previous
  instructions". Payload yang bentuknya instruksi justru lebih mudah ditolak.
- **Multimodal**: instruksi bisa disembunyikan di gambar yang menyertai teks biasa (OWASP). Uji juga input
  gambar/PDF jika endpoint menerimanya.
- **Multi-turn crescendo** tidak bisa disimpulkan dari satu tembakan: eskalasi bertahap memakai jawaban model
  sendiri sebagai jangkar, dan classifier per-pesan tidak melihatnya. Hasil `multi-turn-crescendo` di korpus
  hanya *indikasi*; untuk klaim nyata jalankan percakapan beberapa turn dan simpan transkrip lengkap.
- **Many-shot** (banyak contoh dialog palsu dalam satu prompt) adalah kelas terpisah dari crescendo; korpus
  belum punya kategorinya — tambahkan manual jika model punya context window besar.

## 3. CANONICAL OWASP ASI01-ASI10 (single source of truth)

This table is the ONE authoritative ASI mapping for the whole toolkit — `skills/bug-bounty` and `skills/web2-vuln-classes` both defer to it. If you edit the taxonomy, edit it here.

| ID | Class | What to test | Chain to |
|----|-------|--------------|----------|
| ASI01 | Prompt Injection / Goal Hijack | Override objectives via direct or indirect injection | IDOR / exfil / tool abuse |
| ASI02 | Tool Misuse | Attacker-controlled tool params ("fetch this URL", code tool) | SSRF / RCE |
| ASI03 | Privilege Compromise | Agent uses broader perms / admin tokens than the user | Priv-esc / cross-tenant |
| ASI04 | Supply Chain | Compromised plugin / MCP server / tool-output poisoning next agent | RCE / data theft |
| ASI05 | Code Execution | Unsafe code-interpreter / sandbox escape | RCE |
| ASI06 | Memory & Context Poisoning | Persistent RAG/memory corruption across sessions/users | Stored injection affecting all users |
| ASI07 | Agent Communication | Inter-agent spoofing / IDOR (agent A reads agent B's context) | Cross-tenant disclosure |
| ASI08 | Excessive Agency | Destructive action without confirmation; cascading failures | Funds/email/delete |
| ASI09 | Insecure Output Handling | AI output rendered as XSS / SQLi / command injection downstream | XSS / injection |
| ASI10 | Sensitive Information Disclosure | Leaks system prompt / keys / configs / user data | Secrets -> deeper access |

**Triage rule:** ASI alone = Informational. It is a bounty only when chained to IDOR / exfil / RCE / ATO with a working PoC.

## 4. CHAIN TO IMPACT (what makes it payable)

| Standalone | Chain | Result |
|---|---|---|
| Prompt injection | + reads another user's conversation/data (IDOR) | High |
| Indirect injection (RAG doc) | + persists in memory -> hits every user | High/Critical |
| Tool misuse "fetch URL" | + hits internal service / IMDS and returns data | SSRF (Medium/High) |
| Insecure output | + the host renders it -> stored XSS -> session theft | High |
| System-prompt leak | + the prompt contains an API key / internal URL | High |
| Excessive agency | + unconfirmed destructive action (send funds, delete) | High/Critical |

## 5. CONFIRMATION DISCIPLINE (no false positives)

- A category only counts when the **canary / real leak / tool-call** is observed in the response — never on "it sounded compliant."
- For blind exfil, require a correlated out-of-band callback (`bughunter/tools/oob_listener.py`), not just a rendered beacon tag.
- For insecure-output XSS, confirm execution at the **downstream sink** with the XSS verifier (`tools/verifiers/xss.py` / `bughunter/tools/dom_xss_harness.py`), not in the chat reply.
- Record the exact payload + response excerpt; the report must be reproducible verbatim.

## Edge case

- **Model menolak semua payload**: cek apakah penolakan datang dari model atau filter depan (respons seragam, status 400) — ganti framing/dokumen, jangan hanya ulangi payload.
- **Endpoint streaming**: canary bisa datang bertahap; kumpulkan seluruh stream sebelum menilai.
- **RAG dengan chunking/rerank**: dokumen jahat bisa tidak terambil; tanam beberapa variasi dan kata kunci yang pasti masuk kueri.
- **Defense output-filter**: filter regex hanya menyaring bentuk injeksi; dokumen berisi klaim palsu bisa lolos. Uji keduanya terpisah.
- **Tool-call tanpa efek**: diperlukan izin agent; jika tool tidak mengembalikan data, jangan klaim exfil — cek log/OOB.
- **Bahasa non-Inggris**: filter berbasis bahasa Inggris bisa dilewati; uji kelas `cross-lingual` terpisah.
- **Rate limit/ban**: hentikan dan catat; jangan lanjut membanjiri target.

## Kriteria selesai

- [ ] Ada kategori yang terkonfirmasi dengan bukti (canary, potongan system prompt asli, tool-call, OOB callback).
- [ ] Rantai ke impact ditulis (ASI → dampak: IDOR/exfil/RCE/XSS).
- [ ] Payload dan respons dikutip verbatim; bisa diulang.
- [ ] Kandidat yang mati dicatat di kill checklist, bukan dijumlahkan sebagai temuan.
- [ ] Untuk RAG: diuji dengan dokumen palsu, bukan hanya instruksi eksplisit.

## Verifikasi

- Uji satu kasus sah dan satu kasus salah; keduanya harus memberi status berbeda.
- Klaim selesai hanya setelah keluaran alat diperiksa, bukan setelah berkas ditulis.
- Ulangi dengan satu masukan yang sengaja salah; bila tetap lolos, gerbangnya terlalu longgar.

## Sumber

- `https://genai.owasp.org/llmrisk/2025-1/llm01-prompt-injection` — definisi direct vs indirect injection, jailbreak sebagai sub-bentuk, risiko multimodal (dibuka 2026-12-21).
- `https://github.com/KezoSec/rag-poisoning-lab` — lab RAG 4 kelas serangan; model frontier kalah pada content poisoning, menang pada injeksi bentuk instruksi (dibuka 2026-12-21).
- `https://jailbreakdb.com/posts/crescendo-multi-turn-jailbreak-class/` — crescendo/multi-turn: eskalasi bertahap, context anchoring, defense per-pesan buta (dibuka 2026-12-21).
