# The BA library: where it lives and how to keep it

The plugin has no script and needs no Python. `BA <operation>` in the skills names one of the operations below: do it yourself with your file tools (read, write, edit) and, where a command is given, the shell. Keep the files in exactly the shape described here, so every skill, and libraries made by earlier versions of the plugin, read the same thing.

## Before every BA task

1. **Find the BA home** (first match wins):
   1. the `BA_HOME` environment variable, if it is set;
   2. the nearest `.ba` folder in the current directory or its parents;
   3. `.ba-assistant` in the user's home folder (`~/.ba-assistant`; on Windows `%USERPROFILE%\.ba-assistant`).
2. **If the BA home does not exist yet**, the plugin has not been set up: for anything other than `/ba:setup`, `/ba:help` or `/ba:add-source`, suggest running `/ba:setup` first, in one line, then carry on with what you can do.
3. **Read `<BA home>/INDEX.md`** if it exists: it lists the sources in one line each.
4. **Read `<BA home>/config.json`** if it exists, and apply `language`, `jira_project` and the other settings in `customization.md`.
5. **Read `<BA home>/custom/instructions.md`** if it exists, and follow it for the rest of the task.
6. **Stale sources.** If any source's `checked_at` is older than `sync_max_age_days` days (setting; default 7), say so in one line before relying on it, and suggest `/ba:sync-sources` (and `/ba:setup sync` to automate it).

## Files

