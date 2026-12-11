---
name: make-app-videos
description: Make videos for a software product as code with Remotion - a release video or a short tutorial narrated by a mascot with a generated voice, or a talk video where camera footage of the developer is cut clean and slides, diagrams and app clips are laid over it as a transparent overlay, with subtitles. Use when asked to create, generate, edit or automate a release video, a "what's new" video, a tutorial or user-manual video, an onboarding video, an email GIF thumbnail of a video, or a talking-head video with slides, or to cut retakes and blanks out of footage of someone reading a script.
---

# Make app videos with Remotion

A video is a [Remotion](https://www.remotion.dev/) project: scenes, slides, diagrams and the
mascot are React components, and a new video is a new scene list, not a new project. The agent
writes the code, records the app, generates the voice, cuts the footage and renders. The user
brings the content (release notes, a script, an article) and the taste (assets and corrections).

## Pick the kind of video

| The user wants                                       | Presenter         | Read                                                         |
| ---------------------------------------------------- | ----------------- | ------------------------------------------------------------ |
| A release video: intro, one scene per feature, outro | Mascot, TTS voice | [references/narrated-video.md](references/narrated-video.md) |
| A tutorial or user-manual video, 20 to 40 seconds    | Mascot, TTS voice | [references/narrated-video.md](references/narrated-video.md) |
| A release video with the developer on camera         | The developer     | [references/talk-video.md](references/talk-video.md)         |
| A talk or vlog: an article read to the camera        | The developer     | [references/talk-video.md](references/talk-video.md)         |

A small update suits the mascot: nobody has to film. Big news suits the developer on camera. Both
can share one scene list, so one release can give both videos.

No project yet? Read [references/project-setup.md](references/project-setup.md) first.

## What the user must bring

Ask for what is missing before building:

- **The content.** The release notes or the index of what changed in this version, the script, or
  the article. Read it and propose the scene list: one scene per feature worth showing, and leave
  out fixes nobody can see.
- **Assets.** Remotion has none. A mascot (a few poses, a few frames each, as PNGs), a logo, fonts,
  music the user has a license for, and backgrounds. Reuse what the user already has from earlier
  videos, so the result looks like theirs. To match an effect from another tool, ask for a rendered
  example of it and replicate the look in code.
- **A way to record the app.** A script that drives the real app (for example with Playwright)
  and saves a clip. See "Record the real app" below.

## Rules that hold for every video

**Record the real app, draw only what can't be recorded.**

- Clips come from the real app run by a script, with a throwaway profile and made-up sample data
  that looks lived-in. Never real user content.
- Record large enough that the app's text is readable in the final frame. If it isn't, zoom the
  recording; don't shrink the mascot or the title.
- Draw the pointer, a click ripple and a keystroke badge into the clip, so viewers see what was
  done. A release video shows shortcuts, because its viewers already use the app. A tutorial clicks
  buttons instead.
- Draw in Remotion what has no window to record: a terminal session, something that crosses two
  apps, a diagram. Drawn output is an approximation; tell the user which scenes are drawn.

**Keep one voice, one mascot, one look.** The TTS voice and its style prompt, the fonts, the music
and the default background are the user's choices. Use the same ones in every video and don't
change them without asking. After a voice change, regenerate every line.

**Look at frames before showing anything.** A render that exits with 0 says nothing about how it
looks. Render stills or a contact sheet and check them:

```sh
npx remotion still <Composition> <out>.png --frame=<n>
ffmpeg -loglevel error -y -i <video>.mp4 -vf "fps=1/3,scale=960:-1,tile=3x6" -frames:v 1 <sheet>.png
```

Check each scene for: readable text, nothing cut off, the mascot's pose and bubble matching what
is on screen, nothing covering the presenter's face, no line wrapping, and text readable on the
background.

**Make a pilot before a long render.** For a video of several minutes, render the first two
minutes at 1080p and let the user judge the sizes, positions and pace. A pilot takes minutes, and a
full 4K render can take half an hour each time.

**Say what you could not check.** You cannot hear. Cuts are checked by audio level and by
transcribing the result again, and the narration is not checked at all. Tell the user that, and
list the times worth a listen.

**Never change or delete the footage.** Write new files next to it. Keep working files in a
scratch folder.

**Publishing is the user's step.** Uploading, posting and changing a public video happen only
when asked. Never overwrite a published file without asking: pages and emails link to it.

**Turn corrections into rules.** When the user corrects a size, a position, a wording or a cut,
write it into the project's own skill or README, so the next video starts from it. Keep each
video's code in the repository; the next one copies from it.

## Scripts

In this skill's `scripts/` folder. Run the Node ones from the root of the Remotion project, and the
Python ones with `uv run` and `python -I`. The cut scripts need ffmpeg, and the transcription ones
need [mlx-whisper](https://github.com/ml-explore/mlx-examples/tree/main/whisper) (Apple Silicon).

| Script                                                    | What it does                                                            |
| --------------------------------------------------------- | ----------------------------------------------------------------------- |
| `tts.mjs`                                                 | Narration lines to MP3s with Gemini TTS, and each line's duration       |
| `utterances.py`                                           | Transcribes a talk one utterance at a time, so retakes show up          |
| `cut.py`                                                  | Takes to keep → frame-exact keep ranges, a preview WAV, section lengths |
| `trim_pauses.py`, `cut_fillers.py`                        | Shorten long pauses; cut "uh" where it is quiet on both sides           |
| `joins.py`, `settle_joins.py`                             | List the joins of a cut by loudness; move loud ones to silence          |
| `render_cut.py`, `render_preview.py`                      | Render the cut as ProRes 422, or some sections at 1080p                 |
| `srt.py`                                                  | Subtitles from a word-timed transcript of the cut                       |
| `retime.py`                                               | Move slide cues and subtitles from one cut to another                   |
| `stills.sh`                                               | Overlay stills over the footage, tiled into one sheet                   |
| `screenshot.mjs`, `record_page.mjs`, `frames_to_movie.py` | Capture a web page as a PNG, or an animated one as a movie              |
| `thumbnail.html`                                          | A thumbnail: two lines of text over a frame of the footage              |
