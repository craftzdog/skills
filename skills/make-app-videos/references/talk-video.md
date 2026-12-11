# A video with the developer on camera

The developer reads a script or an article to the camera. The video is that footage without the
retakes and blanks, with slides beside them that show what they are talking about.

- **Talk release video:** the slides are the scenes of the narrated release video, and the mascot
  reacts in the corner without a voice or bubbles. Make the narrated video's scene list first.
- **Talk or vlog:** the slides are drawn for this talk: websites, posts, diagrams, key points.

`<skill>` below is this skill's folder. Files are made next to the footage, `<footage>` being its
name without the extension:

| File                              | What it is                                         |
| --------------------------------- | -------------------------------------------------- |
| `<footage> (pilot).mp4`           | The first two minutes with slides, 1080p           |
| `<footage> (cut).mov`             | The footage without retakes and blanks, ProRes 422 |
| `<footage> (overlay).mov`         | The slides on transparency, ProRes 4444            |
| `<footage> (cut).srt`             | Subtitles for the cut, one file per language       |
| `<footage> (final).mp4`           | Cut + slides + music, to upload                    |
| `<footage> (cut).takes.json` etc. | The cut lists, to render the same cut again        |

The render commands use Apple's VideoToolbox encoders. On another system, replace
`prores_videotoolbox` with `prores_ks` and `hevc_videotoolbox` with `libx265`.

## Advice for filming

- Leave a pause of about two seconds between sections, so the cuts are easy to find.
- A retake is fine: say the whole sentence again. The last complete take is used.
- Timing doesn't have to be exact. Each slide stays for as long as its section is spoken.

## Plan first

Write an editing plan where the user can read it (a note or a Markdown file) and keep it up to
date: decisions, the cuts with footage times, the slides with their assets, caption fixes,
chapters, a checklist. Ask what the footage and the script don't tell you:

- Which file to cut from, if there is a color-graded copy next to the raw one.
- Where the presenter is in the frame. Look at a frame: the slides go on the other side, in a
  column that stops before their shoulder.
- Mascot or not, a title slide or not, music or not, subtitles as files or burned in.
- How to show other people's pages (a screenshot in a browser frame with its URL works).
- Which take to keep when two complete takes differ.

## 1. Find the takes

```sh
ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate,width,height "<footage>.mov"
ffmpeg -loglevel error -y -i "<footage>.mov" -vn -ac 1 -ar 16000 <scratch>/talk.wav
uv run -q --with mlx-whisper --with numpy python -I <skill>/scripts/utterances.py \
  <scratch>/talk.wav <scratch>/utterances.json --prompt "<product names and jargon>"
```

`utterances.py` splits the talk at pauses and transcribes each piece on its own, so retakes show
up as lines that repeat. A transcript of the whole file hides them and gets the times wrong across
silences.

- Keep the **last complete take** of each line of the script. Drop false starts, fragments and
  lines that stop mid-sentence.
- Keep ad-libs that add something (a greeting, a remark, a sign-off), and say which ones in the
  report.
- Give each kept take the `section` it belongs to: a scene of the release video, or a part of the
  article (`intro`, …, `outro`). Takes of one section must be next to each other.

## 2. Cut

Write `takes.json` in the order of the final video. The format is at the top of `cut.py`.

```sh
uv run -q --with numpy python -I <skill>/scripts/cut.py <scratch>/talk.wav <scratch>/takes.json \
  <scratch>/keeps.json --fps <r_frame_rate> --preview <scratch>/cut.wav \
  --sections <project>/talk-sections.json
```

It snaps each take to whole frames, with 0.1 s before the first word and 0.2 s after the last.
`talk-sections.json` is how many frames the talk spends on each section; the overlay reads it.

Then tighten it. Each of these takes `talk.wav keeps.json out-keeps.json out-sections.json cut.wav`:

1. `trim_pauses.py` shortens long pauses inside takes.
2. `joins.py talk.wav keeps.json` lists every join with the loudness on both sides.
   `settle_joins.py` moves each loud join to the nearest silence. A join that stays `LOUD` has no
   silence next to it: tell the user its time.
3. `cut_fillers.py` (English; it also takes the current `cut.wav` as its second argument) cuts
   "uh" and "um", but only where it is quiet on both sides, and lists the rest.

**Never place a cut from Whisper's word times alone.** Most fillers run straight into the next
word, and such a cut lands mid-word; a listener hears it at once. A stumble with no silence around
it stays in. List those for the user instead of cutting them.

Check `cut.wav` before rendering anything: transcribe it again and read it against the script. It
should read as one clean pass. Re-transcribing also shows stumbles the first pass hid, such as a
word said twice. Fix a bad join by moving that take's `start` or `end`, or with `trimStartFrames`
for a click before the first word.

Render the cut (about 10 GB for two minutes of 4K):

```sh
python -I <skill>/scripts/render_cut.py <scratch>/keeps.json "<footage>.mov" "<footage> (cut).mov"
```

## 3. Slides

The overlay is a composition with a transparent background, at the footage's frame rate, whose
length is the sum of the sections.

- **Layout.** A `column` slide is drawn beside the presenter, who stays visible. A `full` slide
  covers the frame with a background while the voice goes on: only for a diagram or code that
  needs the room.
- **Timing.** Every time is a second of the cut, taken from the word times of the cut's
  transcript. A slide comes in on the word it belongs to, each line or box appears when it is
  said, and the slide leaves when the topic ends. No slide during the greeting, and gaps between
  slides so the face is seen alone regularly.
- **Text follows the talk,** not the script, where they differ. Don't invent details the
  presenter didn't say, such as exact command flags or numbers. In a release video this changes
  the shared scene, so say so.
