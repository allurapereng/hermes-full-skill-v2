# CodeBuddy CN — Source Patches for 9router

Two patches to 9router source that are NOT in upstream. After `git pull`, re-check and re-apply these if lost.

---

## 1. Provider Test Endpoint (`src/app/api/providers/[id]/test/testUtils.js`)

### Problem
`codebuddy-cn` is registered in `OAUTH_TEST_CONFIG` with `{ tokenExists: true }`, but when a connection is created with `authType: "apikey"`, the test runner calls `testApiKeyConnection()` which has a switch statement that lacks a `case "codebuddy-cn"` → falls through to `default: { valid: false, error: "Provider test not supported" }`.

Dashboard shows red "failed: Provider test not supported" notification despite the connection working perfectly.

### Fix — Add case before `default:` in `testApiKeyConnection()` switch:

```js
      case "codebuddy-cn": {
        // CodeBuddy CN uses stream-only API — test with stream:true
        const res = await fetchWithConnectionProxy("https://copilot.tencent.com/v2/chat/completions", {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${connection.apiKey}`,
            "Content-Type": "application/json",
            "X-Product": "SaaS",
            "X-IDE-Type": "CLI",
          },
          body: JSON.stringify({ model: "glm-5.2", stream: true, messages: [{ role: "user", content: "ping" }], max_tokens: 1 }),
        }, effectiveProxy);
        // 200 = valid; 401/403 = bad key
        const valid = res.status !== 401 && res.status !== 403;
        return { valid, error: valid ? null : "Invalid API key" };
      }
      default:
        return { valid: false, error: "Provider test not supported" };
```

Insert the `case "codebuddy-cn"` block BEFORE the `default:` line in the switch inside `testApiKeyConnection()`.

### Verify
```bash
# After build + restart
curl -s http://127.0.0.1:20127/api/providers/<CONNECTION_ID>/test \
  -X POST -b /tmp/9r_cookies.txt
# Expected: {"valid":true,"error":null,"refreshed":false}
```

---

## 2. Google Fonts Build Failure (`src/app/layout.js`)

### Problem
`npm run build` fails with:
```
src/app/layout.js
`next/font` error:
Failed to fetch `Inter` from Google Fonts.
```
Happens when VPS cannot reach `fonts.googleapis.com` (network restriction / firewall).

### Fix — Replace Google Font import with system font mock

**Original (lines 1-15):**
```js
import { Inter } from "next/font/google";
import { GoogleAnalytics } from "@next/third-parties/google";
import "material-symbols/outlined.css";
import "./globals.css";
import { ThemeProvider } from "@/shared/components/ThemeProvider";
import "@/lib/network/initOutboundProxy";
import "@/shared/services/bootstrap";
import { initConsoleLogCapture } from "@/lib/consoleLogBuffer";
import { RuntimeI18nProvider } from "@/i18n/RuntimeI18nProvider";

initConsoleLogCapture();

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
});
```

**Patched:**
```js
import { GoogleAnalytics } from "@next/third-parties/google";
import "material-symbols/outlined.css";
import "./globals.css";
import { ThemeProvider } from "@/shared/components/ThemeProvider";
import "@/lib/network/initOutboundProxy";
import "@/shared/services/bootstrap";
import { initConsoleLogCapture } from "@/lib/consoleLogBuffer";
import { RuntimeI18nProvider } from "@/i18n/RuntimeI18nProvider";

initConsoleLogCapture();

// Use system font stack instead of Google Fonts (avoids build-time network fetch)
const inter = { variable: "--font-inter", className: "" };
```

Changes:
1. Remove `import { Inter } from "next/font/google";`
2. Replace `Inter({ subsets: [...], variable: "..." })` with `{ variable: "--font-inter", className: "" }`

---

## 3. CodeBuddy CN vs CodeBuddy INTL — Key Differences

| Aspect | `cbcn` (.cn) | `cbai` (.ai) |
|--------|-------------|-------------|
| API key prefix | `ck_` | `ck_` (but rejected with 401 "not_found") |
| System message required | NO | YES — without it, 400 code:11101 "Parse message failed" → auto model-lock |
| forceStream aggregation | Built-in in 9router | Built-in, but model-lock from missing system msg is the real problem |
| Chunk JS patching needed | NO | YES (friend's approach: patch 318.js module 51349 to auto-inject system message) |
| Domain | `copilot.tencent.com` / `www.codebuddy.cn` | `www.codebuddy.ai` |
| Priority | Use this when you have `ck_` keys | Avoid unless specifically needed |

### Root cause of friend's model-lock issue (cbai)
CodeBuddy API wajib pesan `role:"system"` di setiap request. Kalau cuma user message → balas 400 code:11101 "Parse message failed". 9router anggap itu error akun → auto-lock semua model (modelLock_* numpuk). Fix: patch chunk JS untuk auto-inject system message, ATAU just use `cbcn` instead which doesn't have this requirement.

---

## Post-Build Checklist

After applying patches + `npm run build`:
1. `cp -r .next/static .next/standalone/.next/static` (static assets)
2. `pm2 restart 9router`
3. Wait 3-5s for startup
4. `curl -s http://127.0.0.1:20127/v1/models | python3 -m json.tool | grep cbcn` — verify cbcn models appear
5. `curl -s http://127.0.0.1:20127/api/providers/<ID>/test -X POST -b /tmp/9r_cookies.txt` — verify test returns `valid: true`
6. `curl -s http://127.0.0.1:20127/v1/chat/completions -X POST -H "Content-Type: application/json" -d '{"model":"cbcn/glm-5.2","stream":false,"messages":[{"role":"user","content":"say OK"}],"max_tokens":10}'` — verify actual inference works
