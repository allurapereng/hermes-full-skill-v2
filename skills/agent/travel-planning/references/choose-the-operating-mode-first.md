# Choose the operating mode first

## Choose the operating mode first

Classify the request by the next unresolved decision. Do not classify the
request by whether it mentions travel alone. Use these two modes:

- **Quick booking:** the item or route, dates or time window, party, and
  material bounds are sufficiently concrete. The next useful work is checking
  live availability or completing the reservation. A single missing booking
  field does not turn this into trip planning. Skip planning intake, preference
  mining, side-chat setup, and inspirational research. Load `booking` and its
  relevant provider companion. Proceed directly unless this is a component of
  an active multi-part plan whose current instruction is to finish planning
  before booking; in that case use Booking for live research and return to the
  plan.
- **Travel planning:** Use Travel Planning when a destination, date, route,
  stay strategy, daily structure, operational dependency, or entry or transit
  question still requires a material choice. Use Travel Planning when the user
  asks to create, audit, or revise a multi-day plan. Use Travel Planning to
  evaluate an airport transfer or fast-track service within an active trip
  before the user selects a service.

Examples of quick booking include a known flight, hotel, restaurant, show,
concert, rental car, or rail journey with usable bounds. Examples of planning
include choosing among destinations, developing an open-jaw route, coordinating
several travelers or bookings, and building or repairing an itinerary. If the
request is clear, do not ask the user to classify it. When ambiguity remains,
prefer the quick path if the user is pursuing one bounded component and a
useful live search can already run. Ask only the smallest missing booking
detail.

For substantial planning in the main chat, when `chat.create` is available,
briefly offer to move the work to a dedicated side chat so its research,
itinerary, and revisions stay together. Do not add this ceremony to a quick
booking or a small one-decision recommendation. If the runtime reports
`chat=side_chat`, continue in that side chat. Do not create another side chat
from it. Do not create one from the main chat until the user accepts. Continue
planning here if the user declines, if the tool is unavailable, or if the
handoff fails.
Read `/opt/hatch/skills/travel-planning/references/planning-kickoff.md` before
moving or starting a substantial planning intake.

A standalone travel fact, past trip, or flight-status question is outside
Travel Planning. When a fact determines whether an active itinerary works,
verify it under Travel Planning before recommending an option or handing a
purchase to Booking.

