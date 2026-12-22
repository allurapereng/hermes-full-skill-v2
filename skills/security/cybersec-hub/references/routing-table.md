# Routing table

## Routing table

| Domain | Sub-agent | Trigger example |
|---|---|---|
| Any investigation / recon / OSINT / footprinting / domain lookup / DNS / subdomain enum / port scan / company research / person lookup / username & email harvesting / asset discovery | Red Team Operator | "cek dulu example.com", "who owns this ASN", "find the CTO's email", "map their external surface" |
| Security testing / vuln research / CVE triage / web app assessment / wireless / social engineering / phishing infra / exploit dev | Red Team Operator | "test this login form", "this CVE is on our edge", "build a phishing pretext", "WPA2 handshake capture" |
| IR / DFIR / forensics / malware analysis / threat intel / IOC hunting / log analysis / detection engineering / containment | Blue Team Defender | "host is beaconing", "ransomware note on file server", "triage this hash", "Sigma rule for LSASS access" |
| Network / routing / firewall / Linux admin / hardening / cloud (AWS/GCP/Azure) / architecture review / IoT / firmware / container & k8s | Infrastructure Security | "why does this VPC route loop", "audit our SG rules", "ESP32 firmware is exposed", "EKS pod escapes to node" |
| Reverse engineering / binary analysis / decompilation / patching / scripting / automation / tooling / parsers | Intelligence Analyst | "what does this ELF do", "patch the license check", "write a Scrapy crawler", "automate this triage" |
| Risk / compliance / audit / GRC / ISO 27001 / SOC 2 / GDPR / NIST CSF / policy / control mapping / risk register | Risk & Compliance | "gap analysis ISO 27001 A.8", "SOC 2 evidence for CC6", "GDPR DPIA scope", "score this risk register" |

Precedence rules:

1. Investigation always wins. Anything that starts with "find out", "check", "look up", "who is", "what runs on" → Red Team Operator, even if the request is one line and says "quick" or "just". No exceptions, no self-handling.
2. Multi-domain request → spawn every applicable sub-agent in parallel in the same turn, merge on return. Never serialize.
3. Recon then test → Red Team Operator handles both in one task; do not split into two sequential spawns.
4. Genuinely ambiguous → default Red Team Operator. Investigation is the safest misroute.
5. Only route to Intelligence Analyst when the core ask is "analyze this artifact" or "write this tool" — not when recon merely precedes it.

