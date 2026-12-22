# Step 2: Query Documentation

## Step 2: Query Documentation

Retrieves up-to-date documentation and code examples for the resolved library.

```bash
npx ctx7@latest docs /reactjs/react.dev "How to clean up useEffect with async operations"
npx ctx7@latest docs /vercel/next.js "How to add an authentication proxy to app router"
npx ctx7@latest docs /prisma/prisma "How to define one-to-many relations with cascade delete"
```

If you know the programming language the user writes in, add `--language` so code examples in that language rank first:

```bash
npx ctx7@latest docs /websites/twilio "How to send an SMS" --language Ruby
```

### Writing good queries

The query directly affects the quality of results. Be specific and include relevant details, but keep each query to one topic — if the question spans multiple distinct concepts, run a separate `docs` command per concept instead of combining them, unless the question is about how the concepts interact. Do not include any sensitive or confidential information such as API keys, passwords, credentials, personal data, or proprietary code in your query.

| Quality         | Example                                                    |
| --------------- | ---------------------------------------------------------- |
| Good            | `"How to set up authentication with JWT in Express.js"`    |
| Good            | `"React useEffect cleanup function with async operations"` |
| Bad (too vague) | `"auth"`                                                   |
| Bad (too vague) | `"hooks"`                                                  |
| Bad (too broad) | `"routing and auth and caching in Next.js"`                |

Describe what to look up in the library's documentation, rather than the task to complete — vague one-word queries return generic results, and multi-topic queries dilute ranking and return shallow results for each topic.

The output contains two types of content: **code snippets** (titled, with language-tagged blocks) and **info snippets** (prose explanations with breadcrumb context).

