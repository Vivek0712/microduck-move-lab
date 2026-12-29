// The stage: two ducks, one obstacle. The duck is the real MicroDuck model by Pollen Robotics (vendor/microduck, CC BY-NC-SA 4.0).
// readDuck and drawDuck are adapted from Quack's model.ts, MIT, Copyright (c) 2026 Cagatay Cali.
import * as T from './vendor/three.module.min.js'
export const LOOK = {
  'low-bar': ['#FF8364', '#F2694A'], sill: ['#37BFB0', '#22A697'], shove: ['#69B1FF', '#4796EC'], motor: ['#B49CFF', '#9A7FF0'],
  sensor: ['#8FD07C', '#74B961'], groove: ['#FF9FD0', '#F284BC'], ramp: ['#C3CDDD', '#A9B6CB'],
}
const V = (x, y, z) => new T.Vector3(x, y, z)
const mat = (color, roughness = .55) => new T.MeshStandardMaterial({ color, roughness })

const FINISH = { ankle_left: 0xffa000, ankle_right: 0xffa000, foot_left: 0xffa000, foot_right: 0xffa000, bottom_head_shell: 0xff8a0a, jaw: 0xff9910, soft_mouth_top: 0xe85f09, jaw_soft: 0xff7b04, noenoeil: 0xffa000, lens: 0x17191a, face_part: 0x535559, m12_lens_holder: 0x292b2b, sole_left: 0x353939, sole_right: 0x353939, bearing_roll: 0x292b2b, trunk_base: 0x46474a, np_f970: 0x36373a, xl330: 0x323539, yaw2roll: 0xd4d2ca, upper_leg_rigidity_plate: 0xbdbbb7, neck_pitch: 0x36383d, leg: 0xd4d4d0, yaw_roll_motion: 0xd3d2ce, speaker: 0x222528 }

export async function readDuck(url) {
  const r = await fetch(url); if (!r.ok) throw Error('Could not load the duck'); const buffer = await r.arrayBuffer(), view = new DataView(buffer); if (view.getUint32(0) !== 0x4d444b31) throw Error('This is not a duck')
  const length = view.getUint32(4, true), model = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, length))), shapes = {}
  for (const [name, m] of Object.entries(model.meshes)) {
    const n = m.vertices, at = 8 + length + m.offset, p = new Uint16Array(buffer, at, n * 3), shade = new Uint8Array(buffer, at + n * 9, n), spot = new Float32Array(n * 3), color = new Float32Array(n * 3), g = new T.BufferGeometry()
    for (let i = 0; i < n * 3; i++) { spot[i] = m.lo[i % 3] + p[i] * m.span[i % 3] / 65535; color[i] = .1 + .9 * (shade[Math.floor(i / 3)] / 255) ** 1.14 }
    g.setAttribute('position', new T.BufferAttribute(spot, 3)); g.setAttribute('normal', new T.BufferAttribute(new Int8Array(buffer, at + n * 6, n * 3), 3, true)); g.setAttribute('color', new T.BufferAttribute(color, 3)); g.setIndex(new T.BufferAttribute(new Uint16Array(buffer, at + n * 10, m.triangles * 3), 1)); shapes[name] = g
  }
  return { ...model, shapes }
}

function drawDuck({ bodies, parts, shapes }, shell) {
  const root = new T.Group(), bones = [], hinges = [], paint = {}, place = (o, { p, q }) => { o.position.fromArray(p); o.quaternion.fromArray(q).normalize() }
  for (const b of bodies) { const a = new T.Group(), h = new T.Group(); place(a, b); a.add(h); (b.parent < 0 ? root : bones[b.parent]).add(a); bones.push(h); if (b.joint >= 0) hinges[b.joint] = h }
  const jaw = new T.Group(); jaw.position.set(-.0013, 0, -.018); hinges[8].add(jaw); hinges[9] = jaw
  for (const part of parts) {
    const n = part.mesh, metal = n.startsWith('seeed_bearing') || n === 'leg', m = new T.Mesh(shapes[n], paint[n] ??= new T.MeshStandardMaterial({ color: metal ? 0xb9bcbe : FINISH[n] ?? shell, vertexColors: true, roughness: n === 'lens' ? .13 : metal ? .35 : .45, metalness: metal ? .25 : 0 }))
    place(m, part); m.castShadow = m.receiveShadow = true; if (n === 'jaw' || n === 'jaw_soft') { m.position.sub(jaw.position); jaw.add(m) } else bones[part.body].add(m)
  }
  const arm = V(0, 0, 0)
  return { root, knee: bones[4], hip: bones[2], head: bones[9], pose(p, turn, a) { root.quaternion.copy(turn); arm.set(0, 0, .12).applyQuaternion(turn); root.position.copy(p).sub(arm); hinges.forEach((h, j) => { if (j === 9) h.rotation.y = -a[j]; else h.rotation.z = a[j] }) } }
}