```
<BA home>/
  sources.json     the registry
  INDEX.md         one line per source. Rewrite it whenever sources.json changes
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

The last two lines are type-specific: `repo` / `ref` / `subpath` for `github` (ref and subpath may be empty), `page_id` (and `space`) for `confluence`, `doc_kind` and `doc_id` for `gdoc`. Times are UTC, in the form `2026-01-31T08:00:00Z` (`date -u +%Y-%m-%dT%H:%M:%SZ`; PowerShell: `(Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")`).

`INDEX.md`: a first line

`BA Assistant: <n> reference source(s) registered in <BA home>. For business/requirement questions, read the brief first, then the source itself (skills: /ba:ask, /ba:draft-ticket, /ba:check-ticket, /ba:check-rules, /ba:impact, /ba:sync-sources).`

then one line per source, at most 30 (then `- ... and <n> more: see sources.json`): `- <id> [<type>] <title> - <purpose> (brief: <full path to brief>)`. When the library becomes empty, delete `INDEX.md`.

`config.json`: one flat JSON object of string values. Setting a key to an empty value removes it.

## Operations

| Operation | What to do |
|---|---|
| `BA home` | Resolve the BA home as above. Create the folder when you are about to write to it |
| `BA home --init-local` | Create a `.ba` folder in the current directory; from then on it is the BA home for this project |
| `BA detect <loc>` | Classify the location with the rules in "Detecting a source type" below |
| `BA add <loc> --title --purpose [--fingerprint]` | 1. Detect the type. 2. Refuse if an entry has the same `location`, `subpath` and `ref`: say it is already added as `<id>` and switch to `/ba:sync-sources <id>`. 3. `id` = the title in lower case, every run of characters other than `a-z` and `0-9` replaced by `-`, trimmed of `-`, at most 40 characters (`source` if empty); add `-2`, `-3`... if it is taken. 4. Compute the fingerprint (below); if you cannot reach the source, register nothing. 5. Append the entry with `added_at`, `checked_at`, `synced_at` = now and `brief` = `briefs/<id>.md`. 6. Rewrite `INDEX.md`. The brief path is `<BA home>/briefs/<id>.md` |
| `BA list` / `BA list --json` | Read `sources.json` |
| `BA show <id>` | The entry, plus `brief_path` = `<BA home>/briefs/<id>.md` and `cache_path` = `<BA home>/cache/<id>` |
| `BA set <id> key=value [--synced]` | Edit that entry only (`id` and `brief` cannot change); `--synced` also sets `synced_at` and `checked_at` to now. Rewrite `INDEX.md` |
| `BA remove <id>` | Delete the entry and its brief; rewrite `INDEX.md`. Leave `cache/<id>` in place and say so |
| `BA check [id\|all]` | For each source: compute the fingerprint now and compare it with the stored one. Status: `unchanged` (equal), `changed` (different; for `github` with an old SHA, also the compare command `gh api repos/<repo>/compare/<old>...<new>`), `manual` (`confluence`, `gdoc`, `artifact`, `other`: read the version marker through the connector, see `source-types.md`), or `error` (could not reach it: keep the reason). Set `checked_at` = now on every source checked. Change nothing else |
| `BA fetch <id>` | GitHub sources only. First time: `git clone --depth 1 [--branch <ref>] https://github.com/<repo>.git "<BA home>/cache/<id>"`. Later, in that folder: `git fetch --depth 1 origin <ref or HEAD>` then `git reset --hard FETCH_HEAD`. The files to read are in `cache/<id>/<subpath>`; the commit is `git rev-parse HEAD` |
| `BA config [key=value ...]` | Read or edit `config.json` |
| `BA custom` | List which of `instructions.md`, `ticket-standard.md`, `brief-template.md`, `digest-template.md`, `impact-template.md` exist in `<BA home>/custom/` (a `ticket-standard.md` directly in the BA home counts too), and the settings |
| `BA doctor` | The local checks: `git --version`; `gh auth status` (or a GitHub connector answers); the BA home can be written to (create it, write and delete a small test file). Then list the connections the library depends on: a `github` source → GitHub, a `confluence` source or `jira_project` → Atlassian, a `gdoc` source → Google Drive, an `artifact` source → artifacts, `slack_channel` → Slack, `digest_time` or `sync_schedule` → scheduled tasks |

## Detecting a source type

Check in this order; the first match wins.

1. **A path that exists on this computer** (not starting with `http`): `folder` or `file`, with the absolute path as `location`.
2. **GitHub**: `github.com/<owner>/<repo>` with an optional `.git`, optionally followed by `/tree/<branch>/<folder>` or `/blob/<branch>/<file>`; or the shorthand `owner/repo`. `type` = `github`, `location` = `https://github.com/<owner>/<repo>`, `repo` = `<owner>/<repo>`, `ref` = the branch or `""`, `subpath` = the folder or file or `""`.
3. **Confluence**: the link contains `atlassian.net/wiki/`, `/wiki/spaces/` or `/confluence/`. `page_id` = the number after `/pages/` (or after `pageId=`), `space` = the part after `/spaces/`.
4. **Google**: `docs.google.com/document|spreadsheets|presentation/d/<id>` → `gdoc` with `doc_kind` = `document`, `spreadsheets` or `presentation` and `doc_id`; any other `drive.google.com` link → `gdoc` with `doc_kind` = `drive`.
5. **Claude artifact**: `claude.ai/.../artifact...` or `claude.site/...artifact...` → `artifact`.
6. **Any other `http(s)://` link** → `url`.
7. **Anything else** → `other`.

## Fingerprints

| Type | Fingerprint |
|---|---|
| `github` | Without a `subpath`: the first field of `git ls-remote https://github.com/<repo>.git <ref or HEAD>`. With a `subpath`, and the GitHub CLI signed in: `gh api "repos/<repo>/commits?per_page=1&path=<subpath>[&sha=<ref>]" --jq ".[0].sha"` (the last commit that touched that folder); fall back to `git ls-remote` if it fails |
| `file` | `sha256:` + the file's SHA-256: `shasum -a 256 "<file>"` (macOS), `sha256sum "<file>"` (Linux), `(Get-FileHash "<file>").Hash.ToLower()` (Windows PowerShell) |
| `folder` | `tree:` + the SHA-256 of the list of every file's SHA-256 and relative path, sorted by path, skipping `.git`, `node_modules`, `.ba`, `__pycache__`, `.venv`, `dist`, `build`. macOS: in the folder, `find . -type f -not -path '*/.git/*' -not -path '*/node_modules/*' -not -path '*/.ba/*' -not -path '*/__pycache__/*' -not -path '*/.venv/*' -not -path '*/dist/*' -not -path '*/build/*' -print0 \| LC_ALL=C sort -z \| xargs -0 shasum -a 256 \| shasum -a 256` (Linux: `sha256sum` for both). Windows: the same list with `Get-ChildItem -Recurse -File` and `Get-FileHash`, then the hash of the joined lines |
| `url` | `sha256:` + the SHA-256 of the response body: `curl -sL "<url>" \| shasum -a 256` (Linux: `sha256sum`; PowerShell: `Invoke-WebRequest` then hash the content). If you cannot hash it, the `ETag` or `Last-Modified` header |
| `confluence`, `gdoc`, `artifact`, `other` | From the connector: see `source-types.md` |

A fingerprint only has to be comparable with the one stored for the same source, computed the same way. When a stored fingerprint was made another way (for example a `sha256:` folder hash from an older version of the plugin, against a `tree:` one now), treat the first comparison as `changed`, re-read the source, and store the new one.

## Care when writing the library

- Read `sources.json` (or `config.json`) immediately before every write and change only the entry or key concerned; never rebuild the file from memory.
- Write valid JSON, two-space indented, UTF-8. Read the file back once after writing.
- After any change to `sources.json`, rewrite `INDEX.md` from it.
- Never invent a fingerprint. If you cannot compute one, store `""` and say that change detection for that source needs a manual re-read.
- Never put a password, token or other secret in any library file.
