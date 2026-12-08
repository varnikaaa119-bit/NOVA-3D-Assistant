/* ═══════════════════════════════════════════════════════
   NOVA — 3D energy orb
   · custom GLSL noise-displaced sphere + fresnel glow
   · orbiting particle field & energy beam
   · drag to orbit, click to poke (squash & stretch + ripple)
   · reacts to state: idle | listening | thinking | speaking
   States are broadcast from app.js via window events:
     window.dispatchEvent(new CustomEvent("nova:state", {detail:{state:"thinking"}}))
   ═══════════════════════════════════════════════════════ */
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";

const canvas = document.getElementById("orb-canvas");

/* ── Renderer / scene / camera ─────────────────────────── */
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x05060f, 0.028);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);

/* ── Palette per state ─────────────────────────────────── */
const PALETTES = {
  idle:       { a: 0x0e7490, b: 0x818cf8, beam: 0x22d3ee, intensity: 0.0 },
  listening:  { a: 0xdb2777, b: 0xf0abfc, beam: 0xf472b6, intensity: 0.25 },
  thinking:   { a: 0xb45309, b: 0xfde68a, beam: 0xfbbf24, intensity: 1.0 },
  speaking:   { a: 0x0d9488, b: 0x67e8f9, beam: 0x2dd4bf, intensity: 0.55 },
};
let target = { ...PALETTES.idle };
let current = { a: new THREE.Color(PALETTES.idle.a), b: new THREE.Color(PALETTES.idle.b),
                beam: new THREE.Color(PALETTES.idle.beam), intensity: 0 };

window.addEventListener("nova:state", (e) => {
  const p = PALETTES[e.detail.state] || PALETTES.idle;
  target = { ...p };
  document.getElementById("status-pulse").className =
    "status-pulse" + (e.detail.state !== "idle" ? " " + e.detail.state : "");
});

/* ── GLSL noise (compact simplex) ──────────────────────── */
const NOISE_GLSL = `
vec3 mod289(vec3 x){return x - floor(x*(1.0/289.0))*289.0;}
vec4 mod289(vec4 x){return x - floor(x*(1.0/289.0))*289.0;}
vec4 permute(vec4 x){return mod289(((x*34.0)+1.0)*x);}
vec4 taylorInvSqrt(vec4 r){return 1.79284291400159 - 0.85373472095314*r;}
float snoise(vec3 v){
  const vec2 C = vec2(1.0/6.0, 1.0/3.0);
  const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
  vec3 i  = floor(v + dot(v, C.yyy));
  vec3 x0 = v - i + dot(i, C.xxx);
  vec3 g = step(x0.yzx, x0.xyz);
  vec3 l = 1.0 - g;
  vec3 i1 = min(g.xyz, l.zxy);
  vec3 i2 = max(g.xyz, l.zxy);
  vec3 x1 = x0 - i1 + C.xxx;
  vec3 x2 = x0 - i2 + C.yyy;
  vec3 x3 = x0 - D.yyy;
  i = mod289(i);
  vec4 p = permute(permute(permute(i.z + vec4(0.0,i1.z,i2.z,1.0)) + i.y + vec4(0.0,i1.y,i2.y,1.0)) + i.x + vec4(0.0,i1.x,i2.x,1.0));
  float n_ = 0.142857142857;
  vec3 ns = n_ * D.wyz - D.xzx;
  vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
  vec4 x_ = floor(j * ns.z);
  vec4 y_ = floor(j - 7.0 * x_);
  vec4 x = x_ * ns.x + ns.yyyy;
  vec4 y = y_ * ns.x + ns.yyyy;
  vec4 h = 1.0 - abs(x) - abs(y);
  vec4 b0 = vec4(x.xy, y.xy);
  vec4 b1 = vec4(x.zw, y.zw);
  vec4 s0 = floor(b0)*2.0 + 1.0;
  vec4 s1 = floor(b1)*2.0 + 1.0;
  vec4 sh = -step(h, vec4(0.0));
  vec4 a0 = b0.xzyw + s0.xzyw*sh.xxyy;
  vec4 a1 = b1.xzyw + s1.xzyw*sh.zzww;
  vec3 p0 = vec3(a0.xy, h.x);
  vec3 p1 = vec3(a0.zw, h.y);
  vec3 p2 = vec3(a1.xy, h.z);
  vec3 p3 = vec3(a1.zw, h.w);
  vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2,p2), dot(p3,p3)));
  p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
  vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
  m = m * m;
  return 42.0 * dot(m*m, vec4(dot(p0,x0), dot(p1,x1), dot(p2,x2), dot(p3,x3)));
}`;

/* ── The orb ───────────────────────────────────────────── */
const orbUniforms = {
  uTime:      { value: 0 },
  uIntensity: { value: 0 },
  uColorA:    { value: new THREE.Color(PALETTES.idle.a) },
  uColorB:    { value: new THREE.Color(PALETTES.idle.b) },
};

