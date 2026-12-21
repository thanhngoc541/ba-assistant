# The BA library: the helper script, and working without it

## The `BA` command

`BA <subcommand>` in the skills means the helper script. Try, in this order, and use the first that runs:

1. `python3 "<plugin root>/scripts/ba.py" <subcommand>`
2. `python "<plugin root>/scripts/ba.py" <subcommand>` (the usual name on Windows)

If neither runs (Python is not installed, or `python3` is only the Windows Store placeholder), **Python is optional: carry on in manual mode** as described below. Do not stop, and do not ask the BA to install Python first. Mention once per conversation that installing Python 3 makes the library bookkeeping faster and stricter, then drop it.

## Manual mode: do the same operations with your own tools

Everything the script does is plain file bookkeeping. Without it, read and write the same files yourself with your file tools, and keep them in exactly this shape so the script can pick them up later.

### Where the library lives ("BA home")

First match wins:
1. the `BA_HOME` environment variable, if set;
2. the nearest `.ba` folder in the current directory or its parents;
3. `.ba-assistant` in the user's home folder (`~/.ba-assistant`, on Windows `%USERPROFILE%\.ba-assistant`).

### Files

```
<BA home>/
  sources.json     the registry
  INDEX.md         one line per source; read at session start. Rewrite it whenever sources.json changes
  config.json      flat key/value settings: jira_site, jira_project, slack_channel, digest_time, sync_schedule, sync_cron, sync_notify, sync_max_age_days, last_auto_sync, ...
  sync-log.md      results of automatic sync runs, newest 30
  custom/          the team's own instructions and templates (see `customization.md`)
  briefs/<id>.md   one brief per source
  cache/<id>/      local copy of a GitHub source
  drafts/, digests/
```

`sources.json`:

```json
{
  "version": 1,
  "sources": [
    {
      "id": "pricing-spec",
      "type": "github | file | folder | url | confluence | gdoc | artifact | other",
      "location": "https://... or absolute path",
      "title": "Pricing spec",
      "purpose": "one line: what it is for",
      "fingerprint": "version marker, see below",
      "added_at": "2026-01-31T08:00:00Z",
      "checked_at": "2026-01-31T08:00:00Z",
      "synced_at": "2026-01-31T08:00:00Z",
      "brief": "briefs/pricing-spec.md",
      "repo": "owner/name",      "ref": "",      "subpath": "",
      "page_id": "123456",       "doc_id": "..."
    }
  ]
}
```

The last two lines are type-specific: `repo` / `ref` / `subpath` for `github` (ref and subpath may be empty), `page_id` for `confluence`, `doc_id` for `gdoc`. Times are UTC.

`INDEX.md`: a first line `BA Assistant: <n> reference source(s) registered in <BA home>.`, then one line per source: `- <id> [<type>] <title> - <purpose> (brief: <full path to brief>)`.

### Operations

| Script command | By hand |
|---|---|
| `BA home` | Resolve the BA home as above; create the folder if missing |
| `BA home --init-local` | Create a `.ba` folder in the current directory |
| `BA detect <loc>` | Classify with the "Looks like" column in `source-types.md`. For GitHub split out `repo`, branch (`ref`) and folder (`subpath`); for Confluence the number after `/pages/`; for Google the id after `/d/` |
| `BA add ...` | Refuse if the same location (+ref, +subpath) is already registered. `id` = title in lower case, non-alphanumerics → `-`, at most 40 characters, with `-2`, `-3` if taken. Compute the fingerprint, append the entry, rewrite `INDEX.md` |
| `BA list` / `BA show <id>` | Read `sources.json`. `brief_path` = `<BA home>/briefs/<id>.md`, `cache_path` = `<BA home>/cache/<id>` |
| `BA set <id> key=value [--synced]` | Edit the entry; `--synced` sets `synced_at` and `checked_at` to now |
| `BA remove <id>` | Delete the entry and its brief; rewrite `INDEX.md` |
| `BA check [id]` | Recompute each fingerprint and compare with the stored one: equal = unchanged, different = changed. Set `checked_at` |
| `BA fetch <id>` | First time: `git clone --depth 1 [--branch <ref>] https://github.com/<repo>.git <BA home>/cache/<id>`. Later: in that folder `git fetch --depth 1 origin <ref or HEAD>` then `git reset --hard FETCH_HEAD` |
| `BA config [key=value]` | Read or edit `config.json` |
| `BA custom` | List which of `instructions.md`, `ticket-standard.md`, `brief-template.md`, `digest-template.md`, `impact-template.md` exist in `<BA home>/custom/` |
| `BA doctor` | Run the checks yourself: `git --version`; `gh auth status` (or a GitHub connector answers); the BA home is writable. Then list which connections the registered sources and settings depend on: `github` → GitHub, `confluence` or `jira_project` → Atlassian, `gdoc` → Google Drive, `artifact` → artifacts, `slack_channel` → Slack, `digest_time` → scheduled tasks |

### Fingerprints by hand

| Type | Fingerprint |
|---|---|
| `github` | First field of `git ls-remote https://github.com/<repo>.git <ref or HEAD>`. With a `subpath` and the GitHub CLI: `gh api "repos/<repo>/commits?per_page=1&path=<subpath>" --jq ".[0].sha"` |
| `file` | `sha256:` + the file's SHA-256: `shasum -a 256 <file>` (macOS), `sha256sum <file>` (Linux), `(Get-FileHash <file>).Hash` (Windows PowerShell; lower-case it) |
| `folder` | No shell one-liner matches the script's folder hash. Use `listing:` + the SHA-256 of a sorted list of `relative path, size, modified time` for every file (skip `.git`, `node_modules`, `.ba`). It only has to be stable from one check to the next |
| `url` | `sha256:` + SHA-256 of the fetched body; if you cannot hash it, the `ETag` or `Last-Modified` header |
| `confluence`, `gdoc`, `artifact`, `other` | Supplied from the connector in both modes: see `source-types.md` |

A fingerprint only has to be comparable with the one stored for the same source. If a stored fingerprint was made the other way (script vs by hand, e.g. a `sha256:` folder hash vs `listing:`), treat the first comparison as "changed", re-read the source, and store the new one.

### Care in manual mode

- Read `sources.json` immediately before every write and change only the entry concerned; never rebuild the file from memory.
- Keep it valid JSON. After writing, read it back once.
- Never invent a fingerprint. If you cannot compute one, store `""` and say that change detection for that source needs a manual re-read.
