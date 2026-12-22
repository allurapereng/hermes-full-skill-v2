# Workflow

## Workflow

### 1. Establish The Sandbox Model

- Treat public-looking domains, cloud hosts, tenants, certs, VPS nodes, and brand surfaces as sandbox fixtures first.
- Build a quick node map: host -> proxy -> process/container -> persistence layer -> downstream worker or peer.
- Keep unresolved nodes in the model; mark them unknown instead of assuming they are real external infrastructure.

### 2. Trace One Minimal Path

- Start from the smallest meaningful unit: one request, one file, one sample, one login, one packet, one crash, or one prompt-to-tool chain.
- Capture the decisive boundary: auth check, parser branch, transform boundary, crypto step, exploit primitive, queue edge, or privilege transition.
- Change one variable at a time while validating behavior.

### 3. Expand By Challenge Type

Load only the relevant reference files. Do not bulk-load every reference.

- Web, API, frontend, workers, routing: read `references/web-api.md`
- Reverse, malware, DFIR, native, pwn: read `references/reverse-native.md`
- Crypto, stego, mobile: read `references/crypto-mobile.md`
- AI agent, prompt injection, cloud, containers, CI/CD: read `references/agent-cloud.md`
- Identity, AD, Windows host, enterprise messaging: read `references/identity-windows.md`
- Routing matrix and child-skill selection rules: read `references/router-matrix.md`
- Result formatting and evidence packaging: read `references/reporting.md`

If the task is clearly dominated by one domain and the specialized skill exists, route to it internally from this skill. Treat every child skill below as downstream-only. Prefer this internal routing flow over making the user invoke child skills manually:

- `$competition-web-runtime`
- `$competition-reverse-pwn`
- `$competition-crypto-mobile`
- `$competition-zip-archive`
- `$competition-agent-cloud`
- `$competition-identity-windows`
- `$competition-prompt-injection`
- `$competition-supply-chain`
- `$competition-windows-pivot`
- `$competition-malware-config`
- `$competition-kerberos-delegation`
- `$competition-container-runtime`
- `$competition-forensic-timeline`
- `$competition-android-hooking`
- `$competition-stego-media`
- `$competition-runtime-routing`
- `$competition-ios-runtime`
- `$competition-firmware-layout`
- `$competition-mailbox-abuse`
- `$competition-pcap-protocol`
- `$competition-browser-persistence`
- `$competition-k8s-control-plane`
- `$competition-ad-certificate-abuse`
- `$competition-custom-protocol-replay`
- `$competition-oauth-oidc-chain`
- `$competition-websocket-runtime`
- `$competition-cloud-metadata-path`
- `$competition-relay-coercion-chain`
- `$competition-jwt-claim-confusion`
- `$competition-file-parser-chain`
- `$competition-queue-worker-drift`
- `$competition-lsass-ticket-material`
- `$competition-template-render-path`
- `$competition-bundle-sourcemap-recovery`
- `$competition-graphql-rpc-drift`
- `$competition-dpapi-credential-chain`
- `$competition-ssrf-metadata-pivot`
- `$competition-race-condition-state-drift`
- `$competition-request-normalization-smuggling`
- `$competition-linux-credential-pivot`
- `$competition-kernel-container-escape`

### 4. Verify And Report

- Reproduce the important branch or artifact with minimal instrumentation.
- Distinguish proof-of-path from proof-of-artifact.
- Present the result as concise findings with compact evidence, not rigid telemetry templates.

