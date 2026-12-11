# Set up the video project

One repository holds every video. Start it with `npx create-video@latest` and read the Remotion
docs for the current API before writing components: https://www.remotion.dev/docs

## Layout

```text
src/
  shared/             what every video uses
    Mascot.tsx        the mascot, its speech bubbles and the line's audio
    narration.ts      the narration line type and its timing helpers
    Scene.tsx, WindowFrame.tsx, theme.ts, backgrounds.ts
    scenes/           reusable scenes: VideoFeature, ImageFeature, ScreenshotsFeature,
                      FootageFeature, Terminal
  projects/
    release/          the release video: scenes.tsx, narration.json, ReleaseVideo.tsx
    onboarding/       one short tutorial per entry of a list
    talk/<talk>/      the slides of one talk
public/
  shared/             mascot frames, icons, music, backgrounds
  <project>/...       each video's clips, screenshots and narration MP3s
scripts/              recording scripts, upload scripts
```

- `shared` never imports a project, and a project never imports another project. Enforce it with
  a lint rule.
- A scene made for one video stays in that video's folder. Move it to `shared` when a second video
  needs it, and make it take its content as props then.
- A new release is a new scene list and a new narration file. Keep the old assets in a folder per
  version (`public/release/<version>/`).

## The parts to build once

**Narration.** `narration.json` is a list of lines:

```json
[
  {
    "id": "intro",
    "text": "Let's see what's new in version six point four!",
    "caption": "Let's see what's new in v6.4!",
    "duration": 5.86
  }
]
```

`text` is spoken, `caption` is shown when it differs, and `duration` is written by `tts.mjs`. A
scene names the ids it speaks. Its length is the longer of its own content (a clip's length) and
its narration, plus a short tail, so a scene stretches to fit its line.

**Mascot.** A component at the bottom left that plays each line's audio from its start frame,
swaps mouth frames while a line plays, and shows each sentence in a speech bubble as it is spoken.
Sentence times can be estimated from the line's duration and each sentence's share of the
characters. Describe each pose in the `Pose` type by what the drawing shows (neutral, surprised,
sad, cheering), because file names like `speaking-4` say nothing.

**Scenes.** Each takes a title, an optional subtitle and its media:

- `VideoFeature`: an app recording in a window frame, with an optional slow zoom into the part
  where the result appears.
- `ImageFeature`: a screenshot.
- `ScreenshotsFeature`: a row of phone screens, beside the title or below it.
- `FootageFeature`: camera footage with its own sound. The scene's narration starts after the
  speech in the footage ends.
- `Terminal`: a drawn terminal that types a prompt and prints a reply.
- A list slide: a title over three to five one-line items, for what has nothing to capture.

**Backgrounds.** An animated background behind all scenes makes the biggest difference to the
look. Stock motion backgrounds work well when slowed down so they move gently:

```sh
ffmpeg -ss <start> -t 5.9 -i <source>.mp4 -an \
  -vf "scale=1920:1080:flags=lanczos,setpts=10*PTS,framerate=fps=30:scene=100" \
  -c:v libx264 -pix_fmt yuv420p -crf 17 -preset slow public/shared/backgrounds/<name>.mp4
```

Stretch one background over the whole video, and let a scene override it. Prefer a dark one:
white bubbles, headings and the mascot stand out on it. Check that text still reads on a bright
one before choosing it.

**Thumbnail.** A composition that loops a few seconds of a clip with a play button in the middle
and the mascot saying one line at the bottom left. Rendered as a GIF, it stands in for the video
where a video can't play, such as an email.

**Overlay.** For talk videos: a composition with a transparent background that plays the same
scenes in a column beside the presenter, each for as long as its section of the talk lasts. Its
frame rate must equal the footage's.

## Record the real app

Write one recording script per clip and keep it in the repository, so a clip can be recorded
again after the UI changes. A recorder for a desktop or web app can be built on Playwright's
`recordVideo`:

- Run the app with a throwaway profile, and seed it with a made-up project so it doesn't look
  empty. Open a real-looking state before recording starts.
- Keep the app's windows hidden while recording if the platform allows it. A visible window
  steals focus, and the user's own mouse changes hover states in the clip.
- Inject a visible pointer with a click ripple, and a badge for each keystroke.
- Trim the clip to the demo with ffmpeg.
- A change made by something outside the app (an agent, a sync) can be written into the app's
  data while recording, so the screen visibly changes.

## Fonts and licenses

- Fonts are read from the machine. Check a still for them before rendering on another machine.
- Music and stock backgrounds have licenses. Record in the README where each file came from and
  where it may be used, and don't commit them to a public repository.
- Check Remotion's own license terms for the user's company size: https://www.remotion.dev/docs/license
