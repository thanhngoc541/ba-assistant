# BA Assistant: a Claude plugin for business analysts

Give Claude your project's documents once, and use them for everything a BA does every day: checking information, analysing requirements, drafting Jira tickets, checking tickets and business rules, and a morning Jira digest in Slack.

## Install

Tiếng Việt: [docs/INSTALL.vi.md](docs/INSTALL.vi.md)

**1. Before you start.** You need Claude Code (the Code tab of the Claude desktop app, or `claude` in a terminal), Python 3.8+ and git. On macOS `xcode-select --install` gives you both Python and git.

**2. Install the plugin.** Type these two lines in Claude Code, one after the other:

```
/plugin marketplace add thanhngoc541/ba-assistant
/plugin install ba@ba-assistant
```

Start a new session (or run `/reload-plugins`) so the commands appear.

**3. Run `/ba:setup`.** It prints a checklist of what works and what is missing, with the steps to install each missing connection, and re-checks after you fix one:

```
✅ Python 3.12
✅ git
❌ GitHub access: not signed in      → needed for private repos
✅ Atlassian: site acme.atlassian.net
⚠️ Google Drive: not connected       → only needed for Google Docs sources
❌ Slack: not connected              → needed for the daily digest
```

**4. Add your first document:** `/ba:add-source <link or path>`. If that document needs a connection you do not have yet, the plugin stops, tells you which one, and gives you the install steps before adding it.

### Connections

Only Python and git are required. Each of the others is needed only for the features that use it:

| Connection | Needed for | How to install |
|---|---|---|
| GitHub | private repo sources | `gh auth login` (GitHub CLI), or `/plugin install github@claude-plugins-official`, or the GitHub connector |
| Atlassian | Confluence sources, Jira tickets, the digest | Claude app: add the Atlassian connector (see below). Terminal: `/plugin install atlassian@claude-plugins-official`, or `claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`, then `/mcp` to sign in |
| Google Drive | Google Docs / Sheets / Slides sources | Claude app: add the Google Drive connector (see below) |
| Slack | the daily digest | Claude app: add the Slack connector (see below), or `/plugin install slack@claude-plugins-official` |
| Artifacts | Claude artifact sources | built into the Claude apps |
| Scheduled tasks | the 8:00 digest | built into the desktop app; `/schedule` in Claude Code |

**Adding a connector in the Claude app:** in a chat click **+** → **Connectors** → **Manage connectors** (or open https://claude.ai/customize/connectors), click **+**, choose the connector, then **Connect**, and sign in. Connectors added to your Claude account are also available in Claude Code when you are signed in with the same account. If your organization manages connectors, an admin adds it first under Organization settings → Connectors → Browse connectors.

Full steps for every connection, including Windows and what to do when your organization manages connectors: [plugins/ba/references/connections.md](plugins/ba/references/connections.md). Run `/ba:setup check` at any time to see the checklist again.

### Update or remove

```
/plugin marketplace update ba-assistant
/plugin uninstall ba@ba-assistant
```

Your library in `~/.ba-assistant` is kept when the plugin is removed.

## Commands

| Command | What it does |
|---|---|
| `/ba:setup` | Checks connections, sets the default Jira project and Slack channel, schedules the 8:00 digest |
| `/ba:add-source <link or path>` | Adds a document or reference, verifies Claude can read it, reads it, and writes a brief: what it is and what to do with it |
| `/ba:sync-sources [id]` | Detects changes (new commits, new page version, edited doc), re-reads what changed, updates the brief, reports the impact |
| `/ba:sources` | Lists the library, shows a brief, removes a source |
| `/ba:ask <question>` | Answers from the library, with citations; says so when the documents do not answer |
| `/ba:draft-ticket <requirement>` | Analyses a requirement, asks what must be confirmed, drafts the ticket (rules, AC, test cases), then offers a **Create in Jira** button |
| `/ba:check-ticket <KEY>` | Readiness review: enough data, AC, test cases, rules matching the documents; gives ready-to-paste fixes |
| `/ba:check-rules <topic or KEY>` | Lists business rules, checks a ticket or scenario against them, finds conflicts between documents and with the code |
| `/ba:daily-digest` | Summarises yesterday's Jira changes and drafts or posts them to Slack |

You can also just ask in plain words ("is WPB-123 ready?", "add this Confluence page as a reference"): Claude picks the matching skill.

## What you can add as a source

- A GitHub repository: a docs repo, or a source code repo (optionally one branch or folder: `github.com/org/repo/tree/main/docs`)
- A Markdown file, any other local file, or a folder
- A Confluence page
- A Google Doc, Sheet or Slides file
- A Claude artifact
- Any public web page

```
/ba:add-source https://github.com/acme/product-docs  product specs, source of truth for rules
/ba:add-source https://acme.atlassian.net/wiki/spaces/PRD/pages/123456/Checkout
/ba:add-source ./docs/pricing-rules.md
```

A source is added only after Claude has actually read content from it. If it cannot, you are told why and how to fix it; nothing is guessed.

## How it works

- **Library.** The list of sources, a version marker for each, and one brief per source are stored in `~/.ba-assistant` (or in a `.ba` folder in your project if you create one with `/ba:setup`, so the team can share it through git). The documents themselves stay where they are; GitHub repos get a local read-only copy for searching.
- **Change detection.** GitHub: commit SHA. Files and web pages: content hash. Confluence: page version. Google Docs: modified time. Artifacts: version id.
- **Every session.** A small hook tells Claude which sources exist, so it knows to use them without being reminded.
- **Jira and Slack are never changed silently.** Tickets are created, commented on or updated only after you click or say yes for that specific ticket. The digest posts only to the channel you approved in setup.

## Daily digest at 8:00

`/ba:setup` shows you a sample digest, then creates a scheduled task (weekdays 08:00, your local time) that runs `/ba:daily-digest --post`. A schedule that runs on your computer needs the Claude app open and the computer awake at that time. Turn it off with `/ba:setup digest off`.

## Your team's ticket template

Save your own template and definition of ready as `ticket-standard.md` in the library folder. It replaces the built-in one in [plugins/ba/references/ticket-standard.md](plugins/ba/references/ticket-standard.md).

## Privacy

The plugin sends nothing anywhere by itself. It has no server and no analytics. Your documents are read by your own Claude through your own connectors, and the library stays on your computer. If you commit a `.ba` folder, check that the briefs contain nothing confidential before pushing to a shared repository.

## Support

If this plugin saves you time, you can support it here: [paypal.me/claudePlugin](https://paypal.me/claudePlugin)

Issues and pull requests are welcome.

## License

[MIT](LICENSE)
