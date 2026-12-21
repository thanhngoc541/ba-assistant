---
name: setup
description: Set up or check the BA Assistant - verify which connections work (GitHub, Jira/Confluence, Google Drive, Slack, artifacts), choose the default Jira project and Slack channel, schedule automatic syncing of the library (hourly, daily, weekly...), and schedule the daily Jira digest to Slack at 8:00. Use on first install, when the BA says "set up BA assistant", "connect Jira/Slack", "schedule the daily summary", "sync automatically", "auto sync every N hours", "change the digest time or channel", or when another BA skill reports a missing connection.
argument-hint: "[check | sync [interval] | sync off | digest | digest off]"
---

# Set up the BA Assistant

Input: `$ARGUMENTS` (`check` = only the connection report; `sync [interval]` = only the automatic sync schedule; `sync off` = remove it; `digest` = only the daily digest schedule; `digest off` = remove the schedule; empty = everything).

`BA` means: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ba.py"` (if `python3` is not found, `python`). Python is optional: if neither runs, do the same operation by hand as described in `${CLAUDE_PLUGIN_ROOT}/references/library.md` and carry on.

Customization: if `<BA home>/custom/instructions.md` exists, read it first and follow it. A file in `<BA home>/custom/` with the same name as a built-in template replaces it, and settings from `BA config` (such as `language`) apply. Details and limits: `${CLAUDE_PLUGIN_ROOT}/references/customization.md`.

## 1. Connection checklist

Read `${CLAUDE_PLUGIN_ROOT}/references/connections.md`: it holds the checklist, how to check each connection, and the install steps for each one.

1. Run `BA doctor`. It checks Python, git, the GitHub CLI and the library folder, and lists `connections_in_use`: the connections that registered sources and saved settings depend on. If Python is not installed, run the same checks yourself ("BA doctor" in `${CLAUDE_PLUGIN_ROOT}/references/library.md`) and show Python as ⚠️ optional, never as ❌.
2. Check each connector yourself with one harmless read (Atlassian, Google Drive, Slack, artifacts, scheduled tasks). A connector counts as working only if that read succeeds now.
3. Show the BA the checklist in the format from `connections.md` (✅ working, ❌ missing and needed, ⚠️ not connected but not needed yet), with what each missing one is needed for.
4. **For every ❌, give the numbered install steps** from `connections.md` for the app the BA is using (desktop/web app or terminal). For ⚠️ items, give one line and offer the steps if they want them.
5. Ask the BA to say when a step is done, then re-check that connection and update the checklist. Repeat until the ❌ items are fixed or the BA chooses to skip them; say which features stay unavailable for each skipped one.

With `check` as the argument, stop after showing the checklist and the install steps.

The BA signs in themselves, in the sign-in window. Never ask for a password, API token or code in chat. Do not run install commands without asking first.

Only what is connected is needed for the features that use it: the library and Q&A over local files work with nothing installed, and public GitHub repos need only git.

## 2. Defaults

Show the current settings (`BA config`) and ask only for what is missing or what the BA wants to change:

- **Jira site and project**: list the projects the BA can see and let them choose. `BA config jira_site=<site> jira_project=<KEY[,KEY2]>`
- **Slack channel** for the digest: find it by name with the Slack connector and confirm the exact channel. `BA config slack_channel=<#name or id>`
- **Library location**: `BA home`. Personal by default (`~/.ba-assistant`). For a library shared with the team through git, run `BA home --init-local` in the project folder.
- **Customization** (optional): language, team rules, the ticket template and definition of ready, default Jira fields and the digest layout can all be changed with `/ba:customize`.

## 3. Daily digest at 8:00

Only when Jira and Slack both work and a project and channel are set. Otherwise explain what is missing and stop here.

1. Confirm with the BA, in one question: channel, time (default 08:00, their local time), days (default Monday to Friday), projects. Posting to a team channel every day is visible to others, so get a clear yes before creating the schedule.
2. Run `/ba:daily-digest` once without `--post` so the BA sees what will be posted.
3. Create the schedule with the scheduling tool this app provides (a scheduled task / routine; cron `0 8 * * 1-5`), with this prompt:

   `Run /ba:daily-digest --post`

   If no scheduling tool is available in this session, tell the BA how to create it themselves: in the Claude desktop app, Scheduled tasks → New → daily 08:00 on weekdays → prompt above; in Claude Code, `/schedule`.
4. Save the choice: `BA config digest_time=08:00 digest_days=mon-fri`.
5. Tell the BA the limits honestly: a schedule that runs on their computer needs the app open and the computer awake at 8:00; a cloud schedule needs the Jira and Slack connectors available to it. Say which kind was created and how to stop it (`/ba:setup digest off`).

`digest off`: find the scheduled task created for the digest, confirm it is the right one, delete it, and clear `digest_time`.

## 4. Automatic sync of the library

Keeps the library current without the BA running `/ba:sync-sources` by hand.

1. Ask how often, unless the argument already says (e.g. `sync 6h`, `sync daily 07:30`). Offer these, with the first as the default:
   - **Every weekday at 07:30** (cron `30 7 * * 1-5`): before the 8:00 digest, so the digest can mention document changes
   - **Every 6 hours** (cron `0 */6 * * *`)
   - **Every hour** (cron `0 * * * *`)
   - **Weekly, Monday 07:30** (cron `30 7 * * 1`)
   - a custom interval the BA names

   Do not offer anything more frequent than hourly: every run reads sources and uses the BA's Claude usage, and documents rarely change faster. If asked for less than an hour, say so and suggest hourly.
2. Ask whether to be told about changes: **Slack message when something changed** (needs Slack connected and `slack_channel` set; posts to that channel only), or **log only** (`<BA home>/sync-log.md`, also shown at the start of the next session). Default: log only.
3. Create the schedule with the scheduling tool this app provides, with this prompt:

   `Run /ba:sync-sources all --auto`

   If no scheduling tool is available, give the BA the steps to create it themselves (desktop app: Scheduled → New task → the chosen time → prompt above; Claude Code: `/schedule`).
4. Save: `BA config sync_schedule="<what was chosen, in words>" sync_cron="<cron>" sync_notify=<slack|log>`.
5. Tell the BA the limits: a schedule on their computer runs only while the Claude app is open and the computer is awake (a missed run is simply skipped, and the next session reminds them if sources are stale); the scheduled session must be able to reach the same connectors (Atlassian, Google Drive...) or those sources are logged as "could not reach"; local files and folders can only be synced by a schedule running on the same computer.

`sync off`: find the scheduled task created for the sync, confirm it is the right one, delete it, and clear `sync_schedule`, `sync_cron` and `sync_notify` (`BA config sync_schedule= sync_cron= sync_notify=`).

Without any schedule, the library still protects itself: at the start of a session Claude is told which sources have not been checked for more than `sync_max_age_days` days (default 7; change with `BA config sync_max_age_days=<n>`), and `/ba:ask` re-checks a stale source before relying on it.

## 5. Finish

End with what works now and the next step, usually: `/ba:add-source <link or path>` for the first document.
