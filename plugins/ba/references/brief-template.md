# Brief template

One brief per source, saved at the `brief_path` the script returns. Keep it under about 80 lines: it is a map for finding things later, not a copy of the source. Write it in the language the BA uses.

```markdown
# <Title>

- **Source:** <link or path> (<type>)
- **Version read:** <fingerprint> on <date>
- **Owner / audience:** <team or person, if stated in the source; otherwise "not stated">

## What this is
Two or three sentences: what the source covers and how trustworthy/current it looks.

## What to do with it
- Use it for: <the kinds of BA questions and tickets this source answers>
- Do not use it for: <topics it does not cover, or parts that look outdated>
- Suggested next steps: <e.g. "check ticket WPB-12 against section 3", "rules in §4 conflict with the pricing page: confirm with the owner">

## Map
| Topic | Where (section / file / page) |
|---|---|
| ... | ... |

## Business rules found
- BR-1: <rule, in one sentence> (<where>)
- BR-2: ...

## Terms
- <term>: <meaning>

## Open questions and gaps
- <things the source leaves unclear, contradicts, or marks as TODO>

## Not read
- <parts skipped because of size, with a reason>
```

Rules:

- Every business rule and fact carries a location (section heading, file path, page title) so it can be cited later.
- If the source says nothing about owner, date or status, write "not stated". Do not guess.
- When a brief is updated after a sync, add a `## Changes` section at the bottom: date, what changed, and what it affects (rules, open tickets).
