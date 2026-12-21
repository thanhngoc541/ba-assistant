# Source types: how to reach, read and fingerprint each one

`BA` below means the helper script, `python3 "<plugin root>/scripts/ba.py"` (or `python`); without Python, do the same by hand as described in `library.md`. Run `BA detect "<link or path>"` to classify a location.

A source only counts as accessible when you have actually read real content from it in this session. A page title, a login screen, a 403/404 or an empty result is not access.

| Type | Looks like | How to read it | Fingerprint (version marker) |
|---|---|---|---|
| `github` | `github.com/owner/repo`, `owner/repo`, optionally `/tree/<branch>/<folder>` | `BA fetch <id>` makes a local copy under the BA home `cache/<id>` folder; read and search it with normal file tools. Before it is registered, test access with `gh repo view owner/repo` or `git ls-remote https://github.com/owner/repo.git HEAD`. | Commit SHA, computed by the script |
| `file` / `folder` | a path on this computer (`.md`, `.txt`, `.pdf`, `.docx`, a docs folder) | Read it directly | sha256 of the content, computed by the script |
| `url` | any other public `https://` page or raw `.md` | Fetch the page (web fetch tool) | sha256 of the response, computed by the script |
| `confluence` | `*.atlassian.net/wiki/...` | Atlassian connector: get the page by id (the `page_id` from `detect`), and its child pages when the BA wants the whole tree | **You supply it**: the page version number, e.g. `v12`. For a tree: `v<highest version>-n<page count>` |
| `gdoc` | `docs.google.com/document|spreadsheets|presentation/d/...` | Google Drive / Google Docs connector, by document id | **You supply it**: `modifiedTime`, or `sha256:` of the text when no modified time is returned |
| `artifact` | `claude.ai/.../artifact/...` | Artifacts tool (`read_artifact`) | **You supply it**: the artifact version id |
| `other` | anything else (Notion, SharePoint, Figma...) | Whatever connector the BA has for it | **You supply it**: any stable version marker, else `sha256:` of the text |

## When a source cannot be reached

Do not register it. Work out which case it is and tell the BA plainly:

- **The connection is missing or not signed in**: give the numbered install steps from `connections.md` (same folder as this file).
- **The connection works but this source is not readable** (403/404, "not found", empty): the signed-in account has no access. The BA signs in with an account that has access, or asks the owner to share the page, file or repo.
- **Local file**: the path must exist on this computer and be inside a folder Claude may read.

Never work around a missing permission (no scraping a login page, no asking for a password or token in chat).

## Large sources

Do not read a whole repository or a 200-page space end to end. Read the README / index / table of contents first, then the parts that matter for a BA: business rules, domain model, API contracts, workflows, glossary, release notes. Record in the brief which parts you read and which you skipped, so later questions know where to look.
