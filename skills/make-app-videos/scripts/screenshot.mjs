// Saves a PNG of a web page at 2x, in dark mode.
// usage: node screenshot.mjs <out.png> <url> <width> <height> [waitMs] [full]
//   waitMs: how long to let the page load, 6000 by default
//   full:   capture the whole page, not only the viewport
import { writeFile } from 'node:fs/promises'

import { sleep, withPage } from './chrome.mjs'

const DEFAULT_WAIT_MS = 6000

const [out, url, width, height, waitMs = DEFAULT_WAIT_MS, fullPage] = process.argv.slice(2)
if (!out || !url || !width || !height) {
  console.error('usage: node screenshot.mjs <out.png> <url> <width> <height> [waitMs] [full]')
  process.exit(1)
}

await withPage({ width: Number(width), height: Number(height) }, async send => {
  await send('Page.navigate', { url })
  await sleep(Number(waitMs))
  const { data } = await send('Page.captureScreenshot', {
    format: 'png',
    captureBeyondViewport: fullPage === 'full'
  })
  await writeFile(out, Buffer.from(data, 'base64'))
  console.log('saved', out)
})
