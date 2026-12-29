// The stage: two ducks, one obstacle. The duck is our own drawing on the MicroDuck's joints (skeleton.json).
import * as T from './vendor/three.module.min.js'
const HOME = [0, -.0873, -.4579, -.0049, .4530, .3491, .3491, 0, 0, 0, 0, .0873, .4579, .0049, -.4530]
export const LOOK = {
  'low-bar': ['#FF8364', '#F2694A'], sill: ['#37BFB0', '#22A697'], shove: ['#69B1FF', '#4796EC'], motor: ['#B49CFF', '#9A7FF0'],
  sensor: ['#8FD07C', '#74B961'], groove: ['#FF9FD0', '#F284BC'], ramp: ['#C3CDDD', '#A9B6CB'],
}
const V = (x, y, z) => new T.Vector3(x, y, z)
const mat = (color, roughness = .55) => new T.MeshStandardMaterial({ color, roughness })

function drawDuck(bodies, plain) {
  const skin = mat(plain ? 0xf4f1ea : 0xffd02e), wing = mat(plain ? 0xdedad0 : 0xf5b400), orange = mat(plain ? 0xc9a48c : 0xff7a1a), dark = mat(0x26304a, .4), white = mat(0xffffff, .2)
  const root = new T.Group(), bones = [], hinges = [], fixed = []
  for (const b of bodies) {
    const a = new T.Group(), h = new T.Group(); a.position.fromArray(b.at); a.quaternion.set(b.turn[1], b.turn[2], b.turn[3], b.turn[0]).normalize(); a.add(h); bones.push(h)
    if (b.parent < 0) { a.position.set(0, 0, .12); a.quaternion.identity(); root.add(a) } else bones[b.parent].add(a)
    if (b.joint !== undefined) hinges[b.joint] = h
  }
  const angles = a => hinges.forEach((h, j) => { h.rotation.z = a[j] })
  angles(HOME); root.updateMatrixWorld(true)
  const at = (i, y) => { const p = new T.Vector3().setFromMatrixPosition(bones[i].matrixWorld); if (y !== undefined) p.y = y; return p }
  const put = (i, mesh) => { mesh.castShadow = true; root.add(mesh); mesh.updateMatrixWorld(true); bones[i].attach(mesh); fixed.push(mesh); return mesh }
  const egg = (i, m, p, sx, sy, sz, tip = 0) => { const e = new T.Mesh(new T.SphereGeometry(1, 36, 24), m); e.scale.set(sx, sy, sz); e.position.copy(p); e.rotation.y = tip; return put(i, e) }
  const limb = (i, m, a, b, r) => { const d = b.clone().sub(a), c = new T.Mesh(new T.CapsuleGeometry(r, d.length(), 8, 18), m); c.position.copy(a).addScaledVector(d, .5); c.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return put(i, c) }
  // body, tail, wings
  egg(0, skin, V(-.006, 0, .122), .047, .038, .043, -.12); egg(0, wing, V(-.047, 0, .137), .02, .016, .011, .7)
  for (const s of [1, -1]) egg(0, wing, V(-.01, s * .035, .128), .027, .008, .019, -.3)
  // legs
  for (const [s, u, k, f] of [[1, 3, 4, 5], [-1, 13, 14, 15]]) {
    const hip = at(u, s * .047), knee = at(k, s * .049), ankle = at(f, s * .043)
    egg(u, wing, hip, .021, .015, .022); limb(u, skin, hip, knee, .0115); egg(k, dark, knee, .0125, .0125, .0125); limb(k, orange, knee, ankle, .0075); egg(f, dark, ankle, .0095, .0095, .0095)
    const w = new T.Shape(); w.moveTo(-.02, -.007); w.quadraticCurveTo(-.026, 0, -.02, .007); w.lineTo(.03, .021); w.quadraticCurveTo(.032, .012, .041, .0115); w.quadraticCurveTo(.036, .004, .046, 0); w.quadraticCurveTo(.036, -.004, .041, -.0115); w.quadraticCurveTo(.032, -.012, .03, -.021)
    const foot = new T.Mesh(new T.ExtrudeGeometry(w, { depth: .004, bevelEnabled: true, bevelSize: .0015, bevelThickness: .0015, bevelSegments: 3, curveSegments: 10 }), orange); foot.position.set(-.006, s * .043, .0035); put(f, foot); limb(f, orange, ankle, V(-.004, s * .043, .009), .0065)
  }
  // neck and head
  limb(6, skin, V(.006, 0, .145), at(7, 0), .0135); limb(7, dark, at(7, 0).add(V(0, -.012, 0)), at(7, 0).add(V(0, .012, 0)), .009); limb(8, skin, at(7, 0), V(.008, 0, .236), .0125)
  egg(9, skin, V(-.002, 0, .249), .043, .042, .031)
  egg(9, orange, V(.05, 0, .243), .029, .025, .0075, .08); egg(10, orange, V(.046, 0, .232), .025, .021, .0055, .05)
  for (const s of [1, -1]) { egg(9, dark, V(.027, s * .0265, .261), .0085, .008, .0095); egg(9, white, V(.0325, s * .0305, .2645), .0028, .0028, .0028) }
  if (!plain) for (const [y, a] of [[-.006, .5], [.001, .1], [.007, -.3]]) { const t = egg(9, wing, V(-.012 + a * .006, y, .283), .004, .003, .011, -.5 + a * .3) }
  const q = new T.Quaternion(), arm = V(0, 0, 0)
  return { root, skin, knee: bones[4], hip: bones[2], head: bones[9], pose(p, turn, a) { root.quaternion.copy(turn); arm.set(0, 0, .12).applyQuaternion(turn); root.position.copy(p).sub(arm); angles(a) } }
}

