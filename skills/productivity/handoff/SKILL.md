---
name: handoff
description: Write a handoff for the next agent to pick up this issue, and log today's session in the Journal.
argument-hint: "What will the next session focus on? (optional)"
---

Write a handoff on the active issue note so the next agent can continue, and append a session log to today's Journal note.
Write a handoff document summarising the current conversation so a fresh agent can continue the work.
Save to Inkdrop - not the current workspace.

Do not duplicate content already captured in other artifacts (PRDs, ADRs, commits, diffs).
Reference them by path or URL instead.

Redact any sensitive information, such as API keys, passwords, or personally identifiable information.

If the user passed arguments, treat them as a description of what the next session will focus on and tailor the doc accordingly.

## Template

- **Note title**: Brief summary of the session
- **Notebook**: The `Journal` notebook (ID: `book:rUkUZqux`)

```markdown
---
projectDir: Path to the project root
gitBranch: Current git branch
description: Brief description of the current issue and what was done this session
---

<Links to the related notes, parent plan note, etc. in a bullet list>

## TL;DR

## ...
```
