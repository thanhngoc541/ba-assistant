# ba: Business Analyst Assistant

A Claude plugin for business analysts. Add your project's documents and references once (GitHub repos, Markdown files, Confluence pages, Google Docs, Claude artifacts, web pages); Claude verifies it can read each one, writes a brief on what it is and what to do with it, and keeps it in sync when it changes. With that library it answers questions with citations, drafts Jira tickets from requirements (with confirmation questions and a Create in Jira button), checks tickets for readiness and business rules, analyses the impact of a change, and posts a daily Jira digest to Slack at 8:00.

Install:

```
/plugin marketplace add thanhngoc541/ba-assistant
/plugin install ba@ba-assistant
```

Start with `/ba:setup`, then `/ba:add-source <link or path>`.

Full guide: https://github.com/thanhngoc541/ba-assistant

Privacy: no server, no analytics; your library stays on your computer. Full policy: https://github.com/thanhngoc541/ba-assistant/blob/main/PRIVACY.md
