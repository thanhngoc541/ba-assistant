---
name: sources
description: List the documents and references in the BA library, show the brief of one, or remove one. Use when the BA asks "what sources do we have", "show the brief for X", "which docs do you know", or "remove this source".
argument-hint: "[source id | remove <id>]"
---

# BA library overview

Input: `$ARGUMENTS`

`BA <operation>` names a library operation described in `${CLAUDE_PLUGIN_ROOT}/references/library.md`. There is no script: do each one yourself with your file tools and shell, as that file says. Do its "Before every BA task" steps first.

Customization: if `<BA home>/custom/instructions.md` exists, read it first and follow it. A file in `<BA home>/custom/` with the same name as a built-in template replaces it, and settings from `BA config` (such as `language`) apply. Details and limits: `${CLAUDE_PLUGIN_ROOT}/references/customization.md`.

- **No argument:** run `BA list --json` and show a table: id, type, title, purpose, last synced. Flag sources not synced for more than 14 days and suggest `/ba:sync-sources`. If the library is empty, explain `/ba:add-source <link or path>` with one example per type (GitHub repo, Markdown file, Confluence page, Google Doc, artifact).
- **A source id:** `BA show <id>`, then show its brief (`brief_path`) as it is.
- **`remove <id>`:** show the source's title and location, confirm with the BA that this is the one to remove, then `BA remove <id>`. This removes it from the library only: the original document is not touched.

Also show where the library is stored (`BA home`).
