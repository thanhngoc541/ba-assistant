---
name: check-rules
description: Check business rules against the BA library - list the rules for a topic, test a requirement, ticket or scenario against them, find conflicts between documents, or compare the documented rule with what the source code actually does. Use when the BA asks "what are the business rules for...", "does this break any rule", "is this consistent with the spec", "do the docs agree", or "does the code follow the rule".
argument-hint: "<topic | ISSUE-KEY | requirement or scenario>"
---

# Check business rules

Input: `$ARGUMENTS` (a topic, an issue key, or a requirement / scenario to test).

`BA` means: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ba.py"` (if `python3` is not found, `python`). Python is optional: if neither runs, do the same operation by hand as described in `${CLAUDE_PLUGIN_ROOT}/references/library.md` and carry on.

Customization: if `<BA home>/custom/instructions.md` exists, read it first and follow it. A file in `<BA home>/custom/` with the same name as a built-in template replaces it, and settings from `BA config` (such as `language`) apply. Details and limits: `${CLAUDE_PLUGIN_ROOT}/references/customization.md`.

## Steps

1. `BA list --json`; read the briefs' "Business rules found" sections for the topic, then confirm each relevant rule in the source itself (wording, conditions, exceptions, effective dates). Search the sources for rules the briefs missed.
2. Pick the mode from the input:

   **Topic → rule catalogue.** A table: rule id, rule in one sentence, conditions and exceptions, source location, last synced. Group by area.

   **Ticket or requirement → compliance check.** For an issue key, read the ticket with the Atlassian connector. For each rule that applies: **Complies**, **Violates**, **Not addressed** (the ticket is silent and should not be), or **Unclear**, with the ticket text and the rule text side by side.

   **Scenario → walk-through.** Apply the rules step by step to the scenario's data and state the outcome, showing which rule decided each step. If a needed value is missing, ask for it; do not assume it.

3. **Conflicts between sources.** Where two sources state different rules for the same thing, show both with locations and sync dates, and say which looks authoritative and why (newer, owned by the business, marked approved). Leave the decision to the BA.
4. **Documents vs code** (only when a source code repository is in the library): find where the rule is implemented in the local copy (`BA show <id>` → `cache_path`; `BA fetch <id>` to refresh) and report whether the code matches: file and line, what the code does, how it differs. Say clearly when you could not find the implementation; that is not proof the rule is unimplemented.

## Output

Lead with the verdict in one or two sentences (e.g. "2 of 9 rules violated, 1 conflict between documents"), then the table, then recommended actions: tickets to fix (`/ba:check-ticket`), documents to correct, questions for the rule owner.

## Rules

- Every rule you state carries its source location. A rule you cannot find in a source is "not documented", even if it is common practice.
- If a relevant source has not been synced for more than a few days, run `BA check <id>` and mention a pending change before relying on it.
- This skill reads only. It changes neither Jira nor the documents.
