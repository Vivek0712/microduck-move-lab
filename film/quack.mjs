// Films the moves in Quack's own dashboard.   node film/quack.mjs [http://127.0.0.1:8096]      first start lab/quack.py and add the four moves in Teach
import { mkdir, rm, writeFile } from 'node:fs/promises'; import path from 'node:path'; import { spawnSync } from 'node:child_process'
const { chromium } = await import(process.env.PLAYWRIGHT ?? 'playwright'), out = path.join(import.meta.dirname, 'build', 'quack'), url = process.argv[2] ?? 'http://127.0.0.1:8096', FPS = 30, SECONDS = 6
await rm(out, { recursive: true, force: true }); await mkdir(out, { recursive: true })
const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=metal', '--enable-gpu'] }), p = await b.newPage({ viewport: { width: 1120, height: 800 }, deviceScaleFactor: 1.5 }); p.on('pageerror', e => { console.error(e.message); process.exitCode = 1 })
await p.goto(url); await p.waitForTimeout(3000); await p.getByRole('button', { name: 'Teach', exact: true }).first().click(); await p.waitForTimeout(1200)
const c = await p.context().newCDPSession(p); let shots = []; c.on('Page.screencastFrame', f => { shots.push([f.metadata.timestamp, f.data]); c.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}) })
for (const name of ['Limbo walk', 'High step', 'Wide walk', 'Groove walk']) {
  const key = name.split(' ')[0].toLowerCase(), x = p.getByRole('button', { name: new RegExp('^' + name) }).first(); shots = []; await c.send('Page.startScreencast', { format: 'jpeg', quality: 92, everyNthFrame: 1 }); await p.waitForTimeout(400); await x.click(); await p.mouse.move(300, 700); await p.waitForTimeout(SECONDS * 1000 + 300); await c.send('Page.stopScreencast')
  const t0 = shots[0][0]; for (let n = 0; n < SECONDS * FPS; n++) { const s = shots.findLast(s => s[0] - t0 <= n / FPS + 1e-3) ?? shots[0]; await writeFile(path.join(out, `${key}-${String(n).padStart(3, '0')}.jpg`), Buffer.from(s[1], 'base64')) }
  console.log(name, shots.length, 'frames seen in', (shots.at(-1)[0] - t0).toFixed(1), 's'); await p.waitForTimeout(4200)
}
await b.close()
