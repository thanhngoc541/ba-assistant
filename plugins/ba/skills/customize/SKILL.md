---
name: customize
description: Customize how the BA Assistant works for this BA or team - reply language, team rules and terminology, the ticket template and definition of ready, default Jira fields (issue type, labels, components, summary prefix), the brief template, the daily digest layout and filter, and the impact report layout. Shows what is customized now, makes a change, or resets one. Use when the BA says "customize", "change the ticket template", "use our definition of ready", "always write in Vietnamese", "add this label to every ticket", "change the digest format", or "reset to default".
argument-hint: "[what to change | reset <item>]"
---

# Customize the BA Assistant

Input: `$ARGUMENTS` (what to change, in the BA's words; `reset <item>`; or empty to see the current state).

`BA` means: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/ba.py"` (if `python3` is not found, `python`). Python is optional: if neither runs, do the same operation by hand as described in `${CLAUDE_PLUGIN_ROOT}/references/library.md` and carry on.

Read `${CLAUDE_PLUGIN_ROOT}/references/customization.md`: it lists every custom file and setting, how they are applied, and what cannot be customized.

## No argument: show the current state

Run `BA custom` and `BA config`, then show a short table: each customizable item, whether it is **default** or **customized** (with a one-line summary of the customization), and an example of how to change it. End by asking what they would like to change.

## Making a change

1. **Work out which item it is** from the table in `customization.md`: a setting (`BA config key=value`), a team rule (`custom/instructions.md`), or a template (`custom/<name>.md`). One request can touch several.
2. **For a template:** start from the BA's own material if they give it (a pasted template, a Confluence page, an existing good ticket). Otherwise copy the built-in file from `${CLAUDE_PLUGIN_ROOT}/references/` to `<BA home>/custom/` and change only what they asked for. Keep the parts skills depend on: a ticket standard needs both a draft format and a readiness checklist with a verdict rule.
3. **For team rules:** add to `custom/instructions.md` as short, specific bullets under a heading (Language, Terminology, Tickets, Digest, People, Do not). Rewrite a vague wish into a rule that can be followed, and show the BA the wording. Do not duplicate what a setting already does.
4. **Check it against "What customization cannot change"** in `customization.md`. If the request would relax one of those (e.g. "create tickets without asking"), say that this one is fixed and why, and offer the closest allowed alternative (e.g. fewer confirmation questions before drafting, a default project and issue type so creating is one click).
5. **Show the result before saving** when a file changes: the new or changed lines, not the whole file. Save after the BA agrees. Settings can be saved directly and reported.
6. **Prove it works:** say in one line what will now be different, and offer a quick trial (for a ticket template: redraft a recent ticket with it).

## `reset <item>`

Show what is customized for that item, confirm, then remove it: delete the file in `custom/`, or clear the setting (`BA config key=`). `reset all` lists everything first and asks once. Built-in defaults apply again immediately.

## Rules

- Never edit files inside the plugin folder: they are overwritten on update. All customization goes to `<BA home>/custom/` or `BA config`.
- In a shared `.ba` folder, remind the BA that the change applies to everyone who uses that library once committed.
- Do not store secrets, tokens or personal data in custom files.
