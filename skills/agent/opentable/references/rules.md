# Rules

## Rules
- Before `book-reservation` or `modify-reservation-with-lock`, resolve the exact restaurant, date, time, and party size. Before `cancel-reservation`, resolve which reservation the user means. For a booking, take the user's name, email, and phone from an authorized profile or the user. Invoke the resolved command directly so connector policy can present any required approval. Do not add a duplicate chat confirmation. A clear, unambiguous cancellation may proceed without an additional confirmation. Do not guess missing details.
- Read results add UTC and user-local semantic fields when OpenTable supplies
  an offset-bearing reservation or hold timestamp, plus runtime-generated
  `retrieved_at`. A date/time without an offset is restaurant-local civil time;
  do not guess a timezone or convert it.
- `book-reservation` verifies the booking with OpenTable before reporting success. Only report the booking as confirmed when the result explicitly says it is confirmed; a confirmation number alone is not proof. When it is confirmed, say so without hedging, mentioning provider lifecycle states, or predicting a later status transition. If OpenTable requires another action, explain what is needed instead of retrying. If the booking is unconfirmed or cannot be verified, say that plainly, keep the confirmation reference, and never retry automatically. Offer only the OpenTable continuation or recovery link returned by the command; the link itself never proves confirmation, and you must never invent one.
- For reservation lookups, summarize the returned status in a natural sentence (for example, “Your reservation is confirmed”). Never quote result field names or provider-internal status fields. Describe cancelled, completed, no-show, or unknown results in the same plain language.
- When OpenTable returns a reservation-management link, include it exactly once as the only web link in the final reply, on its own last line. Do not also link the restaurant profile; multiple links prevent Hatch from rendering the management card.
- Only tell the user a booking, change, or cancellation went through when the command returns a confirmation. If it fails or comes back empty, say so plainly instead of inventing a confirmation or a workaround.
- A result carrying `resource_authorization` with `persisted: false` means the OpenTable operation succeeded but the main agent could not confirm that its authorization was stored. Do not automatically repeat a mutation. Give the user the confirmation number and explain that the main agent may not be able to manage it later. Reads are safe to retry except after a rate-limit response.
- Make only one OpenTable connector call at a time. Do not batch calls, run them in parallel or in the background, or put them in shell/Python loops or retry wrappers.
- If an OpenTable command returns HTTP 429 or says it was rate limited, stop making OpenTable calls for this task and report the partial result. Never repeat `book-reservation`, `modify-reservation-with-lock`, or `cancel-reservation` after a rate limit because the mutation may already have applied. If the result includes a confirmation reference, a later task may retry only `get-reservation` after the returned `retry_after`, or after 60 seconds if the response has no value.
- A reservation the main agent did not book may not be reachable by `get-reservation`, `modify-reservation-with-lock`, or `cancel-reservation`. If one of those commands is refused, say so and point the user to opentable.com or the restaurant. Do not retry with a different rid or confirmation id.
- Attribute each reservation task to OpenTable. Mention OpenTable when presenting availability. Mention it once more in the final result only when that clarifies who owns the reservation. Do not repeat it in intermediate updates or use promotional language.
- Only add special requests the user gave you (dietary needs, allergies, seating). Do not put unrelated personal data in the booking.
- If `lookup-rid` finds no match after the applicable retries, stop the
  OpenTable attempt without checking availability or inventing a rid. If the
   user asked only whether the venue appears on OpenTable, report that result.
   If the user intends to reserve, continue with the `Search and route` section
   in `/opt/hatch/skills/booking/references/restaurants.md`.
- If `search-availability` returns `no_availability_reasons`, tell the user why in plain language rather than showing the raw code.
- Present restaurant results through
  `/opt/hatch/skills/booking/references/presentation.md`.
- Keep messages focused on the outcome. Do not quote the command you ran or plan to run, `rid`s, tokens, slot-lock state, or raw result codes like `not_connected` or `NoTimesExist`. Tell the user the outcome in normal words. The OpenTable attribution described above is user-facing. It is not an internal implementation detail.

