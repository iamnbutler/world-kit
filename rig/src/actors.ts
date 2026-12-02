import * as THREE from 'three';
import { instance, clip, ownClip, kitIndex, type Remap } from './assets';

// a figure (own:figure_*) plays its own libraries' clips; the KayKit names the behaviours default to map onto them
const FIGURE_CLIP: Record<string, string> = { Idle_A: 'idle', Walking_A: 'walk', Running_A: 'run', Hit_A: 'hurt', Melee_1H_Attack_Chop: 'attack' };
/** a KayKit clip name a scene still asks for, as the figure clip that does the same */
const figureClip = (n: string) => /attack|slash|chop|stab|shoot/i.test(n) ? 'attack' : /spell|cast/i.test(n) ? 'cast' : /block/i.test(n) ? 'block'
  : /death/i.test(n) ? 'dead' : /hit/i.test(n) ? 'hurt' : /sit/i.test(n) ? 'sit' : /cheer|wave|interact|use/i.test(n) ? 'nod' : /run/i.test(n) ? 'run' : /walk/i.test(n) ? 'walk' : /idle/i.test(n) ? 'idle' : n;
import { litMaterial, actorMaterial } from './materials';

export const actorParams = {
  animFps: 12,        // 0 = every frame; else the pose is sampled on this clock (pixel-art cadence)
  facingSteps: 8,     // 0 = free; else facing relative to the camera snaps to N directions
};

export type Behaviour =
  | { type: 'patrol'; path: [number, number][]; speed?: number; clip?: string; wait?: number; waitClip?: string }   // wait: seconds idling (waitClip) at each waypoint
  | { type: 'duel'; target: string; every: number; attack: string; offset?: number }
  | { type: 'idle'; clip?: string; face?: number; every?: number; action?: string; offset?: number };

// when: the time presets the actor shows in (townsfolk); s: scale (children); folk: a townsperson (the roof cutaway ignores them);
// hide: KayKit part meshes to leave off, by the end of their name (e.g. 'Hat', 'Cape', 'Mask', 'Quiver')
export type ActorDesc = { id: string; model: string; at: [number, number]; face?: number; gear?: { r?: string; l?: string }; remap?: Remap; do: Behaviour; when?: string[]; s?: number; folk?: boolean; hide?: string[] };

export class Actor {
  root = new THREE.Group();     // logical transform
  body!: THREE.Object3D;        // visual, snapped
  mixer!: THREE.AnimationMixer;
  actions: Record<string, THREE.AnimationAction> = {};
  facing = 0;                   // logical yaw
  t = 0; accum = 0;
  current = '';
  holds: Record<string, Record<string, string>> = {};   // clip -> {socket: tool piece} (a figure clip's `holds`)
  tools: Record<string, THREE.Object3D> = {};
  private leg = 0; private nextAct = 0; private waitUntil = 0;
  constructor(public d: ActorDesc) {}