export class Stage {
  constructor(canvas, duck, { lane = .21, still = false } = {}) {
    Object.assign(this, { canvas, lane, time: 0, speed: 1, playing: true, films: null, zoom: 1, shift: .13, lift: 0, side: 0 })
    this.r = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: still }); this.r.shadowMap.enabled = true; this.r.shadowMap.type = T.PCFSoftShadowMap
    this.scene = new T.Scene(); this.cam = new T.PerspectiveCamera(26, 2, .05, 30); this.cam.up.set(0, 0, 1)
    this.sun = new T.DirectionalLight(0xffffff, 2.7); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.radius = 6; this.sun.shadow.normalBias = .004; Object.assign(this.sun.shadow.camera, { left: -1.3, right: 1.3, top: 1.3, bottom: -1.3, near: .1, far: 6 })
    this.scene.add(this.sun, this.sun.target, new T.HemisphereLight(0xffffff, 0xffe9d6, 2.3))
    this.world = new T.Group(); this.scene.add(this.world)
    this.floor = new T.Mesh(new T.PlaneGeometry(60, 60), new T.ShadowMaterial({ opacity: .2 })); this.floor.receiveShadow = true; this.world.add(this.floor)
    this.lanes = new T.Group(); this.world.add(this.lanes); this.laneMat = new T.MeshBasicMaterial(); this.markMat = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .55 })
    for (const s of [1, -1]) { const l = new T.Mesh(new T.PlaneGeometry(40, .34), this.laneMat); l.position.set(0, s * lane, -.0012); this.lanes.add(l); for (let i = -40; i < 40; i++) { const m = new T.Mesh(new T.PlaneGeometry(i % 5 ? .006 : .014, i % 5 ? .05 : .34), this.markMat); m.position.set(i * .1, s * lane - (i % 5 ? .145 : 0), -.0006); this.lanes.add(m) } }
    this.props = new T.Group(); this.world.add(this.props)
    this.ducks = { walk: drawDuck(duck, 0xfbf7ee), move: drawDuck(duck, 0xffd21f) }; for (const [k, s] of [['walk', 1], ['move', -1]]) { const g = new T.Group(); g.position.y = s * lane; g.add(this.ducks[k].root); this.world.add(g) }
    this.badge = new T.Mesh(new T.SphereGeometry(.013, 24, 16), new T.MeshBasicMaterial({ color: 0xe0234e, depthTest: false, transparent: true })); this.badge.renderOrder = 9; this.badges = [this.badge, this.badge.clone()]
    this.hands = ['walk', 'move'].map((k, i) => { const g = new T.Group(), m = mat(0xffffff, .4), palm = new T.Mesh(new T.SphereGeometry(1, 24, 16), m); palm.scale.set(.024, .012, .027); g.add(palm); for (let n = 0; n < 4; n++) { const f = new T.Mesh(new T.CapsuleGeometry(.0052, .02, 6, 10), m); f.rotation.x = Math.PI / 2; f.position.set(-.017 + n * .0113, 0, .033); g.add(f) } const arm = new T.Mesh(new T.CapsuleGeometry(.012, .09, 6, 14), m); arm.position.y = -.055; g.add(arm); g.traverse(o => o.castShadow = true); g.visible = false; g.userData.y = i ? -lane : lane; this.world.add(g); return g })
    this.a = V(0, 0, 0); this.b = V(0, 0, 0); this.qa = new T.Quaternion(); this.qb = new T.Quaternion(); this.look = null
  }
  set(situation, films) {
    this.situation = situation; this.films = films; this.time = 0; this.look = null
    const [sky, lane] = LOOK[situation]; this.scene.background = new T.Color(sky); this.laneMat.color.set(lane)
    this.props.clear(); this.world.quaternion.identity(); for (const b of this.badges) b.removeFromParent()
    const any = films.move ?? films.walk
    for (const t of any.things ?? []) {
      const [hx, , hz] = t.half, [x, , z] = t.at, wide = this.lane * 2 + .5, box = new T.Mesh(new T.BoxGeometry(hx * 2, wide, hz * 2), mat(situation === 'sill' ? 0xa8643a : 0xffffff)); box.position.set(x, 0, z); box.castShadow = box.receiveShadow = true; this.props.add(box)
      if (situation === 'low-bar') { for (let i = 0; i < 9; i += 2) { const s = new T.Mesh(new T.BoxGeometry(hx * 2.06, wide / 9, hz * 2.06), mat(0x1d2b50)); s.position.set(x, -wide / 2 + (i + .5) * wide / 9, z); s.castShadow = true; this.props.add(s) }
        for (const s of [1, -1]) { const p = new T.Mesh(new T.CylinderGeometry(.009, .009, z + .09, 16), mat(0x1d2b50)); p.rotation.x = Math.PI / 2; p.position.set(x, s * wide / 2, (z + .09) / 2); p.castShadow = true; this.props.add(p); const f = new T.Mesh(new T.CylinderGeometry(.04, .045, .012, 28), mat(0x1d2b50)); f.rotation.x = Math.PI / 2; f.position.set(x, s * wide / 2, .006); this.props.add(f) } }
    }
    if (situation === 'motor') { this.ducks.walk.knee.add(this.badges[0]); this.ducks.move.knee.add(this.badges[1]) }
    if (situation === 'sensor') { this.ducks.walk.hip.add(this.badges[0]); this.ducks.move.hip.add(this.badges[1]) }
    // On the ramp the numbers already lie on the slope, so the floor is tilted to match them.
    const up = any.up ?? [0, 0, 1]; this.floorTilt = new T.Quaternion().setFromUnitVectors(V(0, 0, 1), V(...up)); for (const o of [this.floor, this.lanes, this.props]) o.quaternion.copy(this.floorTilt)
    this.length = Math.max(...Object.values(films).map(f => f.frames.length / f.fps))
  }
  at(k, t) {
    const f = this.films[k]; if (!f) return null
    const x = Math.max(0, Math.min(f.frames.length - 1.001, t * f.fps)), i = Math.floor(x), u = x - i, A = f.frames[i], B = f.frames[i + 1]
    this.a.fromArray(A).lerp(this.b.fromArray(B), u); this.qa.set(A[4], A[5], A[6], A[3]); this.qb.set(B[4], B[5], B[6], B[3]); this.qa.slerp(this.qb, u)
    this.ducks[k].pose(this.a, this.qa, A.slice(7).map((v, j) => v + (B[7 + j] - v) * u)); return this.a.clone()
  }
  size() { const w = this.canvas.clientWidth, h = this.canvas.clientHeight; if (w && (w !== this.w || h !== this.h)) { this.w = w; this.h = h; this.r.setPixelRatio(Math.min(globalThis.devicePixelRatio ?? 1, 2)); this.r.setSize(w, h, false); this.cam.aspect = w / h; w > 900 ? this.cam.setViewOffset(w, h, -w * this.shift, 0, w, h) : this.cam.clearViewOffset(); this.cam.updateProjectionMatrix() } }
  frame(dt) {
    if (!this.films) return; this.size(); if (this.playing) this.time += dt * this.speed; if (this.time > this.length + 1.2) { this.time = 0; this.look = null }
    const p = this.at('walk', this.time), m = this.at('move', this.time), pulse = 1 + .25 * Math.sin(performance.now() / 160); for (const b of this.badges) b.scale.setScalar(pulse)
    const s = this.films.move?.shove; this.hands.forEach((h, i) => { const q = [p, m][i]; if (!s || !q) { h.visible = false; return } const d = this.time - s[0]; h.visible = d > -.45 && d < .5; if (h.visible) { const far = d < 0 ? -d * .55 : d < .1 ? 0 : (d - .1) * .5; if (d < .02) h.userData.x = q.x, h.userData.z = q.z; h.position.set(h.userData.x ?? q.x, h.userData.y + (d < .1 ? q.y : 0) - s[1] * (.075 + far), (h.userData.z ?? q.z) - .005); h.rotation.z = s[1] > 0 ? 0 : Math.PI } })
    const slow = p && m ? Math.min(p.x, m.x) + Math.min(.45, Math.abs(p.x - m.x)) / 2 + Math.max(0, Math.abs(p.x - m.x) - .45) * .5 : (p ?? m).x, narrow = this.cam.aspect < 1.1, gap = p && m ? Math.min(1.2, Math.abs(p.x - m.x)) : 0, z = ((p ?? m).z + (m ?? p).z) / 2 - .12
    const want = V(slow + .04, this.side, .105 + z); this.look ? this.look.lerp(want, 1 - Math.exp(-dt * 4)) : this.look = want
    const dist = (narrow ? 1.85 : 1.2) * (1 + gap * (narrow ? 1.25 : .5)) * this.zoom; this.far = this.far ? this.far + (dist - this.far) * (1 - Math.exp(-dt * 3)) : dist
    this.cam.position.set(this.look.x + this.far * .5, this.look.y - this.far * .78, this.look.z + this.far * .36); this.cam.lookAt(this.look.x, this.look.y, this.look.z + this.lift); this.sun.position.set(this.look.x - .5, -.9, this.look.z + 2.3); this.sun.target.position.copy(this.look)
    this.r.render(this.scene, this.cam)
  }
  tag(k) { const v = new T.Vector3().setFromMatrixPosition(this.ducks[k].head.matrixWorld); v.z += .075; v.project(this.cam); return [(v.x + 1) / 2 * this.w, (1 - v.y) / 2 * this.h] }
}
