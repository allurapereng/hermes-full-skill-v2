## ESCALATE ONLY WHAT YOU ACTUALLY RAN

Before raising severity, spend the requests on real escalation attempts, then report them as results:

- Run the exploit-shaped test: prompt-injection / output-hijack on an LLM-backed endpoint, cache-poisoning of a key that
  is actually rendered, cross-object read, replay, drain. If it fails, **write the failure into the report**
  ("what I tried and what did not work, so you do not have to re-test") and keep the original severity.
- Measure the limits you rely on: rate-limit absence (N rapid requests, count the 429s), input-size acceptance, allow-lists.
  Numbers, not adjectives.
- If a rendered surface is not proven to consume the poisoned value, that is a **residual risk** paragraph, never a claim.
  "This would rise to High/Critical if any surface renders these values" is honest; "stored XSS" is not.

---

