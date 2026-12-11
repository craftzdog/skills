// Generates a narration with Gemini TTS: one MP3 per line of a narration.json (needs ffmpeg), and
// writes each line's measured duration back into the file.
// usage: GEMINI_API_KEY=... node tts.mjs <narration.json> <out-dir> --voice <name> [--style "<prompt>"] [id ...]
//   narration.json: a list of { "id", "text", "caption"?, "duration"? }
//   --voice: a prebuilt Gemini voice. Keep the same voice and style in every video.
//   --style: how the voice should speak, e.g. "calm and friendly, at a natural pace"
//   id ...:  regenerate only these lines. With no ids, every line is regenerated.
// Pass the key through the environment (a secrets manager's `run` command), never from a file in the repo.
import { execFileSync } from 'node:child_process'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { parseArgs } from 'node:util'

export const TTS_MODEL = 'gemini-3.8-flash-tts'
const MAX_RATE_LIMIT_RETRIES = 5
const DEFAULT_RETRY_SECONDS = 30
const MP3_BITRATE = '64k'

const geminiFetch = (apiPath, init = {}) => {
  const apiKey = process.env.GEMINI_API_KEY
  if (!apiKey) {
    throw new Error('GEMINI_API_KEY is not set')
  }
  return fetch(`https://generativelanguage.googleapis.com/v1beta/${apiPath}`, {
    ...init,
    headers: { 'content-type': 'application/json', 'x-goog-api-key': apiKey, ...init.headers }
  })
}

/**
 * Synthesizes `text` with a voice and returns the WAV bytes (24 kHz mono 16-bit).
 *
 * @throws When the API responds with an error or returns no audio
 */
export async function synthesize({ text, voice, style }, attempt = 0) {
  const textContent = style
    ? { type: 'text', text, annotations: [{ type: 'speech_metadata', style }] }
    : { type: 'text', text }
  const response = await geminiFetch('interactions', {
    method: 'POST',
    body: JSON.stringify({
      model: TTS_MODEL,
      input: [{ type: 'user_input', content: [textContent] }],
      response_format: { type: 'audio' },
      generation_config: { speech_config: [{ voice }] }
    })
  })
  const body = await response.json()
  // The free tier allows only a few requests per minute; wait as long as the API asks
  if (response.status === 429 && attempt < MAX_RATE_LIMIT_RETRIES) {
    const retrySeconds = Number(
      /retry in (\d+(?:\.\d+)?)s/i.exec(body.error?.message ?? '')?.[1] ?? DEFAULT_RETRY_SECONDS
    )
    console.log(`rate limited; retrying in ${Math.ceil(retrySeconds) + 1}s`)
    await new Promise(resolve => setTimeout(resolve, (Math.ceil(retrySeconds) + 1) * 1000))
    return synthesize({ text, voice, style }, attempt + 1)
  }
  if (!response.ok) {
    throw new Error(`Gemini TTS failed (${response.status}): ${JSON.stringify(body).slice(0, 800)}`)
  }
  const audio = body.steps
    ?.filter(step => step.type === 'model_output')
    .flatMap(step => step.content ?? [])
    .filter(item => item.type === 'audio')
    .at(-1)?.data
  if (!audio) {
    throw new Error(`No audio in the response: ${JSON.stringify(body).slice(0, 800)}`)
  }
  return Buffer.from(audio, 'base64')
}

/**
 * Length of a WAV in seconds, read from its `fmt ` byte rate and `data` chunk size.
 *
 * @throws When the buffer has no `fmt ` or `data` chunk
 */
export function wavDurationSeconds(wav) {
  let byteRate
  for (let offset = 12; offset + 8 <= wav.length; ) {
    const chunkId = wav.toString('ascii', offset, offset + 4)
    const chunkSize = wav.readUInt32LE(offset + 4)
    if (chunkId === 'fmt ') {
      byteRate = wav.readUInt32LE(offset + 16)
    }
    if (chunkId === 'data' && byteRate) {
      return chunkSize / byteRate
    }
    offset += 8 + chunkSize + (chunkSize % 2)
  }
  throw new Error('Not a WAV with fmt and data chunks')
}

/**
 * Encodes WAV bytes as a mono MP3 file with ffmpeg. Speech at this bitrate is about a sixth of
 * the WAV's size.
 *
 * @throws When ffmpeg is missing or fails
 */
export function writeMp3(wav, file) {
  execFileSync(
    'ffmpeg',
    ['-y', '-loglevel', 'error', '-i', 'pipe:0', '-c:a', 'libmp3lame', '-b:a', MP3_BITRATE, file],
    { input: wav }
  )
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: { voice: { type: 'string' }, style: { type: 'string' } }
  })
  const [narrationFile, outDir, ...onlyIds] = positionals
  if (!narrationFile || !outDir || !values.voice) {
    console.error(
      'usage: node tts.mjs <narration.json> <out-dir> --voice <name> [--style "<prompt>"] [id ...]'
    )
    process.exit(1)
  }
  const lines = JSON.parse(readFileSync(narrationFile, 'utf8'))
  const unknownIds = onlyIds.filter(id => !lines.some(line => line.id === id))
  if (unknownIds.length > 0) {
    throw new Error(`Not in ${narrationFile}: ${unknownIds.join(', ')}`)
  }

  mkdirSync(outDir, { recursive: true })
  const updatedLines = []
  for (const line of lines) {
    if (onlyIds.length > 0 && !onlyIds.includes(line.id)) {
      updatedLines.push(line)
      continue
    }
    const wav = await synthesize({ text: line.text, voice: values.voice, style: values.style })
    const file = path.join(outDir, `${line.id}.mp3`)
    writeMp3(wav, file)
    const duration = Math.round(wavDurationSeconds(wav) * 100) / 100
    updatedLines.push({ ...line, duration })
    console.log('wrote', file, `${duration}s`)
  }
  writeFileSync(narrationFile, `${JSON.stringify(updatedLines, null, 2)}\n`)
}
