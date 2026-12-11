// Drives the headless Chrome that Remotion installs, through the DevTools protocol.
// Chrome's own --screenshot flag hangs here, so pages are captured this way.
// Run from the root of the Remotion project, or set CHROME_PATH to another Chrome binary.
import { spawn } from 'node:child_process'
import { existsSync, mkdtempSync, readdirSync, statSync } from 'node:fs'
import { tmpdir } from 'node:os'
import path from 'node:path'

const REMOTION_CHROME_DIR = 'node_modules/.remotion/chrome-headless-shell'
const DEBUGGING_PORT = 9333
const DEVICE_SCALE_FACTOR = 2
const CONNECT_ATTEMPTS = 50
const CONNECT_INTERVAL_MS = 200

/**
 * The Chrome binary to drive: `CHROME_PATH`, or the headless shell Remotion downloaded into the
 * project in the current directory.
 *
 * @throws When neither is there
 */
function chromePath() {
  if (process.env.CHROME_PATH) {
    return process.env.CHROME_PATH
  }
  const root = path.resolve(REMOTION_CHROME_DIR)
  const binary = existsSync(root)
    ? readdirSync(root, { recursive: true })
        .map(entry => path.join(root, entry))
        .find(entry => path.basename(entry) === 'chrome-headless-shell' && statSync(entry).isFile())
    : undefined
  if (binary) {
    return binary
  }
  throw new Error(
    `No Chrome in ${REMOTION_CHROME_DIR}. Run a Remotion render once from the project root, or set CHROME_PATH`
  )
}

/** Resolves after the given milliseconds. */
export const sleep = milliseconds => new Promise(resolve => setTimeout(resolve, milliseconds))

async function findPage() {
  for (let attempt = 0; attempt < CONNECT_ATTEMPTS; attempt++) {
    try {
      const targets = await (await fetch(`http://127.0.0.1:${DEBUGGING_PORT}/json`)).json()
      const page = targets.find(target => target.type === 'page')
      if (page) {
        return page
      }
    } catch {
      // the debugging port is not open yet
    }
    await sleep(CONNECT_INTERVAL_MS)
  }
  throw new Error('Chrome did not open its debugging port')
}

/**
 * Opens a blank page of the given size, at 2x and in dark mode, runs `task` with a function that
 * sends DevTools protocol commands to it, then closes Chrome.
 *
 * @param viewport - `{ width, height }` in CSS pixels
 * @param task - Receives `send(method, params)`, which resolves with the command's result
 */
export async function withPage({ width, height }, task) {
  const profile = mkdtempSync(path.join(tmpdir(), 'talk-chrome-'))
  const browser = spawn(
    chromePath(),
    [
      '--headless',
      '--no-sandbox',
      '--disable-gpu',
      '--single-process',
      '--no-zygote',
      '--hide-scrollbars',
      `--user-data-dir=${profile}`,
      `--remote-debugging-port=${DEBUGGING_PORT}`,
      'about:blank'
    ],
    { stdio: 'ignore' }
  )
  try {
    const socket = new WebSocket((await findPage()).webSocketDebuggerUrl)
    await new Promise(resolve => socket.addEventListener('open', resolve, { once: true }))
    let lastId = 0
    const pending = new Map()
    socket.addEventListener('message', event => {
      const message = JSON.parse(event.data)
      pending.get(message.id)?.(message)
      pending.delete(message.id)
    })
    const send = (method, params = {}) =>
      new Promise((resolve, reject) => {
        const id = ++lastId
        pending.set(id, message =>
          message.error ? reject(new Error(message.error.message)) : resolve(message.result)
        )
        socket.send(JSON.stringify({ id, method, params }))
      })

    await send('Emulation.setDeviceMetricsOverride', {
      width,
      height,
      deviceScaleFactor: DEVICE_SCALE_FACTOR,
      mobile: false
    })
    await send('Emulation.setEmulatedMedia', {
      features: [{ name: 'prefers-color-scheme', value: 'dark' }]
    })
    await task(send)
  } finally {
    browser.kill()
  }
}
