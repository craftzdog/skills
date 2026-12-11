# A video narrated by the mascot

Two shapes share everything here:

- **Release video.** An intro, one scene per feature, an outro. One line per scene.
- **Tutorial.** One action a new user should take, in 20 to 40 seconds, usually one clip with a
  line cued to each step. It belongs to one docs page or one onboarding email.

## 1. Write the outline first

- Get the feature list from the release notes or the user. For a tutorial, read the docs page or
  the email it belongs to, and show the same steps in the same words.
- Write the mascot's lines before recording anything. Show the user the outline when the list is
  long or the task is new.
- Build the app from the version being released before recording.

## 2. One scene per feature

Pick the lightest form that shows the feature:

- **A clip** for anything that moves.
- **A screenshot** for a setting or a static view.
- **Phone screenshots** for a mobile release, one or two per scene.
- **Camera footage** for what happens outside the app, such as talking to a voice assistant.
- **A drawn scene** for what can't be recorded, such as a terminal.
- **A list slide** for what has nothing to capture but deserves more than a spoken line: the
  thinking behind the release, the bug fixes, a closing thought.

## 3. Size on screen

Let the scenes fill the frame and draw the mascot and his bubbles over the lower part. The bubbles
come and go, so they don't get in the way, and reserving a band for them makes everything small.

- Make each clip and screenshot as large as the scene allows, then look at a still. If the app's
  text is hard to read at the video's normal size, it is too small.
- Keep what matters in a screenshot out of the lower left, where the mascot stands.
- **Phone screens are portrait.** Under a centered title they come out tiny. Put the title on the
  left and give the screens the full height. Two fit beside a title; with three, drop one or
  split the scene.
- **Camera footage:** leave out the subtitle and make it as wide as fits under the title. The
  narration says what the subtitle would.
- **Tutorials:** no title above the clip; the first line states the topic. When the result
  appears in one part of the window, zoom into it slowly, and check what the zoom cuts off.

## 4. Narration

- One or two short sentences per scene, saying what is new and why it is nice. A scene stretches
  to fit its line, so a long line makes a slow scene.
- Give a longer passage its own slide. Extra lines on the intro or outro card make it sit still
  for many seconds.
- The mascot doesn't say "I". Turn the developer's first-person thoughts into statements about the
  app.
- Spell out in `text` what the voice would misread ("six point three"), and write it normally in
  `caption` ("v6.3"). Use `caption` too for an exclamation mark the voice shouldn't act out.
- In a tutorial, cue each line to the second its action happens in the clip. A line that starts
  early reads as out of sync, and a line must finish before the next one starts: compare the
  generated durations.
- Open a tutorial with what it is about ("Let's ...") and close with why it helps.

Generate the audio, which also writes each line's `duration` into the file:

```sh
node <skill>/scripts/tts.mjs src/projects/release/narration.json public/release/<version>/narration \
  --voice <voice> --style "<style prompt>"
```

Pass ids after the options to regenerate only those lines. `GEMINI_API_KEY` must come from the
environment; never write it to a file. The model name is `TTS_MODEL` at the top of the script:
check the Gemini docs for the current one before the first run
(https://ai.google.dev/gemini-api/docs/speech-generation).

## 5. The mascot's pose

Pick each scene's pose by what the drawing shows, not by its file name. Cheering for the intro,
the outro and a closing line, neutral for instructions, surprised when a result appears.

## 6. Check before showing the user

Render, then look at a contact sheet (see SKILL.md). Check each scene for the right pose, the
bubble matching the feature on screen, readable text, nothing cut off, no second pointer in a
clip, and headings and bubbles readable on the background. Run the project's lint, type check
and tests.

Tell the user the length, which scenes are drawn instead of recorded, and that you have not
listened to the audio.

## 7. Thumbnail and poster

- **GIF thumbnail** for places that can't play a video: about 600x338, a loop of about 3.5
  seconds, under 500 KB.

  ```sh
  npx remotion render <Thumbnail> <out>.gif --codec=gif --every-nth-frame=6 --scale=0.5
  ```

  - Loop the most recognizable moment. A change of the whole window makes the file large; pick a
    part with less movement.
  - Look at several frames. Move the crop so the play button and the bubble don't cover the key
    part.
  - Camera footage makes a large GIF because of its grain. Denoise it and cut the colors, then
    look at the result again:

    ```sh
    ffmpeg -y -i <in>.gif -filter_complex "[0:v]hqdn3d=8:8:16:16,split[a][b];[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" <out>.gif
    ```

- **Poster** for a page that shows an image before the video plays: a still from a frame where
  the mascot's first line is on screen.

  ```sh
  npx remotion still <Composition> <out>.jpg --frame=30 --image-format=jpeg
  ```

Show the thumbnail to the user before it goes anywhere.

## 8. Publish, when asked

- Upload the MP4, the poster and the GIF under stable names, so a re-recorded video can replace
  the old one without editing the pages that link to it. Have the upload script refuse to replace
  an existing file unless told to.
- Check that each URL loads before posting it.
- After a UI change: record again, measure the cue seconds again, render, and upload over the same
  URLs.
