import * as THREE from 'three';

// Orthographic three-quarter camera. One art pixel = 1/ppu world units on the view
// plane. The focus is snapped to the art-pixel grid in camera space every frame, so
// static geometry lands on the same pixels while the view pans.
export class Rig {
  cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 1, 160);
  focus = new THREE.Vector3();      // logical focus (smooth)
  yaw = 0;                           // radians, current
  yawTarget = 0;                     // for stepped mode
  mode: 'free' | 'step' = 'step';
  step = Math.PI / 4;
  transition = 0.22;                 // seconds for a stepped turn
  elevation = THREE.MathUtils.degToRad(32);
  ppu = 34;                          // art pixels per world unit
  snap = true;
  dist = 70;
  private from = 0; private t = 1;
  right = new THREE.Vector3(); up = new THREE.Vector3(); fwd = new THREE.Vector3();

  setArt(w: number, h: number) {
    const hw = w / 2 / this.ppu, hh = h / 2 / this.ppu;
    Object.assign(this.cam, { left: -hw, right: hw, top: hh, bottom: -hh });
    this.cam.updateProjectionMatrix();
  }

  rotate(dir: number) {
    if (this.mode === 'step') {
      this.from = this.yaw;
      this.yawTarget = Math.round((this.yawTarget + dir * this.step) / this.step) * this.step;
      this.t = 0;
    } else this.yawTarget = this.yaw + dir * this.step;
  }
  setYaw(y: number) { this.yaw = this.yawTarget = this.from = y; this.t = 1; }
  get turning() { return this.mode === 'step' ? this.t < 1 : false; }

  update(dt: number) {
    if (this.mode === 'step' && this.t < 1) {
      this.t = Math.min(1, this.t + dt / this.transition);
      const e = this.t < 0.5 ? 2 * this.t * this.t : 1 - (-2 * this.t + 2) ** 2 / 2;
      this.yaw = this.from + (this.yawTarget - this.from) * e;
    }
    const ce = Math.cos(this.elevation), se = Math.sin(this.elevation);
    // camera looks along fwd; yaw 0 looks toward −Z (north), as a top-down map is drawn
    this.fwd.set(-Math.sin(this.yaw) * ce, -se, -Math.cos(this.yaw) * ce).normalize();
    this.right.set(Math.cos(this.yaw), 0, -Math.sin(this.yaw));
    this.up.crossVectors(this.right, this.fwd).normalize();
    const f = this.focus.clone();
    if (this.snap) this.snapPoint(f);
    this.cam.position.copy(f).addScaledVector(this.fwd, -this.dist);
    this.cam.up.copy(this.up);
    this.cam.lookAt(f);
    this.cam.updateMatrixWorld();
  }

  /** Move p by < 1 art pixel so its projection lands on the art-pixel grid. */
  snapPoint(p: THREE.Vector3) {
    const x = p.dot(this.right), y = p.dot(this.up);
    const sx = Math.round(x * this.ppu) / this.ppu, sy = Math.round(y * this.ppu) / this.ppu;
    p.addScaledVector(this.right, sx - x).addScaledVector(this.up, sy - y);
    return p;
  }
}