export class Stage {
  constructor(canvas, bodies, { lane = .21, still = false } = {}) {
    Object.assign(this, { canvas, lane, time: 0, speed: 1, playing: true, films: null, zoom: 1, shift: .13, lift: 0 })
    this.r = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: still }); this.r.shadowMap.enabled = true; this.r.shadowMap.type = T.PCFSoftShadowMap
    this.scene = new T.Scene(); this.cam = new T.PerspectiveCamera(26, 2, .05, 30); this.cam.up.set(0, 0, 1)
    this.sun = new T.DirectionalLight(0xffffff, 2.7); this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048); this.sun.shadow.radius = 6; Object.assign(this.sun.shadow.camera, { left: -1.3, right: 1.3, top: 1.3, bottom: -1.3, near: .1, far: 6 })
    this.scene.add(this.sun, this.sun.target, new T.HemisphereLight(0xffffff, 0xffe9d6, 1.7))
    this.world = new T.Group(); this.scene.add(this.world)
    this.floor = new T.Mesh(new T.PlaneGeometry(60, 60), new T.ShadowMaterial({ opacity: .2 })); this.floor.receiveShadow = true; this.world.add(this.floor)
    this.lanes = new T.Group(); this.world.add(this.lanes); this.laneMat = new T.MeshBasicMaterial(); this.markMat = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .55 })
    for (const s of [1, -1]) { const l = new T.Mesh(new T.PlaneGeometry(40, .34), this.laneMat); l.position.set(0, s * lane, -.0012); this.lanes.add(l); for (let i = -40; i < 40; i++) { const m = new T.Mesh(new T.PlaneGeometry(i % 5 ? .006 : .014, i % 5 ? .05 : .34), this.markMat); m.position.set(i * .1, s * lane - (i % 5 ? .145 : 0), -.0006); this.lanes.add(m) } }
    this.props = new T.Group(); this.world.add(this.props)
    this.ducks = { walk: drawDuck(bodies, true), move: drawDuck(bodies, false) }; for (const [k, s] of [['walk', 1], ['move', -1]]) { const g = new T.Group(); g.position.y = s * lane; g.add(this.ducks[k].root); this.world.add(g) }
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
    const want = V(slow + .04, 0, .105 + z); this.look ? this.look.lerp(want, 1 - Math.exp(-dt * 4)) : this.look = want
    const dist = (narrow ? 1.85 : 1.2) * (1 + gap * (narrow ? .75 : .35)) * this.zoom; this.far = this.far ? this.far + (dist - this.far) * (1 - Math.exp(-dt * 3)) : dist
    this.cam.position.set(this.look.x + this.far * .5, -this.far * .78, this.look.z + this.far * .36); this.cam.lookAt(this.look.x, this.look.y, this.look.z + this.lift); this.sun.position.set(this.look.x - .5, -.9, this.look.z + 2.3); this.sun.target.position.copy(this.look)
    this.r.render(this.scene, this.cam)
  }
  tag(k) { const v = new T.Vector3().setFromMatrixPosition(this.ducks[k].head.matrixWorld); v.z += .075; v.project(this.cam); return [(v.x + 1) / 2 * this.w, (1 - v.y) / 2 * this.h] }
}
