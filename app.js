import { Stage, LOOK, readDuck } from './stage.js'
const $ = id => document.getElementById(id), json = async u => { const r = await fetch(u); if (!r.ok) throw Error('Could not load ' + u); return r.json() }
const el = (tag, props = {}, ...kids) => { const e = Object.assign(document.createElement(tag), props); e.append(...kids); return e }
const [situations, recipes, results, info] = await Promise.all(['data/situations.json', 'data/recipes.json', 'data/results.json', 'data/lab.json'].map(json)), hosted = !['127.0.0.1', 'localhost'].includes(location.hostname)
globalThis.moveLab = { stage: null }; let stage = null, now = null, recipe = null, policy = null, last = null, busy = false, token = 0
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
let waiting = null
readDuck('vendor/microduck/duck.bin').then(d => { stage = moveLab.stage = new Stage($('canvas'), d); if (waiting) play(waiting) }).catch(() => { $('canvas').replaceWith(el('p', { className: 'wrap', textContent: 'The 3D view could not load here. The results below still show.' })); $('play').hidden = true })

let before = performance.now(), seen = true; new IntersectionObserver(e => seen = e[0].isIntersecting).observe($('stage'))
function tick(t) {
  const dt = Math.min(.05, (t - before) / 1000); before = t
  if (stage?.films && seen) { stage.frame(dt); const w = stage.w, at = []
    for (const [k, id] of [['walk', 'tagWalk'], ['move', 'tagMove']]) { const e = $(id), on = !!stage.films[k]; e.hidden = !on; if (on) { const [x, y] = stage.tag(k), half = e.offsetWidth / 2; at.push([e, Math.max(8, Math.min(w - half * 2 - 8, x - half)), Math.max(4, y - 34), half * 2]) } }
    if (at.length > 1 && Math.abs(at[0][2] - at[1][2]) < 32 && at[0][1] < at[1][1] + at[1][3] + 4 && at[1][1] < at[0][1] + at[0][3] + 4) at[0][2] = at[1][2] - 34
    for (const [e, x, y] of at) e.style.transform = `translate(${x}px,${y}px)` }
  requestAnimationFrame(tick)
}
requestAnimationFrame(tick)
const say = (text, bad) => { $('say').textContent = text; $('say').className = bad ? 'say bad' : 'say' }
async function api(path, body, raw) {
  const r = await fetch('api/' + path, body === undefined ? {} : { method: 'POST', headers: { 'content-type': raw ? 'application/octet-stream' : 'application/json' }, body: raw ? body : JSON.stringify(body) })
  if (!r.ok) throw Error((await r.json().catch(() => ({}))).error ?? (r.status === 429 ? 'The lab is busy. Try again in a minute.' : 'The lab did not answer. Try again.')); return r
}
// ---- what is being shown
function play(films) { waiting = films; if (stage) { stage.set(now, films); stage.time = calm ? stage.length * .45 : 0; stage.playing = !calm } }
async function pick(s, mine) {
  const t = ++token; now = s; last = null; const d = situations[s], [sky, lane] = LOOK[s]; document.documentElement.style.setProperty('--sky', sky); document.documentElement.style.setProperty('--lane', lane)
  for (const b of $('picks').children) b.setAttribute('aria-pressed', b.dataset.s === s)
  $('title').textContent = d.title; $('text').textContent = d.text; $('passed').textContent = 'To pass: ' + d.passed[0].toLowerCase() + d.passed.slice(1)
  const l = d.level; $('levelBox').hidden = !l; if (l) { $('levelName').textContent = l.name; Object.assign($('level'), { min: l.low * l.times, max: l.high * l.times, step: l.times > 1 ? 1 : .1, value: +(l.value * l.times).toFixed(2) }) }
  if (!mine) { recipe = structuredClone(recipes[s]); policy = null } draw(); known(); say('')
  const f = await json(`data/${s}.json`); if (t !== token) return; play(mine ? { walk: f.walk } : { walk: f.walk, move: f.move })
}
function known() { // the scored result, until someone runs a test
  const r = policy || JSON.stringify(recipe.edits) !== JSON.stringify(recipes[now].edits) ? null : results[now]
  for (const k of ['walk', 'move']) { $(k + 'Cells').replaceChildren(); $(k + 'Num').replaceChildren(...(r ? [String(r[k].passed), el('small', { textContent: ' of 100' })] : [el('small', { textContent: 'not tested yet' })])) }
  $('key').textContent = r ? `From our scored test, baseline policy at its best of four speeds.${now === 'groove' ? ' Nobody asked the baseline policy to nod.' : ''}` : now === 'ramp' ? 'None of our tries has climbed it.' : ''
}
const nice = s => ({ hip_yaw: 'hip turn', hip_roll: 'hip side lean', hip_pitch: 'hip swing', knee: 'knee', ankle: 'ankle', neck_pitch: 'neck', head_pitch: 'head nod', head_yaw: 'head turn', head_roll: 'head tilt', mouth: 'beak' })[s] ?? s.replaceAll('_', ' ')
const joint = j => { const m = j.match(/^(left|right)_(.+)$/); return m ? `${m[1]} ${nice(m[2])}` : nice(j) }, sense = i => { const [a, b] = i.split(':'); return b ? `${{ angle: 'angle', speed: 'speed', last: 'last command' }[a]} of the ${joint(b)}` : a.replaceAll('_', ' ') }
// Mirrored edits on both legs are one row.
function rows() {
  const out = [], used = new Set(); recipe.edits.forEach((e, i) => { if (used.has(i)) return; const m = (e.op === 'pose' || e.op === 'swing') && e.joint.startsWith('left_') ? recipe.edits.findIndex((o, k) => k > i && !used.has(k) && o.op === e.op && o.joint === e.joint.replace('left_', 'right_') && (o.by ?? 0) === (e.by ?? 0) && Math.abs((o.add ?? 0) + (e.add ?? 0)) < 1e-9 && Math.abs((o.around ?? 0) + (e.around ?? 0)) < 1e-9) : -1; if (m >= 0) used.add(m); out.push([i, m]) }); return out
}
function draw() {
  $('moveName').textContent = recipe.name; $('tagMove').textContent = recipe.name; $('speed').value = recipe.command[0]; $('about').textContent = policy ? 'An uploaded policy, tested as it is.' : (recipe.about ?? '') ; $('add').hidden = $('reset').hidden = !!policy; $('down').disabled = $('link').disabled = !!policy
  const list = rows().map(([i, m]) => {
    const e = recipe.edits[i], both = m >= 0, who = e.joint && (both ? { hip_yaw: 'both hips (turn)', hip_roll: 'both hips (side lean)', hip_pitch: 'both hips (swing)', knee: 'both knees', ankle: 'both ankles' }[e.joint.slice(5)] : 'the ' + joint(e.joint))
    const key = e.op === 'pose' || e.op === 'sense' && e.add !== undefined && e.by === undefined ? 'add' : 'by', [low, high] = key === 'add' ? [-1.5, 1.5] : [-3, 3]
    const text = { pose: `Shift ${who}`, swing: `Swing ${who}`, mix: `Let ${who} follow the ${e.from ? joint(e.from) : ''}`, sense: `Feel the ${e.input ? sense(e.input) : ''}` }[e.op], unit = () => key === 'add' ? `${e[key] >= 0 ? '+' : ''}${e[key].toFixed(2)} rad` : `x ${e[key].toFixed(2)}`
    const out = el('output', { textContent: unit() }), slide = el('input', { type: 'range', min: low, max: high, step: .01, value: e[key], ariaLabel: `${text}, amount` })
    slide.oninput = () => { e[key] = +slide.value; if (both) recipe.edits[m][key] = key === 'add' ? -e[key] : e[key]; out.textContent = unit(); changed() }
    return el('div', { className: 'edit' }, el('div', { className: 'what' }, text, el('div', { className: 'sub', textContent: { pose: 'added to every step', swing: 'bigger or smaller movement', mix: 'as if tied together', sense: key === 'add' ? 'shifted by this much' : 'this much stronger' }[e.op] })), out, el('button', { className: 'x', textContent: '\u00d7', ariaLabel: `Remove: ${text}`, onclick: () => { recipe.edits = recipe.edits.filter((_, k) => k !== i && k !== m); draw(); changed() } }), slide)
  })
  $('edits').replaceChildren(...(list.length ? list : policy ? [] : [el('p', { style: 'padding:16px 0', textContent: 'No edits yet: this is the baseline policy. Add one to begin.' })]))
}
function changed() { last = null; if (recipes[now].name === recipe.name && JSON.stringify(recipe.edits) !== JSON.stringify(recipes[now].edits)) { recipe.name = 'Your move'; delete recipe.made_by; $('moveName').textContent = $('tagMove').textContent = recipe.name } known() }
$('add').onclick = () => { if ($('chooser')) return $('chooser').remove()
  const S = (label, list) => { const s = el('select'); s.append(...list.map(([v, t]) => el('option', { value: v, textContent: t }))); return [el('label', {}, label, s), s] }
  const joints = [['both:hip_pitch', 'both hips, swing'], ['both:hip_roll', 'both hips, side lean'], ['both:hip_yaw', 'both hips, turn'], ['both:knee', 'both knees'], ['both:ankle', 'both ankles'], ...info.joints.map(j => [j, joint(j)])], single = joints.filter(j => !j[0].startsWith('both')), inputs = info.inputs.map(i => [i, sense(i)])
  const [a, op] = S('What to do', [['pose', 'Shift a joint'], ['swing', 'Swing a joint more or less'], ['mix', 'Tie one joint to another'], ['sense', 'Change what it feels']]), box = el('div', { id: 'chooser', className: 'controls' }), rest = el('div', { style: 'display:contents' })
  let w, f; const fill = () => { const [b, x] = S('Which', op.value === 'sense' ? inputs : op.value === 'mix' ? single : joints), [c, y] = S('Follows', single); w = x; f = y; rest.replaceChildren(b, ...(op.value === 'mix' ? [c] : [])) }; op.onchange = fill; fill()
  box.append(a, rest, el('button', { className: 'solid', textContent: 'Add', onclick: () => { const o = op.value, v = w.value, legs = v.startsWith('both:') ? ['left_' + v.slice(5), 'right_' + v.slice(5)] : [v]
    recipe.edits.push(...legs.map(j => o === 'pose' ? { op: o, joint: j, add: 0 } : o === 'swing' ? { op: o, joint: j, by: 1.2, around: 0 } : o === 'mix' ? { op: o, joint: j, from: f.value, by: .5 } : { op: o, input: v, by: 1.2 })); box.remove(); draw(); changed() } })); $('add').parentElement.after(box) }
