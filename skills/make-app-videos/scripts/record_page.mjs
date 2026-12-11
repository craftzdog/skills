// Records a web page that animates, as numbered JPEGs with the page time of each in times.json.
// usage: node record_page.mjs <out-dir> <url> <width> <height> <scrollY> <seconds> [slow] [waitMs]
//   seconds: how much page time to record
//   slow:    how many times slower the page's clock runs, 10 by default
// A capture takes about 0.25 s, so the page's clock and its CSS animations are slowed down to get
// 30 or more frames for each second of page time. Videos on the page are not slowed.
// Turn the frames into a movie with frames_to_movie.py.
import { writeFile } from 'node:fs/promises'
import path from 'node:path'

import { sleep, withPage } from './chrome.mjs'

const DEFAULT_SLOW = 10
const DEFAULT_WAIT_MS = 5000
const JPEG_QUALITY = 93

const [out, url, width, height, scrollY, seconds, slow = DEFAULT_SLOW, waitMs = DEFAULT_WAIT_MS] =
  process.argv.slice(2)
if (!out || !url || !width || !height || !scrollY || !seconds) {
  console.error(
    'usage: node record_page.mjs <out-dir> <url> <width> <height> <scrollY> <seconds> [slow] [waitMs]'
  )
  process.exit(1)
}
const slowFactor = Number(slow)

const slowClockSource = `(() => {
  const SLOW = ${slowFactor}
  const realNow = performance.now.bind(performance)
  const origin = realNow()
  const dateOrigin = Date.now()
  const scaled = () => (realNow() - origin) / SLOW
  performance.now = () => origin + scaled()
  Date.now = () => dateOrigin + scaled()
  const realTimeout = window.setTimeout
  const realInterval = window.setInterval
  window.setTimeout = (fn, delay = 0, ...args) => realTimeout(fn, delay * SLOW, ...args)
  window.setInterval = (fn, delay = 0, ...args) => realInterval(fn, delay * SLOW, ...args)
  const realRaf = window.requestAnimationFrame
  window.requestAnimationFrame = fn => realRaf(() => fn(performance.now()))
})()`

await withPage({ width: Number(width), height: Number(height) }, async send => {
  await send('Page.addScriptToEvaluateOnNewDocument', { source: slowClockSource })
  await send('Animation.enable')
  await send('Animation.setPlaybackRate', { playbackRate: 1 / slowFactor })
  await send('Page.navigate', { url })
  await sleep(Number(waitMs))
  await send('Runtime.evaluate', { expression: `window.scrollTo(0, ${Number(scrollY)})` })

  const started = performance.now()
  const pageSeconds = []
  while (performance.now() - started < Number(seconds) * slowFactor * 1000) {
    const elapsedMs = performance.now() - started
    const { data } = await send('Page.captureScreenshot', { format: 'jpeg', quality: JPEG_QUALITY })
    const name = `f${String(pageSeconds.length).padStart(5, '0')}.jpg`
    await writeFile(path.join(out, name), Buffer.from(data, 'base64'))
    pageSeconds.push(elapsedMs / slowFactor / 1000)
  }
  await writeFile(path.join(out, 'times.json'), JSON.stringify(pageSeconds))
  const perSecond = (pageSeconds.length / Number(seconds)).toFixed(1)
  console.log(`${pageSeconds.length} frames, ${perSecond} for each second of page time`)
})
