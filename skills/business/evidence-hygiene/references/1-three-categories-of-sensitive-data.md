# 1. Three Categories of Sensitive Data

## 1. Three Categories of Sensitive Data

Every PoC artifact (screenshot, HAR, raw HTTP request, terminal transcript) potentially contains data that needs different treatment.

| Category | Examples | Treatment |
|---|---|---|
| **Your-account secrets** | Session cookies, OAuth tokens, refresh tokens, API keys | Always redact. Even in private bug-bounty platform attachments. Your account, your session — protect it. |
| **Other users' PII** | Real names, emails, phone numbers, addresses, profile photos, account IDs | Redact unless explicitly demonstrating cross-account impact. Even then, mask faces and minimize the data you display. |
| **Target-leaked secrets** | Keys/tokens/app IDs the *vendor or their customer* exposed to you (pre-auth config endpoints, JS bundles, public repos, misconfigured buckets) | Redact harder than your own — see §1.1. Policies often impose an explicit duty to delete all copies. |
| **Triager-useful metadata** | Trace IDs (`x-datadog-trace-id`), request IDs, server timestamps, your test account UID/email, GraphQL operation names, response shapes | **Leave visible** — these help the triager correlate to logs and reproduce. |
| **Test-account passwords (limited use)** | Throwaway passwords on a test account (e.g., `Testing@5678`) | Acceptable in screenshots if you rotate immediately after submission so the value shown is dead. Don't leave real-use passwords in evidence. |

### 1.1 Target-leaked secrets — the category people forget

Your own cookie has an exit: rotate it. Other users' PII has an exit: mask it. **A secret
the target leaked to you has no exit — you are now a custodian of it**, and most programs
say so in writing. Typical clause: *"if you inadvertently access sensitive information
(credentials, message content, personal information), you must immediately stop, report
the exposure, and permanently delete all copies"* — with the data forbidden from being
saved, stored, transferred, shared, or placed in public locations, sometimes with
**third-party / AI tools named explicitly**.

Practical protocol:

1. **In the report, prove possession without republishing.** Show the key name plus a
   truncated prefix and a hash:
   ```
   googleDrivePickerConfig.devKey = "D9K5nAIr…"   sha256:1f9c3ab2…
   ```
   The hash is verifiable by the vendor against their own value; the secret never leaves
   the report. Do NOT paste the raw value into the report body, a screenshot, or a chat.
2. **Never attach the raw dump.** If the finding is "this endpoint returns tenant
   configuration", the repro is one request and a redacted excerpt — not
   `settings_full/*.json` for every host you found.
3. **Least-data framing.** "This endpoint leaks the tenant config, including a
   third-party API key (redacted above)" beats "63 hosts leaked full configuration".
   Enumeration depth is what turns a valid finding into a policy problem, and it adds
   nothing to reproducibility.
4. **Watch for the two clauses in the policy**: (a) "all evidence must be contained within
   the report — do not host on external services"; (b) the third-party/AI-tool destination
   prohibition. If your workflow pipelines raw dumps through any external service or
   model, extract the minimum (field name + prefix + hash) BEFORE handing anything off.
5. **Delete the local copies** once the report is submitted/accepted — keep only the
   redacted artifact. The duty survives the payout.
6. **Do not "prove" a leaked third-party key by using it** against the third party's API
   beyond a bare validity call. Exercising it is unauthorised testing of a third party:
   outside scope, outside safe harbour, and a much bigger problem than the finding.
7. **Report the exposure even when the finding itself is Informative.** The duty to notify
   is separate from whether the program pays for it.

---

