# Source types: how to reach, read and fingerprint each one

`BA` below means `python3 "<plugin root>/scripts/ba.py"`. Run `BA detect "<link or path>"` to classify a location.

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

Do not register it. Tell the BA plainly what failed and the one step that fixes it:

- **GitHub private repo**: run `gh auth login` in a terminal (or install the GitHub connector), with an account that can see the repo.
- **Confluence / Jira**: connect the Atlassian connector (Settings → Connectors in the Claude app, or `claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp` in a terminal), then sign in with an account that can open the page.
- **Google Docs**: connect the Google Drive connector, and make sure the file is shared with the signed-in Google account.
- **Artifact**: it must be the BA's own or shared with them in their organization.
- **Local file**: the path must exist on this computer and be inside a folder Claude may read.

Never work around a missing permission (no scraping a login page, no asking for a password or token in chat).

## Large sources

Do not read a whole repository or a 200-page space end to end. Read the README / index / table of contents first, then the parts that matter for a BA: business rules, domain model, API contracts, workflows, glossary, release notes. Record in the brief which parts you read and which you skipped, so later questions know where to look.
