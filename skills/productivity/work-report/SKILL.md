---
name: work-report
description: Save a self-contained work report (bug fix, investigation, refactor) as a note in the Journal notebook. Use when the user asks to "save a report", "write this up", "log this work", or document a completed investigation/fix.
argument-hint: "What was worked on? (optional — defaults to the current task)"
---

Write up the work just completed as a standalone note in the **Journal** notebook. The report must be understandable later **without** opening the codebase — so explain the issue, the cause, and the solution in prose, and inline the key code.

## Where to save

Use the Inkdrop MCP server. Locate the `Journal` notebook with `list-notebooks` (for this setup it's `AI Agents / Journal`, `book:rUkUZqux`). Create a **new** note unless the user asks to update an existing one. Set the note `status` to `completed` when the work is done and verified, `active` if still in progress.

## Note title

The title must **describe the issue/outcome**, not the analysis. Write the symptom or result, in plain words.

- Good: `Switching between workspaces shuffles/animates the tag list`
- Good: `Sidebar arrow-key navigation triggers unwanted layout animations`
- Avoid: `Root cause: …`, `Investigation`, `Bugfix notes`, `Fix #1234` — these describe the document, not the problem.

## What to include

Write these sections (skip any that don't apply; keep prose tight):

1. **Context** — project, branch, date (absolute, e.g. `2026-05-31`), and a one–two line statement of the **symptom**: what the user saw and how to reproduce it. Link the fix commit(s) by URL if they exist.
2. **Root cause** — explain *why* it happened, grounded in evidence (cite the actual file/function/line, or library source). State the mechanism, not a guess. If the bug is timing/sequence-related, add a Mermaid sequence diagram (see the `inkdrop` skill).
3. **Fix / solution** — how it was actually fixed, with the real diffs/snippets. If the fix spans multiple repos or parts, give each its own labeled sub-section. Note the **scope** (what was and wasn't touched, and why).
4. **Wrong turns** (optional but valuable) — approaches tried that did **not** work, and why. This stops a future session (or agent) from repeating them.
5. **Status** — `Fixed` / `Pending verification` / `Open`, plus any follow-ups or manual checks still needed.

Do not duplicate what's already in commits/PRDs/ADRs — reference those by URL. The report's job is the *reasoning*: issue → cause → solution.

## Formatting

Compose the body with Inkdrop's markdown features — see the **`inkdrop`** skill for the exact syntax of code-block attributes, Mermaid diagrams, math, and note links. For a work report specifically:

- **Inline the key code** with `filename`+`line` attributes so snippets are clickable; use a `diff` block for a before/after change. Prefer `filename`+`line` over a GitHub `url` when the code is uncommitted or the repo is private.
- When the issue is about **sequence or timing**, add a Mermaid `sequenceDiagram` — it shows the mechanism faster than prose.
- Link related Journal notes by their `inkdrop://note/<noteId>` URI (use `search-notes` to find the id) so the trail of work stays connected.

## After saving

Report the created/updated note back to the user as an Inkdrop note link (see the `inkdrop` skill for the URI format), and state the `status` you set.
