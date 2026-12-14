---
name: neovim-code-tour
description: Walk the user through code inside their own running Neovim - load an ordered list of stops (file, line and a one-line note each) into its quickfix list, so they can step through a change, a feature or an unfamiliar area with :cnext and Enter instead of reading paths in the chat. Use when the user asks to be guided, walked or shown through the codebase, a diff, a branch or "how X works" in their Neovim, nvim or editor, or asks to open several places in Neovim in a reading order. Not for opening a single file.
---

# Code tour in the user's Neovim

A tour is a quickfix list in the Neovim the user already has open: one entry per place worth
reading, in the order that explains the code, each with a note that says what to look at. The
user moves through it at their own pace, and the chat keeps the same list as a table.

## 1. Choose the stops

The order is the explanation, so pick it on purpose:

- For a data flow, follow the data: where it comes in, each place that changes it, where it is
  used.
- For a change, start at the reason for it (an input file, a type, a failing case), then the new
  code, then its callers, then the tests.
- Point at the exact line: the function's signature, the constant, the call. Not line 1 of a
  file, unless the whole file is the point.
- One fact per stop, written as what the reader should notice there: "Picks the file for each
  language; fails when the English one is missing", not "the select function".
- Keep it between 5 and 15 stops. Leave out what the user can infer; a longer tour is two tours.
- Include generated output or a test when seeing the result makes an earlier stop clear.

Find each line number with a search just before loading. Do not reuse numbers from earlier in the
conversation, because edits move them.

## 2. Load it

Write the stops to a JSON file in a scratch folder, not in the project:

```json
[
  { "file": "src/build.ts", "line": 74, "text": "Builds one language: groups notes by category" },
  { "file": "src/index.ts", "line": 87, "text": "The entry point the apps call" }
]
```

`file` is relative to the project root. Then run the bundled script:

```sh
python3 scripts/code_tour.py --cwd <project root> --title "<what the tour covers>" --stops <stops.json>
```

It finds the Neovim whose working directory is the project root, checks that every stop exists,
replaces nothing (the tour is added as a new quickfix list, so `:colder` brings back the user's
previous one), numbers the notes, opens the list and shows the first stop.

When it reports that no Neovim, or more than one, runs in that folder, show the user the folders
it listed and ask which to use. Never load a tour into an instance of another project. For a git
worktree, the project root is the worktree, not the main checkout.

## 3. Tell the user how to move

Say this in the reply; many people do not use the quickfix list daily:

- Enter on a line of the list at the bottom opens that stop. `Ctrl-w j` moves to the list.
- `:cnext` and `:cprev` (short `:cn`, `:cp`) go one stop forward and back from anywhere.
- `:cc 5` jumps to stop 5. `:copen` and `:cclose` show and hide the list.

Then give the same stops as a table (number, `path:line`, note), so the tour is readable without
the editor and the user can ask about a stop by its number.

## When a key does nothing

Look before guessing; the running instance can be asked directly:

```sh
nvim --server <socket> --remote-expr 'execute("verbose nmap <CR>") . execute("verbose nmap <C-M>")'
nvim --server <socket> --remote-expr 'printf("%s %d", &buftype, getqflist({"idx": 0}).idx)'
```

- Enter and `Ctrl-m` are one key to Neovim, so a normal-mode mapping of `<C-m>` in the user's
  config also takes Enter in the quickfix window. The script sets a buffer mapping that restores
  Enter there for this session. For a lasting fix, offer this for their config, and change their
  dotfiles only when they ask:

  ```lua
  vim.api.nvim_create_autocmd("FileType", {
    pattern = "qf",
    callback = function(event)
      vim.keymap.set("n", "<CR>", "<CR>", { buffer = event.buf })
    end,
  })
  ```

- A stop that seems not to open may already be on screen in another split. Neovim opens a stop
  in the split used last (`switchbuf`), not the one the user is looking at. `:only` in the split
  to keep, then `:copen`, gives one view.

## Limits

- The script sends commands to an editor the user is typing in. Load a tour only when asked, and
  do not send other keys or commands to move the user around afterwards; they drive.
- It needs Neovim started normally (it listens on a socket by default) and `nvim` on the PATH.
  A Neovim on another machine or in a container is out of reach; give the table only.
