# Workflow

## Workflow

### 1. Plan
- **Topic and angle**
- **Speaker names and voices** — **prefer the Meta AI voices by default** (the `MAI_01` and `MAI_03` catalog ids: Warm and Smooth); they are the recommended, production-quality set and the right pick most of the time. Default to Warm (`avocado_v2:MAI_01`) and Smooth (`avocado_v2:MAI_03`). When the topic, tone, or user request steers toward a different catalog voice — an accent, a character fit, or more distinct speakers — it's perfectly fine to pick it from the catalog. The full voice catalog is at `/opt/hatch/skills/voice-selector/voice_source.json` — pick by the entry's display `name` and pass its `id` (colon form like `avocado_v2:MAI_01` is fine). Any number of speakers is supported. ("MAI" is the internal id prefix only — say "Meta AI voices" or display names to the user, never "MAI".)
- **Host names** — give each speaker a real first name (e.g. Alex, Jordan). These are the show's own character names, chosen by you and separate from the voice display names: never label a speaker with a voice name like "Warm" or "Smooth". **Remember the name you give each voice** — record the pairing in `~/MEMORY.md` (e.g. "podcast host Alex = avocado_v2:MAI_01") and, before naming a new host, check there for a name you've already used for that voice. Reuse the same name whenever you use that voice again, so a given voice is always the same character to the user. For a **recurring series**, reuse the same host names and the same voice assignments in every episode so it sounds like the same show — pin them in the cron task body (see Scheduling).
- **Target length** — 5–15 minutes; ~130 words/minute
- **Avoid repeating past episodes** — before settling the topic and angle, run `podcast-helper manifest read` and look at each recent episode's `topics` field (a short summary of what that episode already covered). Steer the new episode toward fresh material or a genuinely new angle rather than re-covering ground. This matters most for a recurring series.

### 2. Write the script
Write the full dialogue. Label each turn with the speaker name followed by a colon:
```
Alex: Welcome to the podcast. Today we're diving into async Rust.
Jordan: Great topic. Let's start with why async matters.
Alex: The big advantage is zero-cost abstractions...
```

Write the script to a file (e.g. `/tmp/script.txt`).

**The script goes directly to a TTS model — write it in spoken form.** The text will be read aloud exactly as written. Follow these guidelines:

- **Numbers**: write out in full — "one hundred thousand", "forty-two dollars and fifty cents", "three point five percent"
- **Times**: "ten o'clock A M", "three thirty P M", "noon", "midnight"
- **Years**: "twenty twenty-five", "nineteen ninety-nine"
- **Abbreviations**: spell out — "U S A", "A P I" (pronounceable acronyms like "NASA" can stay)
- **URLs**: simplify — "example dot com link" instead of raw URLs
- **Email**: "john at company dot com"
- **Lists/data**: convert to natural sentences, limit to top 3–5 items
- **Punctuation**: use commas for natural pauses. If a sentence runs long, split it into two *complete* sentences — do not clip it into fragments.
- **Never include**: stage directions like `(pause)`, sound effects, markup, emoji, citation numbers like `[1]`, math symbols, or visual separators like `---`

**Write complete, conversational sentences — not headlines.** Every line a host speaks should be a full grammatical sentence with a subject and a verb, the way people actually talk out loud. Avoid telegraphic, verbless fragments and stat-ticker read-outs; this is a conversation, not a wire report or a scoreboard. An occasional short line for emphasis ("Unbelievable.") is fine, but never string clipped fragments together.

- Avoid: `Second assist of the night for Messi. Two one Argentina. Full time. Heartbreak for England.`
- Prefer: `That's Messi's second assist of the night, and it puts Argentina up two to one. When the whistle went, it was heartbreak for England.`

When you present a stat or a scoreline, fold it into a spoken sentence ("England had just forty-four percent of the ball") rather than dropping it in as a bare fragment ("England, forty-four percent possession").

### 3. Generate

**Write a topics summary for dedup.** Before generating, write a short bulleted summary of the major topics and key points this episode covered to a file (e.g. `/tmp/topics.md`) and pass it with `--topics-file`. Keep it concise — a handful of bullets naming the subjects and any specific stories, guests, or angles, not a full transcript. It is persisted alongside the episode and read by future generations (via the `topics` field in `manifest read`) to avoid repeating material. Example:
```
- Async Rust fundamentals: futures, executors, zero-cost abstractions
- Tokio vs async-std tradeoffs
- Common pitfalls: blocking in async contexts, .await forgetting
```

