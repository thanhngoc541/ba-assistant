---
name: help
description: Show what the BA Assistant can do, the current state of the library and schedules, and the best next step. Use when the BA asks "what can you do", "how do I use the BA plugin", "help", "which commands are there", or seems unsure where to start.
---

# BA Assistant: overview

`BA` means: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ba.py"` (if `python3` is not found, `python`). Python is optional: if neither runs, do the same operation by hand as described in `${CLAUDE_PLUGIN_ROOT}/references/library.md` and carry on.

Customization: if `<BA home>/custom/instructions.md` exists, read it first and follow it. A file in `<BA home>/custom/` with the same name as a built-in template replaces it, and settings from `BA config` (such as `language`) apply. Details and limits: `${CLAUDE_PLUGIN_ROOT}/references/customization.md`.

Reply in the BA's language, short enough to read in a minute.

1. **Where things stand.** From `BA list --json` and `BA config`, in three or four lines: how many sources are in the library and when they were last synced, the default Jira project and Slack channel if set, and whether automatic sync and the daily digest are scheduled. Do not test connections here; point to `/ba:setup check` for that.

2. **What you can ask for**, as this table (translate the right-hand column):

   | Command | Use it to |
   |---|---|
   | `/ba:setup` | check connections, set the Jira project and Slack channel, schedule automatic sync and the 8:00 digest |
   | `/ba:add-source <link or path>` | add a GitHub repo, file, Confluence page, Google Doc, artifact or web page |
   | `/ba:sync-sources` | check the sources for changes and update the briefs |
   | `/ba:sources` | see the library, read a brief, remove a source |
   | `/ba:ask <question>` | get an answer from the documents, with citations |
   | `/ba:draft-ticket <requirement>` | analyse a requirement and draft a Jira ticket, then create it with one click |
   | `/ba:check-ticket <KEY>` | check a ticket has enough data, acceptance criteria and test cases |
   | `/ba:check-rules <topic or KEY>` | list business rules, check a ticket or scenario against them |
   | `/ba:impact <change>` | see which rules, documents and tickets a change affects |
   | `/ba:daily-digest` | summarise yesterday's Jira changes for Slack |
   | `/ba:customize` | change the language, team rules, ticket template, default Jira fields, digest layout |

   Add that plain language works too: "is WPB-123 ready?", "add this page as a reference".

3. **One suggested next step**, chosen from the state: nothing set up → `/ba:setup`; no sources → `/ba:add-source` with an example; sources stale → `/ba:sync-sources`; otherwise an example `/ba:ask` or `/ba:draft-ticket` phrased for their project.
