# Ticket standard

Used by `/ba:draft-ticket` (to write) and `/ba:check-ticket` (to review). If the BA home contains `ticket-standard.md`, that file replaces this one: teams can keep their own.

## Draft format

```markdown
**Type:** Story | Task | Bug | Epic
**Summary:** <verb + object + context, under 100 characters>
**Project:** <key>    **Priority:** <if known>    **Labels / components:** <if known>

## Background
Why this is needed, for whom, and what happens today. Link the source documents.

## Requirement
As a <role>, I want <capability>, so that <benefit>.   (stories)
Steps to reproduce / expected / actual / environment.    (bugs)

## Scope
- In scope: ...
- Out of scope: ...

## Business rules
- BR-x: <rule> (source: <brief id> → <section>)

## Acceptance criteria
1. Given <context>, when <action>, then <observable result>.
2. ...

## Test cases
| # | Case | Steps / data | Expected |
|---|---|---|---|
| 1 | Happy path | ... | ... |
| 2 | Boundary / invalid input | ... | ... |
| 3 | Permission / role | ... | ... |

## Data and dependencies
Fields, validation, sample data, APIs, other tickets, teams, release constraints.

## Open questions
- <anything still unconfirmed, with who should answer>

## Sources
- <source id>: <section / file / page>
```

## Readiness checklist

Score each item **OK**, **Weak** (present but vague or untestable) or **Missing**.

| # | Item | What "OK" means |
|---|---|---|
| 1 | Summary | Says what changes and where; no "fix bug" / "update page" |
| 2 | Background / value | Why, and for whom |
| 3 | Requirement | One clear capability; a bug has steps, expected, actual, environment |
| 4 | Scope | In and out of scope stated; small enough for one sprint |
| 5 | Business rules | Every rule the change touches is listed and matches the source documents |
| 6 | Acceptance criteria | Each one is testable, has an observable result, no "should work properly" |
| 7 | Coverage of ACs | Happy path, validation/boundaries, errors, permissions/roles, empty states |
| 8 | Test cases | At least one per AC, with data and expected result |
| 9 | Data | Fields, formats, limits, defaults, sample values |
| 10 | Dependencies | Other tickets, APIs, teams, migrations, feature flags |
| 11 | UI / UX | Mockup or description when there is a screen change; else "n/a" |
| 12 | Non-functional | Performance, security, audit, localisation when relevant; else "n/a" |
| 13 | Jira fields | Type, parent/epic, priority, assignee/team, estimate as the project requires |
| 14 | Open questions | None left that would block development |

Verdict: **Ready** (no Missing, at most two Weak outside items 3, 5, 6), **Almost ready**, or **Not ready** (anything Missing in items 3, 5, 6, 8).
