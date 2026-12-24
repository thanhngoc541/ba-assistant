# Changelog

## 0.7.0
- **Other agents.** `install.mjs` at the root of the repository (`npx github:thanhngoc541/ba-assistant`) installs the skills for Codex, Gemini CLI, Antigravity CLI and Grok Build as plain Agent Skills, with a guide on what differs there (connections are MCP servers, schedules use the operating system's scheduler). The plugin folder itself still holds only skills and references.

## 0.6.0
- No scripts and no hooks: the plugin is now only skills and references, so it needs neither Python nor anything else besides git (for GitHub sources). Claude keeps the library files itself, as `plugins/ba/references/library.md` describes. Libraries made by earlier versions keep working; a folder source is re-read once on its first check because its fingerprint is now computed differently.
- The session-start hook is gone: every BA skill now reads the library index, team instructions and settings first, and warns about stale sources.

## 0.5.0
- Customization: `/ba:customize` and a `custom/` folder in the library for team instructions, the ticket standard, brief, digest and impact templates, plus settings for language and default Jira fields. Safety rules (approval before changing Jira or Slack, nothing invented) cannot be customized away.

## 0.4.0
- Automatic sync: `/ba:setup sync [interval]` schedules the library to check itself (weekdays 07:30 by default, down to hourly), with a log and an optional Slack note when something changed. `/ba:sync-sources --auto` is the unattended mode it runs.
- Stale-source reminder at the start of a session (sources not checked for more than `sync_max_age_days`, default 7).
- New `/ba:impact`: which rules, documents, tickets and code areas a change affects.
- New `/ba:help`: state of the library and schedules, commands, next step.
- Tests for the helper script, run on Linux, macOS and Windows.

## 0.3.0
- Python is optional. Without it, Claude keeps the library files by hand (see `plugins/ba/references/library.md`); the session-start hook falls back to `INDEX.md`. `python` is tried when `python3` is missing (Windows).

## 0.2.1
- Connector setup steps corrected against the official documentation; official `github`, `atlassian`, `slack` and `notion` plugins listed as install options.

## 0.2.0
- Install guide (English and Vietnamese), connection checklist in `/ba:setup`, and guided connection setup when `/ba:add-source` needs a connection that is missing.

## 0.1.0
- First release: reference library (GitHub, files, Confluence, Google Docs, artifacts, web pages), sync, Q&A with citations, ticket drafting with a Create in Jira button, ticket readiness and business-rule checks, daily Jira digest to Slack.
