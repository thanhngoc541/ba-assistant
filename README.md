# BA Assistant: a Claude plugin for business analysts

Give Claude your project's documents once, and use them for everything a BA does every day: checking information, analysing requirements, drafting Jira tickets, checking tickets and business rules, and a morning Jira digest in Slack.

## Install

Tiếng Việt: [docs/INSTALL.vi.md](docs/INSTALL.vi.md)

**1. Before you start.** You need Claude Code (the Code tab of the Claude desktop app, or `claude` in a terminal). git is needed to install the plugin (Claude Code downloads it from GitHub with git) and for GitHub repo sources. Python 3 is optional: with it a small helper script does the library bookkeeping; without it Claude does the same with its own file tools, a little slower.

**2. Install the plugin.** Type these two lines in Claude Code, one after the other:

```
/plugin marketplace add thanhngoc541/ba-assistant
/plugin install ba@ba-assistant
```

Start a new session (or run `/reload-plugins`) so the commands appear.

**3. Run `/ba:setup`.** It prints a checklist of what works and what is missing, with the steps to install each missing connection, and re-checks after you fix one:

```
⚠️ Python: not installed            → optional, the plugin works without it
✅ git
❌ GitHub access: not signed in      → needed for private repos
✅ Atlassian: site acme.atlassian.net
⚠️ Google Drive: not connected       → only needed for Google Docs sources
❌ Slack: not connected              → needed for the daily digest
```

**4. Add your first document:** `/ba:add-source <link or path>`. If that document needs a connection you do not have yet, the plugin stops, tells you which one, and gives you the install steps before adding it.

### Connections

Apart from git, nothing here is required to start. Each connection is needed only for the features that use it:

| Connection | Needed for | How to install |
|---|---|---|
| git | installing the plugin, GitHub repo sources | macOS: `xcode-select --install`. Windows: `winget install Git.Git` |
| Python 3 (optional) | faster, stricter library bookkeeping | macOS: comes with `xcode-select --install`. Windows: `winget install Python.Python.3.12` |
| GitHub | private repo sources | `gh auth login` (GitHub CLI), or `/plugin install github@claude-plugins-official`, or the GitHub connector |
| Atlassian | Confluence sources, Jira tickets, the digest | Claude app: add the Atlassian connector (see below). Terminal: `/plugin install atlassian@claude-plugins-official`, or `claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`, then `/mcp` to sign in |
| Google Drive | Google Docs / Sheets / Slides sources | Claude app: add the Google Drive connector (see below) |
| Slack | the daily digest | Claude app: add the Slack connector (see below), or `/plugin install slack@claude-plugins-official` |
| Artifacts | Claude artifact sources | built into the Claude apps |
| Scheduled tasks | automatic sync, the 8:00 digest | built into the desktop app; `/schedule` in Claude Code |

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
| `/ba:setup` | Checks connections, sets the default Jira project and Slack channel, schedules automatic sync and the 8:00 digest |
| `/ba:add-source <link or path>` | Adds a document or reference, verifies Claude can read it, reads it, and writes a brief: what it is and what to do with it |
| `/ba:sync-sources [id]` | Detects changes (new commits, new page version, edited doc), re-reads what changed, updates the brief, reports the impact |
| `/ba:sources` | Lists the library, shows a brief, removes a source |
| `/ba:ask <question>` | Answers from the library, with citations; says so when the documents do not answer |
| `/ba:draft-ticket <requirement>` | Analyses a requirement, asks what must be confirmed, drafts the ticket (rules, AC, test cases), then offers a **Create in Jira** button |
| `/ba:check-ticket <KEY>` | Readiness review: enough data, AC, test cases, rules matching the documents; gives ready-to-paste fixes |
| `/ba:check-rules <topic or KEY>` | Lists business rules, checks a ticket or scenario against them, finds conflicts between documents and with the code |
| `/ba:impact <change>` | Impact analysis: which rules, documents, open tickets and code areas a change affects, and what to do about each |
| `/ba:daily-digest` | Summarises yesterday's Jira changes and drafts or posts them to Slack |
| `/ba:customize` | Changes the language, team rules, ticket template, default Jira fields, digest and report layouts |
| `/ba:help` | Shows the state of your library and schedules, the commands, and a suggested next step |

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
- **Python is optional.** The helper script (`scripts/ba.py`) is used when Python is there. When it is not, Claude keeps the same files by hand, following [plugins/ba/references/library.md](plugins/ba/references/library.md).
- **Every session.** A small hook tells Claude which sources exist, so it knows to use them without being reminded.
- **Jira and Slack are never changed silently.** Tickets are created, commented on or updated only after you click or say yes for that specific ticket. The digest posts only to the channel you approved in setup.