$('reset').onclick = () => pick(now)
// ---- testing
async function run() {
  if (busy) return; const el20 = 20, level = situations[now].level ? +$('level').value / situations[now].level.times : null, here = token
  recipe.command = [+$('speed').value, recipe.command[1] ?? 0, recipe.command[2] ?? 0]; recipe.situation = now; const sent = structuredClone(recipe), sum = { walk: { passed: 0, fell: 0 }, move: { passed: 0, fell: 0 } }, seeds = Array.from({ length: el20 }, () => Math.floor(Math.random() * 2 ** 40))
  busy = true; $('run').disabled = true; last = null; for (const k of ['walk', 'move']) { $(k + 'Cells').replaceChildren(...seeds.map(() => el('i'))); $(k + 'Num').replaceChildren('0', el('small', { textContent: ' of 0' })) }
  $('key').replaceChildren(el('i'), 'passed', el('i', { className: 'f' }), `failed. The baseline policy runs at ${info.best[now]} m/s, its best speed here.`); say('Testing both on the same starts.'); let done = 0, wrong = null, sha
  const one = async i => { const x = await (await api('start', { ...(policy ? { policy, command: sent.command } : { recipe: sent }), situation: now, level, seed: seeds[i], film: i === 0 })).json(); if (here !== token) return; if (x.move.error) throw Error('This policy does not run: ' + x.move.error); done++; sha = x.policy_sha256
    for (const k of ['walk', 'move']) { sum[k].passed += x[k].passed; sum[k].fell += x[k].fell; const c = $(k + 'Cells').children[i]; if (c) c.className = x[k].passed ? 'p' : 'f'; $(k + 'Num').replaceChildren(String(sum[k].passed), el('small', { textContent: ' of ' + done })) } if (i === 0) play({ walk: x.walk, move: x.move }) }
  try { let next = 0; await Promise.all(Array.from({ length: hosted ? 8 : 4 }, async () => { while (next < el20 && !wrong && here === token) { const i = next++; try { await one(i) } catch (e) { try { if (/busy|did not answer|fetch/i.test(e.message)) { await new Promise(r => setTimeout(r, 1500 + Math.random() * 1500)); await one(i) } else throw e } catch (e) { wrong ??= e } } } })); if (wrong) throw wrong
    if (here === token) { last = { recipe: JSON.stringify(sent), result: { situation: now, level, n: el20, seeds, ...sum } }; say(`Done. Scroll up to watch the first of these starts.`) } }
  catch (e) { say(e.message === 'Failed to fetch' ? 'The lab did not answer. Try again.' : e.message, true) } finally { busy = false; $('run').disabled = false }
}
$('run').onclick = run; $('play').onclick = () => { if (stage) { stage.time = 0; stage.playing = true; stage.look = null } }
// ---- sharing
const pack = o => btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(o)))).replaceAll('+', '-').replaceAll('/', '_').replaceAll('=', ''), unpack = s => JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(s.replaceAll('-', '+').replaceAll('_', '/')), c => c.charCodeAt(0))))
const copy = async (t, ok) => { try { await navigator.clipboard.writeText(t); say(ok) } catch { say('This browser did not allow copying.', true) } }
async function load(r, note, key = null) { const s = Object.hasOwn(situations, r.situation) ? r.situation : now ?? 'low-bar'; policy = key; recipe = structuredClone(r); recipe.edits ??= []; await pick(s, true); say(note); $('lab').scrollIntoView() }
async function take(f) { if (f) return say('Loading a file needs the lab on your own computer.', true); if (!f) return; try { const a = await (await api('upload', await f.arrayBuffer(), true)).json(); if (a.recipe) await load(a.recipe, a.rebuilt_same === false ? 'Loaded the edits. The policy.onnx in this pack is not what they make, so it was left out.' : `Loaded ${a.recipe.name}. Now test it.`); else await load({ format: 'duck-move-recipe/1', name: f.name.slice(0, 40), base: 'microduck-walk v7', situation: now, command: [.2, 0, 0], edits: [] }, 'Policy loaded. Now test it.', a.policy) } catch (e) { say(e.message, true) } }
$('link').onclick = () => { recipe.command[0] = +$('speed').value; recipe.situation = now; const { made_by, ...r } = recipe; copy(location.origin + location.pathname + '#move=' + pack(r), 'Link copied. It opens this move, with every edit.') }
$('down').onclick = async () => { try { recipe.command[0] = +$('speed').value; recipe.situation = now; const r = await api('pack', { recipe, result: last?.recipe === JSON.stringify(recipe) ? last.result : null }), a = el('a', { href: URL.createObjectURL(await r.blob()), download: r.headers.get('content-disposition')?.match(/"(.+)"/)?.[1] ?? 'move.zip' }); a.click(); say('Pack saved to your downloads.') } catch (e) { say(e.message, true) } }
$('up').onclick = () => $('file').click(); $('file').onchange = async e => { await take(e.target.files[0]); e.target.value = '' }
$('prompt').onclick = async e => { try { await copy(await (await api('prompt/' + now)).text(), ''); const b = e.target, t = b.textContent; b.textContent = 'Copied'; setTimeout(() => b.textContent = t, 1800) } catch (x) { say(x.message, true) } }
let depth = 0; addEventListener('dragenter', e => { e.preventDefault(); depth++; document.body.classList.add('over') }); addEventListener('dragleave', () => { if (!--depth) document.body.classList.remove('over') }); addEventListener('dragover', e => e.preventDefault()); addEventListener('drop', e => { e.preventDefault(); depth = 0; document.body.classList.remove('over'); take(e.dataTransfer.files[0]) })
// ---- first look
for (const [s, d] of Object.entries(situations)) { const b = el('button', { onclick: () => { history.replaceState(null, '', '#' + s); pick(s) } }, d.title, el('small', { textContent: recipes[s].edits.length ? recipes[s].name : 'Unsolved' })); b.dataset.s = s; $('picks').append(b) }
const bar = (r, c) => { const d = el('td', { className: 'n' }); d.append(el('span', { className: 'bar ' + c, style: `width:${r.passed * 1.5}px` }), r.passed + ' of ' + r.n); return d }
$('table').append(...Object.entries(situations).map(([s, d]) => { const r = results[s], t = el('tr', {}, el('td', {}, el('b', { textContent: d.title }), el('br'), r ? recipes[s].name : 'No move yet')); r ? t.append(bar(r.move, ''), bar(r.walk, 'w')) : t.append(el('td', { className: 'n', textContent: '0 of 31 edits worked', colSpan: 2 })); return t }))
$('grid').innerHTML = Array.from({ length: 20 }, (_, i) => { const x = 33 + i % 5 * 42, y = 18 + Math.floor(i / 5) * 35; return [7, 13].includes(i) ? `<rect x="${x + 1.5}" y="${y + 1.5}" width="25" height="25" rx="7" fill="none" stroke="#C2213F" stroke-width="4"/>` : `<rect x="${x}" y="${y}" width="28" height="28" rx="8" fill="#0C7F68"/>` }).join('')
async function hash() { const h = location.hash.slice(1); if (h.startsWith('move=')) try { const r = unpack(h.slice(5)); if (r?.format !== 'duck-move-recipe/1' || !Array.isArray(r.edits) || !Array.isArray(r.command) || !r.edits.every(e => typeof e === 'object' && e) || r.edits.length > 60 || typeof r.name !== 'string' || r.name.length > 40 || String(r.about ?? '').length > 400) throw 0; return await load(r, `Loaded ${String(r.name).slice(0, 40)} from the link.`) } catch { await pick('low-bar'); return say('That link does not hold a move.', true) } if (Object.hasOwn(situations, h)) return pick(h); if (!now) return pick('low-bar') }
addEventListener('hashchange', () => { if (!$(location.hash.slice(1))) hash() }); hash()
