# Connections: what each one is for, how to check it, how to install it

Used by `/ba:setup` (full checklist) and `/ba:add-source` (the one connection a new source needs).

`BA doctor` checks the local tools (Python, git, GitHub CLI, library folder; without Python, run those checks yourself as described in `library.md`) and lists which connections the registered sources depend on. The connectors themselves can only be checked by you: a connector is **Working** only if one harmless read through it succeeds in this session.

## Checklist

| # | Connection | Needed for | Required? | How to check |
|---|---|---|---|---|
| 1 | Python 3.10+ | faster, stricter library bookkeeping | No (recommended) | `python3 --version` or `python --version` |
| 2 | git | GitHub repo sources | For GitHub sources | `git --version` |
| 3 | GitHub access | private GitHub repos, "what changed" on sync | For private repos | `BA doctor` (`gh auth status`), or a GitHub connector tool answers |
| 4 | Atlassian (Jira + Confluence) | Confluence sources, reading/creating tickets, the digest | For Jira/Confluence features | list accessible Atlassian sites, or get the current user |
| 5 | Google Drive / Docs | Google Docs, Sheets, Slides sources | For Google sources | a Drive/Docs connector tool is available and can read one file's metadata |
| 6 | Slack | the daily digest | For the digest | look up the target channel |
| 7 | Artifacts | Claude artifact sources | For artifact sources | an artifact read tool is available |
| 8 | Scheduled tasks | automatic sync, the 8:00 digest | For the schedules | a scheduled-task tool is available |

Show the result to the BA as a checklist, one line each:

```
✅ Python 3.12                        (optional: show ⚠️, never ❌, when missing)
✅ git
❌ GitHub access: not signed in      → needed for private repos
✅ Atlassian: site acme.atlassian.net
⚠️ Google Drive: not connected       → only needed for Google Docs sources
❌ Slack: not connected              → needed for the daily digest
```

Use ❌ when a feature the BA has asked for or already uses depends on it (a registered source of that type, the digest being set up), ⚠️ when it is simply not connected and nothing needs it yet.

## How to install each one

**Adding a connector in the Claude desktop or web app** (referred to below as "add the X connector"): in a chat click **+** → **Connectors** → **Manage connectors** (or open https://claude.ai/customize/connectors), click **+**, choose the connector, then **Connect**, and follow the sign-in prompts. Connectors added to the Claude account are also available in Claude Code when signed in with the same claude.ai account. In an organization, an admin may first have to add it: Organization settings → Connectors → Browse connectors → Add to your team; each member then signs in themselves.

Give the BA only the steps for what is missing, numbered, for the app they are using. After they say it is done, re-run the check before continuing.

### Python 3 (optional) and git
Python is not required: without it the plugin keeps the library with Claude's own file tools. Offer the install only as an improvement.
- macOS: `xcode-select --install` gives both. Or `brew install python git`.
- Windows: `winget install Python.Python.3.12` and `winget install Git.Git`, then restart the Claude app.
- Linux: `sudo apt install python3 git` (or the distribution's equivalent).

### GitHub
Either of these is enough:
- **GitHub CLI** (simplest): install it (`brew install gh` on macOS, `winget install GitHub.cli` on Windows), then run `gh auth login` in a terminal and sign in in the browser with an account that can open the repository.
- **GitHub plugin / connector**: `/plugin install github@claude-plugins-official` in Claude Code, or add the GitHub connector in the Claude app.

Public repositories need neither: git alone is enough.

### Atlassian (Jira and Confluence)
- **Claude desktop or web app:** add the Atlassian connector, then sign in and choose the site.
- **Claude Code in a terminal:** `/plugin install atlassian@claude-plugins-official`, or `claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`, restart Claude Code, then `/mcp` → atlassian → Authenticate.
- The account that signs in must be able to open the page or project. If the organization manages connectors, the BA asks their Claude admin to enable Atlassian.

### Google Drive / Docs
- Add the Google Drive connector and sign in with the Google account the document is shared with.
- If the file still cannot be read: in Google Docs, Share → add that Google account as a viewer.

### Slack
- Add the Slack connector (or `/plugin install slack@claude-plugins-official` in Claude Code) and choose the workspace. A workspace admin may have to approve the app first.
- The BA must be a member of the digest channel (for a private channel, they are invited first).

### Artifacts
Built into the Claude apps: nothing to install. The artifact must be the BA's own or shared with them. If no artifact tool is available in this session (for example a bare terminal session), ask the BA to export the artifact's content to a file and add that file instead.

### Scheduled tasks
- Claude desktop app: built in (Scheduled tasks in the sidebar). The app must be open and the computer awake at the scheduled time.
- Claude Code: `/schedule` creates a cloud scheduled task; the connectors it uses must be available to cloud sessions.

### Other tools (Notion, SharePoint, Figma, Linear...)
The plugin can register any source Claude can read. If the BA adds a link to a tool with no connection yet: say which connector would make it readable, point to the connectors page (https://claude.ai/customize/connectors, search for the tool's name; Notion also has `/plugin install notion@claude-plugins-official`), and offer the fallback of exporting the page to Markdown/PDF and adding the file.

## Rules

- The BA does every sign-in themselves, in the sign-in window. Never ask for a password, API token or verification code in chat, and never store one in the library.
- Do not install plugins, connectors or software for the BA without asking: give the steps, or ask before running an install command.
- A missing connection never justifies guessing a document's content or reaching the service another way.
