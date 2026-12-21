# Privacy policy: BA Assistant plugin (`ba`)

Last updated: 2026-12-21

BA Assistant is a Claude plugin made of instructions for Claude (skills and reference documents). It has no server, no analytics and no telemetry. The author receives no data from the plugin or from anyone who uses it.

## What the plugin reads

Only what you ask it to use, through your own access:

- **Files and folders on your computer** that you add as sources.
- **GitHub repositories** that you add as sources, fetched with `git` (and, if you use it, the GitHub CLI) under your own GitHub account.
- **Web pages** that you add as sources.
- **Jira, Confluence, Google Drive and Claude artifacts**, through the connectors you have connected to Claude yourself. Jira tickets and Confluence pages can contain personal data such as names of reporters and assignees, and email addresses.

## What it stores, and where

Everything stays in a library folder on your own computer: `~/.ba-assistant` by default, or a `.ba` folder in your project if you create one. It holds:

- the list of sources and a version marker for each;
- a short brief per source (what the document is and what to do with it);
- your settings and your team's custom templates;
- local read-only copies of GitHub sources;
- saved ticket drafts, impact reports, sync logs and daily digests. Digests can contain ticket keys and the names of the people tickets are assigned to.

Briefs are written to leave out credentials and personal data found in sources. The plugin never asks for or stores passwords, API tokens or verification codes.

Nothing is stored anywhere else by the plugin. If you commit a `.ba` folder to a shared repository, its contents are shared with whoever can read that repository: check it before you push.

## What it sends, and where

- **Jira:** tickets and comments are created or changed only after you approve that specific change in the conversation.
- **Slack:** the daily digest and the optional sync note are posted only to the channel you chose in `/ba:setup`, and automatically only for schedules you set up.
- Nothing is sent to the author or to any other service.

Claude processes the content you work with as part of your normal use of Claude, under your agreement with Anthropic. The connectors (Atlassian, Google, Slack, GitHub) are governed by their providers' own terms and privacy policies.

## Retention and deletion

The library stays until you delete it. To remove everything the plugin stored, delete the library folder (`~/.ba-assistant`, or the `.ba` folder in your project). Removing the plugin does not delete the folder. Use `/ba:sources remove <id>` to remove one source and its brief.

## Children

The plugin is meant for professional use and is not intended for anyone under 18.

## Changes and contact

Changes to this policy are made in this file, with the history visible in the repository. Questions: open an issue at https://github.com/thanhngoc541/ba-assistant/issues.
