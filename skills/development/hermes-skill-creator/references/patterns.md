# Authoring Patterns

## Section contract

| Section | Carries | Fails when |
|---|---|---|
| intro | one sentence, what + for whom | it restates the title |
| When to Use | user phrasings, required state, the "not for" boundary | it says "when you need this" |
| Quick Reference | the commands/endpoints/flags covering 80% of runs | it is prose |
| Procedure | numbered imperatives naming the tool to call | steps are goals, not actions |
| Pitfalls | rule + one clause of why, attached to the step it affects | it becomes a changelog |
| Verification | a runnable check and the observable end state | "make sure it worked" |

## Progressive disclosure

Three levels: `skills_list()` returns name + description + category (~3k tokens
for the whole catalog), `skill_view(name)` returns the body, `skill_view(name, path)`
returns one reference file. Budget accordingly: the description is always loaded,
the body is loaded on trigger, references are loaded only when a step needs them.

Push to `references/` when the body nears ~24k chars. Name files by topic
(`references/pagination.md`), extend them in place rather than adding
`pagination-2.md`, and link every one of them from the body — an unlinked
reference is dead weight.

For a large source (a book, a spec, a docs corpus) the right shape is a
**knowledge-base skill**: lean `SKILL.md` carrying the core mental models plus an
index, one distilled file per chapter or topic under `references/`, optionally a
glossary. Synthesize structure — frameworks, decision rules, anti-patterns —
never reproduce source passages.

## Token substitution

| Token | Replaced with |
|---|---|
| the skill-dir token | absolute path to the skill's directory |
| the session-id token | the active session id, left intact when there is no session |

Substitution happens in the `SKILL.md` body at load time, so write the literal
token only inside commands you want executed; in prose, name the variable bare.
The activation message also exposes `[Skill directory: /abs/path]`.
Disable globally with `skills.template_vars: false`.

Inline shell `` !`cmd` `` injects stdout into the body before the agent reads it,
but is off by default (`skills.inline_shell: true`, `inline_shell_timeout`),
runs on the host without approval, caps output at 4000 chars, and never expands
for community-hub installs or trees whose `.hub/lock.json` is unreadable. Do not
build a procedure that depends on it.

## Media delivery

A bare absolute media path in a response is auto-detected, stripped from the text,
and delivered natively (Telegram photo, Discord attachment). Add `[[as_document]]`
anywhere in the response — typically the last line — to deliver every media path
in that response as a file attachment instead, which is what you want for
high-resolution screenshots, charts, and pixel-accurate diagrams that preview
compression would destroy. `[[audio_as_voice]]` promotes audio to a native voice
bubble. Both directives are all-or-nothing per response and are stripped before delivery.

## Helper scripts

Ship the parser. XML/JSON extraction, scoring, retry/backoff, and anything with
branching logic goes in `scripts/` and is invoked by absolute path through the
skill-dir token. Prefer stdlib Python and `curl`. If a dependency is unavoidable,
document the exact install command in the Procedure and keep the skill functional
enough to report the missing dependency clearly.

## Anti-patterns

- Restating `AGENTS.md`, tool schemas, or generic prompting advice.
- "The agent should figure out ..." — if it is deterministic, write the command.
- One mega-skill covering three concerns; split it and group with a bundle.
- Describing what to do without naming the Hermes tool that does it.
- Copying a vendor README verbatim instead of distilling the decision rules.
- Describing a tool that does not exist on the machine the skill runs on — check
  with `command -v` and write the measured inventory into a reference file instead.
