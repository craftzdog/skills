# Craftzdog's Agent Skills

A collection of my agent skills — reusable
instruction sets that an agent loads on demand to apply specialized knowledge and
workflows. Each skill is a folder under `skills/` containing a `SKILL.md` with YAML
frontmatter (`name`, `description`) and, optionally, supporting `references/` or
`scripts/` that the skill pulls in when relevant.

## Skills

- **[`make-app-videos`](skills/make-app-videos/SKILL.md)** — Makes release, tutorial and talk videos for a software product as code with Remotion: a mascot narrates with a generated voice, or camera footage is cut clean and slides are laid over it, with subtitles and thumbnails. Comes with the cut, subtitle and capture scripts. _(uses [Remotion](https://www.remotion.dev/), ffmpeg, mlx-whisper and Gemini TTS)_
- **[`neovim-code-tour`](skills/neovim-code-tour/SKILL.md)** — Walks you through code inside your own running Neovim: the agent loads an ordered list of stops, each with a note on what to look at, into the quickfix list, and you step through it with `:cnext` and Enter. Comes with the script that finds the right Neovim and loads the tour. _(uses Neovim's `--server` remote API and Python 3)_
- **[`translate-ui-to-japanese`](skills/translate-ui-to-japanese/SKILL.md)** — Translates an app's UI from English into natural Japanese: wording rules for buttons, toggles and punctuation, how to build a message catalog that survives Japanese word order, and the layout breaks to look for.

## Using these skills

### With the `skills` CLI

The catalog layout (`skills/<name>/SKILL.md`) is discoverable by the
[`skills`](https://github.com/vercel-labs/skills) CLI, so you can add the whole set
from this repo:

```bash
npx skills@latest add craftzdog/skills
```

### With APM

[APM](https://github.com/microsoft/apm) (Agent Package Manager) installs the same
layout and records the dependency in your project's `apm.yml`, so a bare
`apm install` on another machine gets the same skills:

```bash
# All skills
apm install craftzdog/skills

# A single skill
apm install craftzdog/skills --skill translate-ui-to-japanese
```

## License

Released under the [MIT License](LICENSE) © Takuya Matsuyama.