- **Fit the column.** A list item must fit on one line; shorten it if it wraps. Text must read
  over the bright parts of the room.
- **Reusable parts.** A panel with a title and a caption, a list whose points appear one by one,
  a flow of boxes and arrows, a diagram with cued nodes, a browser frame around a screenshot or a
  page recording. Add a component for each new kind of slide.
- For a release video, play each shared scene for as long as its section lasts and slow each clip
  to fill it. A scene whose section is missing from `talk-sections.json` should fail the render.

**Websites.** Run from the Remotion project's root, since the scripts use the Chrome that
Remotion downloaded:

```sh
node <skill>/scripts/screenshot.mjs <out.png> <url> <width> <height>
```

A page that animates must be a movie, not a screenshot:

```sh
mkdir -p <frames-dir>
node <skill>/scripts/record_page.mjs <frames-dir> <url> <width> <height> <scrollY> <seconds>
python -I <skill>/scripts/frames_to_movie.py <frames-dir> public/talk/<talk>/<name>.mp4
```

Record a viewport taller than the browser window drawn on the slide and let the slide scroll down
slowly, so nothing the animation shows is cut off at the bottom. A social post's own page often
captures blank; capture its embed page instead.

**Check stills over the footage** before any long render. Render a 1080p preview of the cut once,
then one still per slide at a moment when all of it is on screen:

```sh
python -I <skill>/scripts/render_preview.py <scratch>/keeps.json "<footage>.mov" <scratch>/preview.mp4 <section> …
zsh <skill>/scripts/stills.sh <Composition> <scratch>/preview.mp4 <scratch> <scratch>/sheet.jpg <second> <second> …
```

Nothing covers the face, no line wraps, and text reads over the bright window.

**Pilot.** Before building every slide, render the first sections with their slides at 1080p and
show the user. They judge the slide size and position, the look, and how long slides stay.

**When the cut changes after the slides exist,** move every cue and the subtitle files:

```sh
python -I <skill>/scripts/retime.py <old-keeps> <new-keeps> --slides slides.tsx --srt a.srt b.srt --at <chapter seconds>
```

It rewrites the numbers after `startSeconds`, `endSeconds`, `at` and `struckAt`, and inside
`cues={{ … }}`, so name slide times that way. Copy the new `talk-sections.json` too.

## 4. Render the overlay

At the footage's size, with alpha (`--scale=2` turns a 1920x1080 composition into 4K):

```sh
npx remotion render <Composition> "<footage> (overlay).mov" --codec=prores \
  --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png --scale=2
```

The cut and the overlay must have the same `nb_frames`.

## 5. Subtitles

Transcribe the rendered cut, not the footage:

```sh
ffmpeg -loglevel error -y -i "<footage> (cut).mov" -vn -ac 1 -ar 16000 <scratch>/final.wav
uvx --from mlx-whisper mlx_whisper <scratch>/final.wav --model mlx-community/whisper-large-v3-turbo \
  --language en --word-timestamps True --hallucination-silence-threshold 1 \
  --initial-prompt "<product names>" --output-format json --output-dir <scratch>
python -I <skill>/scripts/srt.py <scratch>/final.json "<footage> (cut).srt" \
  --keeps <scratch>/keeps.json --fixes <scratch>/fixes.json
```

Read every cue. Whisper mishears product names and jargon; put each as a `["misheard", "correct"]`
pair in `fixes.json` and run it again. Spoken symbols need hand fixes across cues: "at scope slash
editor at 0.7.0" is `@scope/editor@0.7.0`, "sharp one two three" is `#123`.

For another language, write one translated cue per cue with the same times, in the presenter's own
voice. Product and tool names stay as they are.

## 6. Merge and music

```sh
ffmpeg -v error -y -i "<footage> (cut).mov" -i "<footage> (overlay).mov" -i <music>.mp3 \
  -filter_complex "[0:v][1:v]overlay=format=auto,format=yuv420p[v];[2:a]atrim=0:<length>,volume=<gain>dB,afade=t=in:d=1,afade=t=out:st=<length - 3>:d=3,aresample=48000[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89:level=false[a]" \
  -map "[v]" -map "[a]" -c:v hevc_videotoolbox -b:v 45M -tag:v hvc1 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -movflags +faststart "<footage> (final).mp4"
```

- **Music under the whole talk:** measure the voice and the track with `-af ebur128` and lower the
  track to about 19 LU under the voice.
- **Music only in the intro:** start it at half volume from the first frame and fade it out over
  about five seconds as the presenter begins to talk.
- Check that the mix's peak stays under 0 dBFS (`-af ebur128=peak=true`).

## 7. Thumbnail

The user picks the frame and the words. Copy `<skill>/scripts/thumbnail.html` and the frame (as
`base.png`) into a scratch folder, edit the two lines and the font, and capture it:

```sh
node <skill>/scripts/screenshot.mjs <dir>/thumbnail.png "file://<dir>/thumbnail.html" 1920 1080 2500
ffmpeg -v error -y -i <dir>/thumbnail.png -vf scale=1920:1080 -q:v 2 "<footage> (thumbnail).jpg"
```

Check numbers in the text against the title before showing it.

## Check before showing the user

- The cut, the overlay and the final file have the same number of frames.
- A sheet of the final video, one frame every 8 to 10 seconds, shows every slide in its place:
  `-vf "fps=1/8,scale=800:-1,tile=4x5"`.
- The project's lint, type check and tests pass.

Report the paths and lengths, the chapter times, which takes were dropped and which ad-libs were
kept, which stumbles and loud joins are still in with their times, which slide texts changed, and
that you have not listened to the audio. The intermediates (`(cut).mov`, `(overlay).mov`) are tens
of GB; say that they can be deleted once the user has approved the final file.