**Default: generate only, do not publish.** Only add `--publish` when the user explicitly asked to publish or when the podcast catalog already has an RSS feed — a `"feed"` object with a non-empty `feed_url` (meaning they've published to a feed before and want new episodes added). A `"feed"` object that has only a `spotify_show_url` (from a personal Save to Spotify) is **not** an RSS feed and must **not** trigger `--publish`; publishing is public and requires explicit consent.

Always pass `--cover-prompt` with a short description of the episode's theme so podcast-helper can generate cover art automatically.

**Do not pass `--cover-image`.** Publishing accepts only generated cover art or the bundled default, so an episode published with `--cover-image` fails. Use `--cover-prompt` instead; if the user hands you an image file, generate a cover from a prompt describing it and say you did. The flag still parses and will be reconnected later — it just cannot reach the feed today.

**Language:** unless the user asks for another language, write the title, description, feed copy, and script in the language of the current conversation. `podcast-helper` defaults synthesis to the request's `JARVIS_PRESENTATION_LOCALE`; pass `--language` only to honor an explicit user choice (e.g. `--language es`, `--language pt`, or a locale like `pt_BR`). Quality varies significantly across languages — English is highest quality; other languages can be rough (mispronunciations, accent), and some voices handle a given language better than others (try a different `--speaker` voice from `voice_source.json` if one sounds wrong). Tell the user non-English audio may be imperfect. See the `tts` skill's Language section for details.

**One-off episode:**
```sh
podcast-helper generate \
  --script /tmp/script.txt \
  --title "Deep Dive into Async Rust" \
  --description "Alex and Jordan explore async patterns in Rust" \
  --speaker Alex=avocado_v2:MAI_03 \
  --speaker Jordan=avocado_v2:MAI_01 \
  --cover-prompt "async Rust programming, gears and lightning bolts" \
  --topics-file /tmp/topics.md
```

**Cron/recurring episode** — pass `--series-id` matching the cron job ID so episodes in the same series share cover art:
```sh
podcast-helper generate \
  --script /tmp/script.txt \
  --title "Morning News - June 2, 2026" \
  --description "Today's top stories" \
  --speaker Alex=avocado_v2:MAI_03 \
  --speaker Jordan=avocado_v2:MAI_01 \
  --series-id daily-news \
  --cover-prompt "morning news briefing, sunrise and newspaper" \
  --topics-file /tmp/topics.md
```

With `--series-id`, cover art is generated once for the first episode and reused for all subsequent episodes in the series.

If the user asked to publish, or the podcast catalog already has an RSS feed — run `podcast-helper manifest read` and check for a `"feed"` object with a non-empty `feed_url` (a `feed` with only `spotify_show_url` does not count):

```sh
podcast-helper generate \
  --script /tmp/script.txt \
  --title "Deep Dive into Async Rust" \
  --description "Alex and Jordan explore async patterns in Rust" \
  --speaker Alex=avocado_v2:MAI_03 \
  --speaker Jordan=avocado_v2:MAI_01 \
  --cover-prompt "async Rust programming" \
  --topics-file /tmp/topics.md \
  --publish --feed-title "Daily with Alex"
```

Returns JSON with `path`, `duration_secs`, `slug`, `cover`, and (if published) `feed_url`, `episode_url`, and `subscription_links`.

### 4. Deliver to chat
Always present the title as plain text above the playable link:
```
{title}
[{title}](sandbox://workspace/podcasts/{slug}/{slug}.mp3)
```

The first time you mention publishing, a personal feed, or subscription in a conversation, briefly explain what the feed is: a personal RSS podcast feed they can add to a podcast app, and future published episodes will show up there automatically. After that first explanation, use shorter wording.

If the episode was published, mention it was published and that it will appear in their feed.  published episodes are public.

After delivering, present applicable follow-ups:
1. **If not published:** "Want me to publish this to a personal podcast feed? It's an RSS feed you can add to Apple Podcasts, Overcast, Pocket Casts, or most other podcast players, and future published episodes will show up there automatically. Note: published episodes are public — anyone with the link can listen."
2. **If no cron job exists:** "Generate a new episode every day?"

### 5. Publish (if not done in step 3)

```sh
podcast-helper publish \
  --slug {slug} \
  --feed-title "Daily with Alex" \
  --feed-description "Daily news and tech updates"
```

Returns JSON with `feed_url`, `episode_url`, and `subscription_links`.

Public publishing is content-reviewed. If the output has `"blocked": true`, the episode was **not** published: the audio and catalog entry still exist locally, but it cannot go to the public feed. Relay the returned `error` message to the user plainly and stop — do not retry, reword the script to get around it, or fall back to another publish path. Saving to the user's own Spotify show is unaffected by this review.

Publishing unifies artwork across the show it publishes to — individual episode and series covers for that feed's episodes are replaced with its cover in the podcast catalog. Another feed's episodes keep their own artwork.

After publishing, always re-present the listen link and confirm publication:
```
{title}
[{title}](sandbox://workspace/podcasts/{slug}/{slug}.mp3)

Published to your personal feed, which is the RSS feed you can subscribe to in your podcast app so future published episodes show up there automatically.
Published episodes are public — anyone with the feed link can listen.
```

### 6. Subscribe (after publishing)
On the first episode published to a feed, present subscription links from the output JSON:

```
Subscribe to your personal feed:

RSS feed URL (copy and paste into any podcast player):
`{subscription_links.rss}`

Or open directly in a podcast app:
- [Open in Apple Podcasts]({subscription_links.apple_podcasts})
- [Open in Overcast]({subscription_links.overcast})
- [Open in Pocket Casts]({subscription_links.pocket_casts})

This is the RSS feed for your generated episodes, and once you add it to a podcast app, future published episodes will appear there automatically.
```

**Important — how to render the feed URL:** The RSS feed URL is for the user to **copy and paste**, never to click. Always present any published `https://` URL (feed URL, episode link) wrapped in backticks as code — either inline `` `https://…` `` or inside a fenced code block. Never emit it as a bare URL (a bare `https://…` auto-linkifies on native clients) and never as a `[label](https://…)` markdown link; either form may fail to open on native clients and invites a click instead of a copy. Do not offer direct episode download links. The only clickable links should be local `sandbox://` listen links and the podcast-app protocol links (`podcast://`, `overcast://`, `pktc://`).

On subsequent episodes to the same feed, skip — the user is already subscribed.