const orbMaterial = new THREE.ShaderMaterial({
  uniforms: orbUniforms,
  vertexShader: NOISE_GLSL + `
    uniform float uTime;
    uniform float uIntensity;
    varying vec3 vNormal;
    varying vec3 vPos;
    varying float vNoise;
    void main() {
      float n = snoise(normal * 2.2 + uTime * 0.35);
      vNoise = n;
      vec3 p = position + normal * n * (0.10 + uIntensity * 0.22);
      vNormal = normalize(normalMatrix * normal);
      vec4 mv = modelViewMatrix * vec4(p, 1.0);
      vPos = mv.xyz;
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    uniform vec3 uColorA;
    uniform vec3 uColorB;
    uniform float uIntensity;
    varying vec3 vNormal;
    varying vec3 vPos;
    varying float vNoise;
    void main() {
      vec3 viewDir = normalize(-vPos);
      float fres = pow(1.0 - abs(dot(viewDir, normalize(vNormal))), 2.2);
      vec3 col = mix(uColorA, uColorB, vNoise * 0.5 + 0.5);
      col += fres * uColorB * (1.1 + uIntensity * 1.4);
      col += uColorB * uIntensity * 0.12;
      gl_FragColor = vec4(col, 1.0);
    }`,
});

const orb = new THREE.Mesh(new THREE.IcosahedronGeometry(1.15, 96), orbMaterial);
scene.add(orb);

/* inner core glow sprite */
const coreGlow = new THREE.Mesh(
  new THREE.SphereGeometry(1.5, 32, 32),
  new THREE.MeshBasicMaterial({ color: PALETTES.idle.b, transparent: true, opacity: 0.10 })
);
scene.add(coreGlow);

/* ── Particle field ────────────────────────────────────── */
const P_COUNT = 900;
const pGeo = new THREE.BufferGeometry();
const pPos = new Float32Array(P_COUNT * 3);
const pSeed = new Float32Array(P_COUNT);
for (let i = 0; i < P_COUNT; i++) {
  const r = 1.9 + Math.random() * 2.6;
  const theta = Math.random() * Math.PI * 2;
  const phi = Math.acos(2 * Math.random() - 1);
  pPos[i * 3]     = r * Math.sin(phi) * Math.cos(theta);
  pPos[i * 3 + 1] = r * Math.cos(phi) * 0.8;
  pPos[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);
  pSeed[i] = Math.random();
}
pGeo.setAttribute("position", new THREE.BufferAttribute(pPos, 3));
pGeo.setAttribute("aSeed", new THREE.BufferAttribute(pSeed, 1));

const pUniforms = {
  uTime:      { value: 0 },
  uIntensity: { value: 0 },
  uColor:     { value: new THREE.Color(PALETTES.idle.beam) },
};
const particles = new THREE.Points(pGeo, new THREE.ShaderMaterial({
  uniforms: pUniforms,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  vertexShader: `
    uniform float uTime;
    uniform float uIntensity;
    attribute float aSeed;
    varying float vSeed;
    void main() {
      vSeed = aSeed;
      vec3 p = position;
      float t = uTime * (0.15 + aSeed * 0.25);
      float c = cos(t), s = sin(t);
      p.xz = mat2(c, -s, s, c) * p.xz;
      // while thinking, particles spiral upward like rising sparks
      p.y += uIntensity * mod(uTime * (0.4 + aSeed) + aSeed * 6.28, 3.0) * 0.9;
      vec4 mv = modelViewMatrix * vec4(p, 1.0);
      gl_PointSize = (2.2 + aSeed * 2.8 + uIntensity * 2.0) * (6.0 / -mv.z);
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    uniform vec3 uColor;
    uniform float uIntensity;
    varying float vSeed;
    void main() {
      float d = length(gl_PointCoord - 0.5);
      float alpha = smoothstep(0.5, 0.0, d) * (0.35 + vSeed * 0.4 + uIntensity * 0.4);
      gl_FragColor = vec4(uColor, alpha);
    }`,
}));
scene.add(particles);

/* ── Energy beam (thinking) ────────────────────────────── */
const beam = new THREE.Mesh(
  new THREE.CylinderGeometry(0.55, 1.15, 5.5, 48, 1, true),
  new THREE.MeshBasicMaterial({
    color: PALETTES.idle.beam, transparent: true, opacity: 0,
    side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false,
  })
);
beam.position.y = -3.4;
scene.add(beam);

/* ── Poke ripple rings ─────────────────────────────────── */
const ripples = [];
function spawnRipple() {
  const ring = new THREE.Mesh(
    new THREE.RingGeometry(0.96, 1.0, 64),
    new THREE.MeshBasicMaterial({
      color: orbUniforms.uColorB.value, transparent: true, opacity: 0.9,
      side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false,
    })
  );
  ring.lookAt(camera.position);
  scene.add(ring);
  ripples.push({ mesh: ring, life: 0 });
}

/* ── Interaction: drag to orbit, click to poke ─────────── */
const spherical = { radius: 6.2, theta: 0.35, phi: 1.18 };
const velocity = { theta: 0, phi: 0 };
let dragging = false, moved = 0, px = 0, py = 0;
const raycaster = new THREE.Raycaster();
const pointer = new THREE.Vector2();

