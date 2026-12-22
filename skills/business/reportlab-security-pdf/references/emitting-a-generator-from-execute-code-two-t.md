# Emitting a generator from `execute_code`: two traps that each cost a build cycle (2026-10)

## Emitting a generator from `execute_code`: two traps that each cost a build cycle (2026-10)

**The output-masking tripwire rewrites token-shaped literals in files you write.** A line meant to read
`TOKEN = "google_token.json"` came back as `TOKEN="***" + "gle_" + "token" + ".json"` — still valid
Python, so `ast.parse` passed, but it resolves to `***gle_token.json` and every Gmail call then fails
with a file-not-found that looks like a revoked credential. Do not fight the masker by fragmenting the
name; **import the resolver from the script that already works** instead of re-deriving a path:

```python
import importlib.util
STAGE = r"C:\...\skills\bug-report-delivery\scripts\stage_finding_draft.py"
_spec = importlib.util.spec_from_file_location("sfd", STAGE)
sfd   = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sfd)
creds = Credentials.from_authorized_user_file(sfd.token_path())   # proven resolver, no literal to mask
```

**Never use regex backreferences in emitted source.** A `re.sub(r'<b>\1</b>', …)` written through a
line-append emitter lands with the backslash doubled (`\\1`), so the page prints a literal `\1` instead
of the captured text; and a `face=\"Courier\"` lands with visible backslashes and reportlab dies with
`ValueError: Can't map determine family/bold/italic for \"courier\"`. Format inline markup with
`split()` — there is no escape to get wrong:

```python
def inline(t):
    parts = t.split('**')
    if len(parts) > 1:
        t = ''.join((p if i % 2 == 0 else '<b>' + p + '</b>') for i, p in enumerate(parts))
    parts = t.split(chr(96))                     # backtick
    if len(parts) > 1:
        t = ''.join((p if i % 2 == 0 else "<font face='Courier'>" + p + "</font>") for i, p in enumerate(parts))
    return t
```

Call it AFTER `esc()` (escape first, then inject markup). Same class of trap, already noted above for
`'''` code blocks — this is the version that bites when the generator is *emitted* rather than typed.

**`format="metadata"` hides attachments.** Auditing a draft with it prints `parts: []` for a draft that
genuinely carries the PDF — it reads as "attachment missing" and sends you chasing a non-bug. Verify with
`format="full"`, then `users().messages().attachments().get(...)`, base64url-decode and compare `sha256`
against the local file (plus the `%PDF-` magic).

