#!/usr/bin/env python3
"""BA Assistant source registry.

Keeps the list of documents/references a business analyst has added, a
fingerprint for each one (so changes can be detected), and a brief per source.
Standard library only.

Storage ("BA home"), first match wins:
  1. $BA_HOME
  2. the nearest ".ba" folder in the current directory or its parents
     (commit it to share the knowledge base with a team)
  3. ~/.ba-assistant
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import urllib.request

SKIP_DIRS = {".git", "node_modules", ".ba", "__pycache__", ".venv", "dist", "build"}
MANUAL_HINT = {
    "confluence": "Read the page with the Atlassian connector and use its version number "
                  "(for a page tree: the highest version/last-modified among the pages).",
    "gdoc": "Read the file with the Google Drive/Docs connector and use its modifiedTime "
            "(or a sha256 of the text if no modified time is returned).",
    "artifact": "Read the artifact with the artifacts tool and use its version id.",
    "other": "Use any stable version marker the source gives you, or a sha256 of its text.",
}


# ---------------------------------------------------------------- storage

def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def find_home():
    env = os.environ.get("BA_HOME")
    if env:
        return os.path.abspath(os.path.expanduser(env))
    cur = os.getcwd()
    while True:
        cand = os.path.join(cur, ".ba")
        if os.path.isdir(cand):
            return cand
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return os.path.join(os.path.expanduser("~"), ".ba-assistant")


HOME = find_home()


def path(*parts):
    return os.path.join(HOME, *parts)


def load(name, default):
    try:
        with open(path(name), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(name, data):
    os.makedirs(HOME, exist_ok=True)
    tmp = path(name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path(name))
    if name == "sources.json":
        write_index(data["sources"])


def index_lines(srcs):
    lines = [f"BA Assistant: {len(srcs)} reference source(s) registered in {HOME}. "
             "For business/requirement questions, read the brief first, then the source itself "
             "(skills: /ba:ask, /ba:draft-ticket, /ba:check-ticket, /ba:check-rules, /ba:impact, /ba:sync-sources)."]
    for s in srcs[:30]:
        purpose = f" - {s['purpose']}" if s.get("purpose") else ""
        lines.append(f"- {s['id']} [{s['type']}] {s['title']}{purpose} (brief: {path(s['brief'])})")
    if len(srcs) > 30:
        lines.append(f"- ... and {len(srcs) - 30} more: see sources.json")
    return lines


def write_index(srcs):
    """Plain-text copy of the registry, so the session-start hook works without Python."""
    if not srcs:
        if os.path.exists(path("INDEX.md")):
            os.remove(path("INDEX.md"))
        return
    with open(path("INDEX.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(index_lines(srcs)) + "\n")


def registry():
    return load("sources.json", {"version": 1, "sources": []})


def find(reg, sid):
    for s in reg["sources"]:
        if s["id"] == sid:
            return s
    sys.exit(f"No source with id '{sid}'. Run: ba.py list")


def out(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))


# ---------------------------------------------------------------- detection

def detect(location):
    """Classify a location string. Returns a dict with at least type + location."""
    loc = location.strip()
    expanded = os.path.abspath(os.path.expanduser(loc))
    if not re.match(r"^https?://", loc) and os.path.exists(expanded):
        return {"type": "folder" if os.path.isdir(expanded) else "file", "location": expanded}

    m = re.match(r"^(?:https?://)?(?:www\.)?github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?"
                 r"(?:/(?:tree|blob)/([^/]+)(?:/(.+?))?)?/?(?:[?#].*)?$", loc)
    if not m:
        s = re.match(r"^([\w.-]+)/([\w.-]+)$", loc)
        if s and not loc.startswith("."):  # owner/repo shorthand
            return {"type": "github", "location": f"https://github.com/{s.group(1)}/{s.group(2)}",
                    "repo": f"{s.group(1)}/{s.group(2)}", "ref": "", "subpath": ""}
    if m:
        return {"type": "github", "location": f"https://github.com/{m.group(1)}/{m.group(2)}",
                "repo": f"{m.group(1)}/{m.group(2)}", "ref": m.group(3) or "",
                "subpath": m.group(4) or ""}

    if re.search(r"atlassian\.net/wiki/|/wiki/spaces/|/confluence/", loc):
        info = {"type": "confluence", "location": loc}
        pid = re.search(r"/pages/(\d+)", loc) or re.search(r"pageId=(\d+)", loc)
        if pid:
            info["page_id"] = pid.group(1)
        space = re.search(r"/spaces/([^/]+)", loc)
        if space:
            info["space"] = space.group(1)
        return info

    g = re.search(r"docs\.google\.com/(document|spreadsheets|presentation)/d/([\w-]+)", loc)
    if g:
        return {"type": "gdoc", "location": loc, "doc_kind": g.group(1), "doc_id": g.group(2)}
    if "drive.google.com" in loc:
        return {"type": "gdoc", "location": loc, "doc_kind": "drive"}

    if re.search(r"claude\.(ai|site)/.*artifact", loc):
        return {"type": "artifact", "location": loc}

    if re.match(r"^https?://", loc):
        return {"type": "url", "location": loc}
    return {"type": "other", "location": loc}


# ---------------------------------------------------------------- fingerprints

def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip() or f"{cmd[0]} failed")
    return r.stdout.strip()


def sha_file(p, h=None):
    h = h or hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h


def sha_folder(root):
    h = hashlib.sha256()
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            full = os.path.join(base, name)
            h.update(os.path.relpath(full, root).encode())
            try:
                sha_file(full, h)
            except OSError:
                pass
    return h.hexdigest()


def github_fingerprint(src):
    repo, ref, sub = src["repo"], src.get("ref") or "", src.get("subpath") or ""
    if sub:  # last commit that touched the sub-path
        try:
            q = f"repos/{repo}/commits?per_page=1&path={sub}" + (f"&sha={ref}" if ref else "")
            sha = run(["gh", "api", q, "--jq", ".[0].sha"])
            if sha and sha != "null":
                return sha
        except (RuntimeError, FileNotFoundError):
            pass
    line = run(["git", "ls-remote", f"https://github.com/{repo}.git", ref or "HEAD"])
    if not line:
        raise RuntimeError(f"ref '{ref or 'HEAD'}' not found in {repo}")
    return line.split()[0]


def fingerprint(src):
    """Returns (fingerprint or None, note). None means Claude must supply it."""
    t = src["type"]
    if t == "file":
        return "sha256:" + sha_file(src["location"]).hexdigest(), ""
    if t == "folder":
        return "sha256:" + sha_folder(src["location"]), ""
    if t == "github":
        return github_fingerprint(src), ""
    if t == "url":
        req = urllib.request.Request(src["location"], headers={"User-Agent": "ba-assistant"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return "sha256:" + hashlib.sha256(r.read()).hexdigest(), ""
    return None, MANUAL_HINT.get(t, MANUAL_HINT["other"])


# ---------------------------------------------------------------- commands

def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:40].strip("-") or "source"


def cmd_home(a):
    if a.init_local:
        os.makedirs(os.path.join(os.getcwd(), ".ba"), exist_ok=True)
        print(os.path.join(os.getcwd(), ".ba"))
    else:
        print(HOME)


def cmd_detect(a):
    out(detect(a.location))


def cmd_add(a):
    reg = registry()
    info = detect(a.location)
    if a.type:
        info["type"] = a.type
    for s in reg["sources"]:
        if s["location"] == info["location"] and s.get("subpath", "") == info.get("subpath", "") \
                and s.get("ref", "") == info.get("ref", ""):
            sys.exit(f"Already added as '{s['id']}'. Use /ba:sync-sources {s['id']} to refresh it.")
    base = slug(a.title or info.get("repo") or os.path.basename(info["location"]) or info["type"])
    sid, n = base, 2
    while any(s["id"] == sid for s in reg["sources"]):
        sid, n = f"{base}-{n}", n + 1
    fp, note = a.fingerprint, ""
    if not fp:
        try:
            fp, note = fingerprint(info)
        except Exception as e:  # access problem: report, still register nothing
            sys.exit(f"Cannot reach this source: {e}")
    src = dict(info, id=sid, title=a.title or base, purpose=a.purpose or "",
               added_at=now(), checked_at=now(), synced_at=now(), fingerprint=fp or "",
               brief=f"briefs/{sid}.md")
    reg["sources"].append(src)
    save("sources.json", reg)
    os.makedirs(path("briefs"), exist_ok=True)
    out({"added": src, "brief_path": path(src["brief"]), "fingerprint_note": note})


def cmd_list(a):
    reg = registry()
    if a.json:
        return out(reg["sources"])
    if not reg["sources"]:
        return print(f"No sources yet in {HOME}. Add one with /ba:add-source <link or path>.")
    for s in reg["sources"]:
        print(f"{s['id']:<28} {s['type']:<10} synced {s.get('synced_at', '?')[:10]}  {s['title']}")
        print(f"{'':<28} {s['location']}" + (f"  [{s['subpath']}]" if s.get("subpath") else ""))


def cmd_show(a):
    s = find(registry(), a.id)
    out(dict(s, brief_path=path(s["brief"]), cache_path=path("cache", s["id"])))


def cmd_set(a):
    reg = registry()
    s = find(reg, a.id)
    for pair in a.pairs:
        if "=" not in pair:
            sys.exit(f"Expected key=value, got '{pair}'")
        k, v = pair.split("=", 1)
        if k in ("id", "brief"):
            sys.exit(f"'{k}' cannot be changed")
        s[k] = v
    if a.synced:
        s["synced_at"] = s["checked_at"] = now()
    save("sources.json", reg)
    out(s)


def cmd_remove(a):
    reg = registry()
    s = find(reg, a.id)
    reg["sources"].remove(s)
    save("sources.json", reg)
    brief = path(s["brief"])
    if os.path.exists(brief):
        os.remove(brief)
    print(f"Removed '{a.id}'. (Any cached copy in {path('cache', a.id)} was left in place.)")


def cmd_check(a):
    """Compare stored fingerprints with the live source. Changes nothing but checked_at."""
    reg = registry()
    targets = [find(reg, a.id)] if a.id and a.id != "all" else reg["sources"]
    results = []
    for s in targets:
        r = {"id": s["id"], "type": s["type"], "title": s["title"], "location": s["location"],
             "old": s.get("fingerprint", "")}
        try:
            fp, note = fingerprint(s)
            if fp is None:
                r.update(status="manual", how=note)
            else:
                r.update(status="unchanged" if fp == r["old"] else "changed", new=fp)
                if s["type"] == "github" and r["status"] == "changed" and r["old"]:
                    r["compare"] = f"gh api repos/{s['repo']}/compare/{r['old']}...{fp}"
        except Exception as e:
            r.update(status="error", error=str(e))
        s["checked_at"] = now()
        results.append(r)
    save("sources.json", reg)
    out(results)


def cmd_fetch(a):
    """Clone or update a local copy of a GitHub source so it can be read and searched."""
    s = find(registry(), a.id)
    if s["type"] != "github":
        sys.exit("fetch only applies to GitHub sources; read other types with their connector.")
    dest = path("cache", s["id"])
    url = f"https://github.com/{s['repo']}.git"
    if os.path.isdir(os.path.join(dest, ".git")):
        run(["git", "fetch", "--depth", "1", "origin", s.get("ref") or "HEAD"], cwd=dest)
        run(["git", "reset", "--hard", "FETCH_HEAD"], cwd=dest)
    else:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        cmd = ["git", "clone", "--depth", "1"]
        if s.get("ref"):
            cmd += ["--branch", s["ref"]]
        run(cmd + [url, dest])
    out({"path": os.path.join(dest, s.get("subpath") or ""), "commit": run(["git", "rev-parse", "HEAD"], cwd=dest)})


def cmd_config(a):
    cfg = load("config.json", {})
    for pair in a.pairs:
        if "=" not in pair:
            sys.exit(f"Expected key=value, got '{pair}'")
        k, v = pair.split("=", 1)
        if v == "":
            cfg.pop(k, None)
        else:
            cfg[k] = v
    if a.pairs:
        save("config.json", cfg)
    out(cfg)


NEEDS = {  # source type -> connection it depends on
    "github": "github", "confluence": "atlassian", "gdoc": "google-drive",
    "artifact": "artifacts",
}


def cmd_doctor(a):
    """Check local tools and list the connections the library depends on."""
    import shutil
    checks = []

    def add(name, ok, detail, fix=""):
        checks.append({"name": name, "ok": ok, "detail": detail, "fix": fix})

    v = sys.version_info
    add("python", v >= (3, 10), f"Python {v.major}.{v.minor}.{v.micro}",
        "" if v >= (3, 10) else "Optional: install Python 3.10 or newer")
    if shutil.which("git"):
        add("git", True, run(["git", "--version"]))
    else:
        add("git", False, "not installed", "Install git (needed for GitHub repo sources)")
    if shutil.which("gh"):
        try:
            who = run(["gh", "api", "user", "--jq", ".login"])
            add("github-cli", True, f"signed in as {who}")
        except Exception:
            add("github-cli", False, "installed but not signed in", "Run: gh auth login")
    else:
        add("github-cli", False, "not installed",
            "Optional: only needed for private repos (or use a GitHub connector). Install gh, then: gh auth login")
    try:
        os.makedirs(HOME, exist_ok=True)
        probe = path(".write-test")
        open(probe, "w").close()
        os.remove(probe)
        add("library-folder", True, HOME)
    except OSError as e:
        add("library-folder", False, f"{HOME}: {e}", "Set BA_HOME to a folder you can write to")

    srcs = registry()["sources"]
    cfg = load("config.json", {})
    used = {}
    for s in srcs:
        conn = NEEDS.get(s["type"])
        if conn:
            used.setdefault(conn, []).append(s["id"])
    if cfg.get("jira_project"):
        used.setdefault("atlassian", []).append("(jira project " + cfg["jira_project"] + ")")
    if cfg.get("slack_channel"):
        used.setdefault("slack", []).append("(digest to " + cfg["slack_channel"] + ")")
    if cfg.get("digest_time"):
        used.setdefault("scheduled-tasks", []).append("(digest at " + cfg["digest_time"] + ")")
    if cfg.get("sync_schedule"):
        used.setdefault("scheduled-tasks", []).append("(auto sync: " + cfg["sync_schedule"] + ")")
    out({"home": HOME, "sources": len(srcs), "local_checks": checks,
         "connections_in_use": used,
         "connectors_to_verify": ["atlassian", "google-drive", "slack", "artifacts", "scheduled-tasks"],
         "note": "Connectors cannot be checked from this script: verify each with one harmless read. "
                 "Anything listed in connections_in_use that does not work is a blocker (show it as a failed item)."})


CUSTOM_FILES = ["instructions.md", "ticket-standard.md", "brief-template.md",
                "digest-template.md", "impact-template.md"]


def cmd_custom(a):
    """List the customization files and whether each one exists."""
    items = []
    for name in CUSTOM_FILES:
        full = path("custom", name)
        legacy = path(name) if name == "ticket-standard.md" else ""
        exists = os.path.isfile(full)
        if not exists and legacy and os.path.isfile(legacy):
            full, exists = legacy, True
        items.append({"file": name, "customized": exists, "path": full})
    out({"custom_dir": path("custom"), "files": items, "settings": load("config.json", {})})


def cmd_context(a):
    """Short summary for the SessionStart hook. Prints nothing when there are no sources."""
    srcs = registry()["sources"]
    if not srcs:
        if not os.path.isdir(HOME):  # fresh install: point at setup once, until it has run
            print("BA Assistant plugin is installed but not set up yet. If the user asks about BA work, "
                  "documents, Jira tickets or the daily digest, suggest running /ba:setup first "
                  "(it checks connections and explains how to install the missing ones).")
        return
    cfg = load("config.json", {})
    print("\n".join(index_lines(srcs)))
    try:
        max_age = float(cfg.get("sync_max_age_days", 7))
    except ValueError:
        max_age = 7
    limit = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=max_age)
    stale = [s["id"] for s in srcs
             if s.get("checked_at", "") < limit.strftime("%Y-%m-%dT%H:%M:%SZ")]
    if stale:
        print(f"Stale: {len(stale)} source(s) not checked for changes in over {max_age:g} day(s) "
              f"({', '.join(stale[:8])}{'...' if len(stale) > 8 else ''}). Before relying on them, "
              "run /ba:sync-sources, and mention to the user that /ba:setup sync can automate this.")
    if cfg.get("sync_schedule"):
        print(f"Automatic sync: {cfg['sync_schedule']} (last run: {cfg.get('last_auto_sync', 'not yet')}; "
              f"log: {path('sync-log.md')})")
    if cfg.get("jira_project"):
        print(f"Default Jira project: {cfg['jira_project']}")
    if os.path.isfile(path("custom", "instructions.md")):
        print(f"Team instructions for BA work: {path('custom', 'instructions.md')} (read before any BA task)")
    if cfg.get("language"):
        print(f"Language for BA output: {cfg['language']}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("home", help="print the BA home folder")
    s.add_argument("--init-local", action="store_true", help="create ./.ba so this project has its own knowledge base")
    s.set_defaults(fn=cmd_home)

    s = sub.add_parser("detect", help="classify a link or path")
    s.add_argument("location")
    s.set_defaults(fn=cmd_detect)

    s = sub.add_parser("add", help="register a source")
    s.add_argument("location")
    s.add_argument("--title")
    s.add_argument("--purpose", help="one line: what this source is for")
    s.add_argument("--type", help="override the detected type")
    s.add_argument("--fingerprint", help="required for confluence / gdoc / artifact sources")
    s.set_defaults(fn=cmd_add)

    s = sub.add_parser("list", help="list sources")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_list)

    s = sub.add_parser("show", help="show one source")
    s.add_argument("id")
    s.set_defaults(fn=cmd_show)

    s = sub.add_parser("set", help="update fields of a source: set <id> key=value ...")
    s.add_argument("id")
    s.add_argument("pairs", nargs="*")
    s.add_argument("--synced", action="store_true", help="also stamp synced_at")
    s.set_defaults(fn=cmd_set)

    s = sub.add_parser("remove", help="remove a source and its brief")
    s.add_argument("id")
    s.set_defaults(fn=cmd_remove)

    s = sub.add_parser("check", help="detect changes: check [id|all]")
    s.add_argument("id", nargs="?")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("fetch", help="clone/update a local copy of a GitHub source")
    s.add_argument("id")
    s.set_defaults(fn=cmd_fetch)

    s = sub.add_parser("config", help="show or set settings: config [key=value ...]")
    s.add_argument("pairs", nargs="*")
    s.set_defaults(fn=cmd_config)

    s = sub.add_parser("custom", help="list customization files and settings")
    s.set_defaults(fn=cmd_custom)

    s = sub.add_parser("doctor", help="check local tools and which connections the library needs")
    s.set_defaults(fn=cmd_doctor)

    s = sub.add_parser("context", help="summary for the session-start hook")
    s.set_defaults(fn=cmd_context)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