canvas.addEventListener("pointerdown", (e) => {
  dragging = true; moved = 0; px = e.clientX; py = e.clientY;
  canvas.classList.add("dragging");
});
window.addEventListener("pointermove", (e) => {
  if (!dragging) { hoverCheck(e); return; }
  const dx = e.clientX - px, dy = e.clientY - py;
  px = e.clientX; py = e.clientY;
  moved += Math.abs(dx) + Math.abs(dy);
  velocity.theta = -dx * 0.0035;
  velocity.phi = -dy * 0.0035;
});
window.addEventListener("pointerup", (e) => {
  if (dragging && moved < 6) tryPoke(e);
  dragging = false;
  canvas.classList.remove("dragging");
});

function hoverCheck(e) {
  pointer.set((e.clientX / window.innerWidth) * 2 - 1, -(e.clientY / window.innerHeight) * 2 + 1);
  raycaster.setFromCamera(pointer, camera);
  canvas.classList.toggle("pokeable", raycaster.intersectObject(orb).length > 0);
}

/* poke: squash & stretch spring + ripple + particle burst */
let squash = 0, squashV = 0;
function tryPoke(e) {
  pointer.set((e.clientX / window.innerWidth) * 2 - 1, -(e.clientY / window.innerHeight) * 2 + 1);
  raycaster.setFromCamera(pointer, camera);
  if (raycaster.intersectObject(orb).length === 0) return;
  squashV = -3.2;               // downward poke impulse
  spawnRipple();
  window.dispatchEvent(new CustomEvent("nova:poked"));
}

/* ── Bloom ─────────────────────────────────────────────── */
const composer = new EffectComposer(renderer);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(
  new THREE.Vector2(window.innerWidth, window.innerHeight), 0.9, 0.65, 0.12
);
composer.addPass(bloom);

/* ── Resize ────────────────────────────────────────────── */
window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
  composer.setSize(window.innerWidth, window.innerHeight);
});

/* ── Main loop ─────────────────────────────────────────── */
const clock = new THREE.Clock();
let burst = 0;   // extra energy on poke

window.addEventListener("nova:poked", () => { burst = 1.0; });

function animate() {
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  const dt = Math.min(clock.getDelta() || 0.016, 0.05);

  /* smooth state transitions */
  const k = 1 - Math.pow(0.001, dt);          // frame-rate independent lerp
  current.a.lerp(new THREE.Color(target.a), k);
  current.b.lerp(new THREE.Color(target.b), k);
  current.beam.lerp(new THREE.Color(target.beam), k);
  current.intensity += (target.intensity - current.intensity) * k;
  burst = Math.max(0, burst - dt * 1.6);

  orbUniforms.uTime.value = t;
  orbUniforms.uIntensity.value = current.intensity + burst * 0.8;
  orbUniforms.uColorA.value.copy(current.a);
  orbUniforms.uColorB.value.copy(current.b);
  pUniforms.uTime.value = t;
  pUniforms.uIntensity.value = current.intensity;
  pUniforms.uColor.value.copy(current.beam);
  beam.material.color.copy(current.beam);
  beam.material.opacity = (current.intensity * 0.16 + burst * 0.12) * (0.75 + 0.25 * Math.sin(t * 6));
  coreGlow.material.color.copy(current.b);
  coreGlow.material.opacity = 0.08 + current.intensity * 0.08;

  /* orb motion: breathing + slow spin */
  orb.rotation.y = t * 0.12;
  const breathe = 1 + Math.sin(t * 1.4) * 0.02 + current.intensity * 0.04;
  squashV += (-squash * 90 - squashV * 8) * dt;   // spring back
  squash += squashV * dt;
  orb.scale.set(breathe * (1 - squash * 0.28), breathe * (1 + squash * 0.42), breathe * (1 - squash * 0.28));
  coreGlow.scale.copy(orb.scale);

  /* camera orbit with inertia */
  spherical.theta += velocity.theta;
  spherical.phi = Math.max(0.35, Math.min(2.6, spherical.phi + velocity.phi));
  velocity.theta *= 0.94; velocity.phi *= 0.94;
  const idleDrift = dragging ? 0 : 0.0009;
  spherical.theta += idleDrift;
  camera.position.setFromSphericalCoords(spherical.radius, spherical.phi, spherical.theta);
  camera.lookAt(0, 0.1, 0);

  /* ripples */
  for (let i = ripples.length - 1; i >= 0; i--) {
    const r = ripples[i];
    r.life += dt * 1.4;
    r.mesh.scale.setScalar(1 + r.life * 4.5);
    r.mesh.material.opacity = 0.9 * (1 - r.life);
    if (r.life >= 1) { scene.remove(r.mesh); r.mesh.geometry.dispose(); r.mesh.material.dispose(); ripples.splice(i, 1); }
  }

  composer.render();
}
animate();

/* signal readiness to app.js */
window.dispatchEvent(new CustomEvent("nova:ready"));
