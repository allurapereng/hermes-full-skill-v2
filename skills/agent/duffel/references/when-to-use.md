# When to Use

## When to Use
Use Duffel to search, book, pay for, or manage flights.

For a user-facing flight search or booking, first read
`/opt/hatch/skills/booking/SKILL.md`,
`/opt/hatch/skills/booking/references/flights.md`, and
`/opt/hatch/skills/booking/references/presentation.md`. Those files define the
discovery, privacy, presentation, and commitment rules. Use this file for the
Duffel CLI contract. Do not emit HTML, call `create_options`, or duplicate
flight choices in another widget; the native flight widget owns flight
selection and uses the action chosen for the current flow.

Use only this public CLI surface:

```text
search
seat-options
validate-booking
book
booking-status
cancellation-quote
cancel-booking
```

Do not invent identifiers, call undocumented endpoints, or expose `off_`, `ord_`,
or `ore_` ids to users. Do not show a Duffel command. Keep sensitive values out
of chat unless the booking JSON, `validate-booking`, or `book` accepts them for
the active checkout. Never request payment-card data or account credentials.
Run each search command directly into a distinct temporary JSON file;
do not pipe the search through `head` or a parser, which can hide errors or
required offer data. After the direct search succeeds, a read-only command may
inspect the saved JSON to group and rank offers, but it must not overwrite the
file. Reuse the unchanged file for presentation. If an earlier search was
piped, truncated, reduced, or overwritten, do not repeat it in the same turn;
explain that a complete result was not retained and ask the user to continue in
a new turn. A hand-built summary is not sufficient input for the required
structured flight list.