## Automatic sync

`/ba:setup sync` schedules the library to check itself for changes: every weekday at 07:30 (the default), every 6 hours, every hour, weekly, or an interval you name. You can also give it directly, e.g. `/ba:setup sync 6h`. Each run re-reads what changed, updates the briefs and writes the result to `sync-log.md` in the library folder; optionally it posts a short Slack message when something changed. Turn it off with `/ba:setup sync off`.

- Hourly is the most frequent option: every run uses your Claude usage.
- A schedule on your computer runs only while the Claude app is open and the computer is awake. A missed run is skipped.
- Without a schedule, Claude is still told at the start of each session which sources have not been checked for more than 7 days.

## Daily digest at 8:00

`/ba:setup` shows you a sample digest, then creates a scheduled task (weekdays 08:00, your local time) that runs `/ba:daily-digest --post`. A schedule that runs on your computer needs the Claude app open and the computer awake at that time. Turn it off with `/ba:setup digest off`.

## Customize it

`/ba:customize` shows what can be changed and changes it for you in conversation, for example "always write in Vietnamese", "use our definition of ready", "add the label `ba-reviewed` to every ticket", "put blockers first in the digest".

| You can change | How it is stored |
|---|---|
| Reply language, team rules, terminology, naming conventions | `custom/instructions.md` and the `language` setting |
| Ticket template and definition of ready | `custom/ticket-standard.md` |
| Default issue type, labels, components, summary prefix | settings |
| Brief template | `custom/brief-template.md` |
| Digest layout and Jira filter | `custom/digest-template.md`, `digest_jql` |
| Impact report layout | `custom/impact-template.md` |
| Sync schedule, stale-source threshold, digest time and channel | settings (`/ba:setup`) |

Customizations live in the library folder, not in the plugin, so plugin updates never overwrite them; in a shared `.ba` folder they apply to the whole team. `/ba:customize reset <item>` goes back to the default.

Some things cannot be customized away: Jira and Slack are only changed after you approve, sources must really be read before they are added, and nothing is invented. Full list: [plugins/ba/references/customization.md](plugins/ba/references/customization.md).

## Privacy

The plugin sends nothing anywhere by itself. It has no server and no analytics. Your documents are read by your own Claude through your own connectors, and the library stays on your computer. If you commit a `.ba` folder, check that the briefs contain nothing confidential before pushing to a shared repository.

## Make my dream come true ✨

I build this plugin in my free time and it is free for everyone. If it saves you time, you can help make my dream come true. Pick your rank:

| Rank | Gift | What it means |
|---|---|---|
| 🥉 Bronze | [$1](https://paypal.me/claudePlugin/1USD) | "Thanks, it works." |
| 🥈 Silver | [$10](https://paypal.me/claudePlugin/10USD) | "It saved me an afternoon." |
| 🥇 Gold | [$100](https://paypal.me/claudePlugin/100USD) | "It saved my sprint." |
| 💠 Platinum | [$1,000](https://paypal.me/claudePlugin/1000USD) | "My whole team uses it." |
| 💎 Diamond | [$10,000](https://paypal.me/claudePlugin/10000USD) | "It changed how we work." |
| 👑 Legend | [$100,000](https://paypal.me/claudePlugin) | "Name a feature after me." |
| 🌌 Dream Maker | [$10,000,000,000](https://paypal.me/claudePlugin) | The dream comes true. I retire and maintain this plugin forever. |

Any other amount: [paypal.me/claudePlugin](https://paypal.me/claudePlugin)

Every rank gets the same plugin and the same support: the ranks are a thank-you, not a paywall. If you would like your name and rank in the supporters list, open an issue after your gift and say how you want to be shown.

Issues and pull requests are welcome too, and they are free. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE)