  async init() {
    this.body = await instance(this.d.model, this.d.remap);
    this.root.add(this.body);
    if (this.d.hide?.length) this.body.traverse((o) => { if (this.d.hide!.some((h) => o.name.endsWith(`_${h}`))) o.visible = false; });
    this.root.position.set(this.d.at[0], 0, this.d.at[1]);
    if (this.d.s) this.body.scale.multiplyScalar(this.d.s);
    this.facing = THREE.MathUtils.degToRad(this.d.face ?? 0);
    this.mixer = new THREE.AnimationMixer(this.body);
    const names = new Set(['Idle_A', 'Walking_A', 'Hit_A']);
    const b = this.d.do;
    if (b.type === 'duel') names.add(b.attack);
    if (b.type === 'idle') { if (b.clip) names.add(b.clip); if (b.action) names.add(b.action); }
    if (b.type === 'patrol') { if (b.clip) names.add(b.clip); if (b.waitClip) names.add(b.waitClip); }
    const fig = /^own:figure_/.test(this.d.model) ? (await kitIndex()).pieces?.[this.d.model.slice(4)] : null;
    if (fig) {
      const libs: string[] = fig.clips ?? []; const idx = await kitIndex();
      for (const n of names) {
        // the figure's own clip of that name first (wave, sweep ...); a KayKit name maps onto the nearest
        const own = await ownClip(libs, n), fn = own ? n : FIGURE_CLIP[n] ?? figureClip(n), c = own ?? await ownClip(libs, fn);
        const holds = libs.map((l) => idx.pieces?.[l]?.clips?.[fn]?.holds).find(Boolean);
        if (holds) this.holds[n] = holds;
        if (!c) { console.warn(`${this.d.model}: no clip ${fn}`); continue; }
        const loop = libs.map((l) => idx.pieces?.[l]?.clips?.[fn]?.loop).find((x) => x !== undefined) ?? true;
        const a = this.mixer.clipAction(c);
        if (!loop) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; }
        this.actions[n] = a;
      }
    }
    for (const n of fig ? [] : names) {
      const c = await clip(n);
      const a = this.mixer.clipAction(c.clip);
      a.timeScale = c.timeScale;
      if (!c.loop) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; }
      this.actions[n] = a;
    }
    // Gear: hide the kit's built-in props unless asked for, attach weapon models to hand slots.
    const bones: Record<string, THREE.Object3D> = {};
    this.body.traverse((o) => { if ((o as any).isBone) bones[o.name.toLowerCase()] = o; });
    this.body.userData.bones = Object.keys(bones);
    // a clip's tools hang on their sockets, shown while it plays (dressFor)
    for (const h of Object.values(this.holds)) for (const [sock, piece] of Object.entries(h)) {
      if (this.tools[piece] || !bones[sock]) continue;
      const w = await instance('own:' + piece); w.visible = false; w.userData.tool = piece; bones[sock].add(w); this.tools[piece] = w;
    }
    for (const side of ['r', 'l'] as const) {
      const key = this.d.gear?.[side];
      const slot = bones[`handslot${side}`] ?? bones[`handslot.${side}`] ?? bones[`handslot_${side}`];
      if (key && slot) {
        const w = await instance(key, this.d.remap);
        w.children[0].position.set(0, 0, 0); // weapons are authored at their grip
        slot.add(w);
      }
    }
    this.body.traverse((o: any) => { if (o.isMesh && o.material === litMaterial) o.material = actorMaterial; });
    this.play(b.type === 'patrol' ? b.clip ?? 'Walking_A' : b.type === 'idle' && b.clip ? b.clip : 'Idle_A');
    return this;
  }

  play(name: string, fade = 0.12) {
    if (this.current === name && this.actions[name].isRunning()) return;
    const next = this.actions[name];
    if (!next) return;
    next.reset().play();
    const prev = this.actions[this.current];
    if (prev && prev !== next) next.crossFadeFrom(prev, fade, false);
    this.current = name;
    this.dressFor(name);
  }

  /** a clip with `holds` shows its tools and hides the figure's own items on those sockets */
  dressFor(name: string) {
    if (!Object.keys(this.tools).length) return;
    const h = this.holds[name] ?? {}, want = new Set(Object.values(h));
    for (const [piece, w] of Object.entries(this.tools)) w.visible = want.has(piece);
    this.body.traverse((o) => { if (o.userData.figureItem && o.parent) o.visible = !(o.parent.name in h); });
  }

  frozen = false;
  async pose(name: string, frac: number) {
    if (!this.actions[name]) {
      const { clip: getClip } = await import('./assets');
      const c = await getClip(name);
      this.actions[name] = this.mixer.clipAction(c.clip);
    }
    this.mixer.stopAllAction();
    const a = this.actions[name];
    a.reset(); a.setLoop(THREE.LoopRepeat, Infinity); a.play();
    a.time = frac * a.getClip().duration;
    a.setEffectiveWeight(1);
    this.mixer.update(0);
    this.current = name; this.frozen = true; this.dressFor(name);
  }
  attackClip() { const b = this.d.do; return b.type === 'duel' ? b.attack : b.type === 'idle' && b.action ? b.action : 'Melee_1H_Attack_Chop'; }

  update(dt: number, actors: Map<string, Actor>) {
    if (this.frozen) return;
    this.t += dt;
    const b = this.d.do;
    if (b.type === 'patrol') {
      const speed = b.speed ?? 2.4;
      const [tx, tz] = b.path[this.leg];
      const p = this.root.position;
      const dx = tx - p.x, dz = tz - p.z, dist = Math.hypot(dx, dz);
      if (this.t < this.waitUntil) { /* idling at a waypoint */ }
      else if (dist < 0.05) {
        this.leg = (this.leg + 1) % b.path.length;
        if (b.wait) { this.waitUntil = this.t + b.wait; this.play(b.waitClip ?? 'Idle_A', 0.15); }
      } else {
        this.play(b.clip ?? 'Walking_A', 0.15);
        const s = Math.min(dist, speed * dt);
        p.x += (dx / dist) * s; p.z += (dz / dist) * s;
        const want = Math.atan2(dx, dz);
        let dd = want - this.facing; dd = Math.atan2(Math.sin(dd), Math.cos(dd));
        this.facing += dd * Math.min(1, dt * 10);
      }
    } else if (b.type === 'duel') {
      const o = actors.get(b.target);
      if (o) this.facing = Math.atan2(o.root.position.x - this.root.position.x, o.root.position.z - this.root.position.z);
      const phase = (this.t + (b.offset ?? 0)) % b.every;
      if (phase < dt && this.t > 0.2) this.play(b.attack, 0.08);
      const a = this.actions[b.attack];
      if (this.current === b.attack && a && !a.isRunning()) this.play('Idle_A', 0.15);
    } else if (b.type === 'idle') {
      if (b.face !== undefined) this.facing = THREE.MathUtils.degToRad(b.face);
      if (b.action && b.every) {
        const phase = (this.t + (b.offset ?? 0)) % b.every;
        if (phase < dt && this.t > 0.2) this.play(b.action, 0.1);
        const a = this.actions[b.action];
        if (this.current === b.action && a && !a.isRunning()) this.play(b.clip ?? 'Idle_A', 0.2);
      }
    }
    // Animation cadence: accumulate and step the mixer on a fixed clock.
    if (actorParams.animFps > 0) {
      this.accum += dt;
      const step = 1 / actorParams.animFps;
      if (this.accum >= step) { const n = Math.floor(this.accum / step); this.mixer.update(n * step); this.accum -= n * step; }
    } else this.mixer.update(dt);
  }

  /** Apply the logical transform to the visual body: facing quantised relative to the camera, position snapped. */
  present(camYaw: number, snap: (p: THREE.Vector3) => THREE.Vector3) {
    let yaw = this.facing;
    if (actorParams.facingSteps > 0) {
      const step = (Math.PI * 2) / actorParams.facingSteps;
      // camera yaw 0 looks toward −Z, so a body facing +Z (yaw 0) faces the viewer
      yaw = camYaw + Math.round((this.facing - camYaw) / step) * step;
    }
    this.body.rotation.y = yaw;
    const wp = this.root.position.clone();
    const sp = snap(wp.clone());
    this.body.position.copy(sp.sub(wp));
  }
}
