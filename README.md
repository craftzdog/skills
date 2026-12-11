# Craftzdog's Agent Skills

A collection of my agent skills — reusable
instruction sets that an agent loads on demand to apply specialized knowledge and
workflows. Each skill is a folder under `skills/` containing a `SKILL.md` with YAML
frontmatter (`name`, `description`) and, optionally, supporting `references/` or
`scripts/` that the skill pulls in when relevant.

## Skills

- **[`make-app-videos`](skills/make-app-videos/SKILL.md)** — Makes release, tutorial and talk videos for a software product as code with Remotion: a mascot narrates with a generated voice, or camera footage is cut clean and slides are laid over it, with subtitles and thumbnails. Comes with the cut, subtitle and capture scripts. _(uses [Remotion](https://www.remotion.dev/), ffmpeg, mlx-whisper and Gemini TTS)_
- **[`translate-ui-to-japanese`](skills/translate-ui-to-japanese/SKILL.md)** — Translates an app's UI from English into natural Japanese: wording rules for buttons, toggles and punctuation, how to build a message catalog that survives Japanese word order, and the layout breaks to look for.

## Using these skills

### With the `skills` CLI

The catalog layout (`skills/<name>/SKILL.md`) is discoverable by the
[`skills`](https://github.com/vercel-labs/skills) CLI, so you can add the whole set
from this repo:

```bash
npx skills@latest add craftzdog/skills
```

### Manually

Agents that support the `SKILL.md` format discover skills placed under a `skills/`
directory in either scope:

- **Personal** — `~/.claude/skills/` (available across all your projects)
- **Project** — `.claude/skills/` (shared with a specific repo)

Copy or symlink an individual skill folder (the one containing `SKILL.md`) into one
of those locations:

```bash
# Make a single skill available across all your projects
ln -s "$PWD/skills/translate-ui-to-japanese" ~/.claude/skills/translate-ui-to-japanese
```

The agent reads each skill's `name` and `description` and activates the skill on its
own when a task matches. You can also invoke one explicitly by name (e.g.
`/translate-ui-to-japanese`).

## License

Released under the [MIT License](LICENSE) © Takuya Matsuyama.
