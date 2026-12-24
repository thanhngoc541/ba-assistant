# Using the BA Assistant with an agent other than Claude Code

These skills were written for Claude Code and installed for another agent with `install.mjs`. Everything works the same except what is listed here. The commands below come from each tool's documentation (December 2026); only the Claude Code path is tested by the author.

## Calling a skill

| Agent | How |
|---|---|
| Codex | `$ba-setup`, or `/skills` to pick one |
| Gemini CLI, Antigravity CLI | ask in words ("set up the BA assistant"); the agent offers the skill and asks to activate it |
| Grok Build | `/ba-setup` |

Where the text of a skill or guide says `/ba:name`, the skill here is `ba-name`. Where a skill offers a button or "the question tool" (for example **Create in Jira**), ask the same question in plain text and wait for a clear yes.

## The library works everywhere

The plugin has no scripts: every library operation is done by the agent itself with its file tools and shell, as `library.md` in this folder describes. The library (`~/.ba-assistant`, or `.ba` in a project), local files and folders, GitHub repos through `git` and web pages need nothing agent-specific.

Do the "Before every BA task" steps of `library.md` at the start of each BA task, as on Claude.

## Connections are MCP servers

On Claude these are "connectors". Here each one is an MCP server the BA adds to their agent and signs in to themselves. Never ask for a password or token in chat.

**Jira and Confluence** (Atlassian's remote server):

| Agent | Add it |
|---|---|
| Codex | `codex mcp add atlassian --url https://mcp.atlassian.com/v2/mcp`, then `codex mcp login atlassian` |
| Gemini CLI | `gemini mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`, then `/mcp auth atlassian` in a session |
| Grok Build | `grok mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp` |
| Antigravity CLI | add a server with `"serverUrl": "https://mcp.atlassian.com/v2/mcp"` to `.agents/mcp_config.json` |

**Slack and Google Drive / Docs:** use the MCP server your organisation provides for them, added the same way. If there is none, the features that need them are unavailable here: export the document to a file (Markdown, PDF, DOCX) and add the file instead; show the digest in the session instead of posting it.

**Claude artifacts** exist only in Claude. An artifact link cannot be added as a source here: ask for an export.

A connection counts as working only when one harmless read through it succeeds now. In the `ba-setup` checklist, show a connection with no MCP server as ⚠️ with the line above, not as an error.

## Schedules

There is no scheduling tool here. For the automatic sync and the 8:00 digest, the BA creates a job with their operating system's scheduler (cron, launchd, Task Scheduler) that starts the agent without a person:

| Agent | Command for the job |
|---|---|
| Codex | `codex exec "Run the ba-sync-sources skill for all sources, in unattended mode"` |
| Gemini CLI | `gemini -p "Run the ba-sync-sources skill for all sources, in unattended mode"` |
| Antigravity CLI | `agy -p "Run the ba-sync-sources skill for all sources, in unattended mode"` |
| Grok Build | `grok -p "Run the ba-sync-sources skill for all sources, in unattended mode"` |

Example (cron, weekdays 07:30): `30 7 * * 1-5 cd ~ && codex exec "Run the ba-sync-sources skill for all sources, in unattended mode"`.

Tell the BA plainly: the job runs only while the computer is on; an unattended session can use only MCP servers that were signed in beforehand; and by default such a session may not be allowed to write files or post anywhere, so check the agent's own approval settings. Show them the command and let them create the job: do not install a scheduled job yourself without a clear yes.

## Updating and removing

Run the installer again to update. `node install.mjs --uninstall` (with the same `--project` / `--target` / `--dir` as the install) removes the skills and this folder. The library is never touched.
