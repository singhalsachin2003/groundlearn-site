/* The home page's 3D stage: four steps, one per app. Scrolling walks the camera up them.
   Source for /hero3d.js. Build: cd scripts/hero3d && npm ci && npm run build, then change ?v= in index.html.
   index.html decides whether to load it (never with reduced motion, data saver or no WebGL);
   the plain row of phones stays underneath until the first frame is drawn, and comes back if anything fails. */
import {
  ACESFilmicToneMapping, AmbientLight, BufferAttribute, Color, ConeGeometry, CylinderGeometry,
  DirectionalLight, ExtrudeGeometry, Group, HemisphereLight, LatheGeometry, Mesh, MeshBasicMaterial, MeshStandardMaterial,
  PCFSoftShadowMap, PerspectiveCamera, PlaneGeometry, SRGBColorSpace, Scene, ShadowMaterial, Shape, ShapeGeometry, SphereGeometry,
  TextureLoader, TorusGeometry, Vector2, Vector3, WebGLRenderer,
} from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const range = (v, a, b) => clamp((v - a) / (b - a));
const smooth = (t) => t * t * (3 - 2 * t);
const easeOut = (t) => 1 - (1 - t) ** 3;

/* Progress through the stage. Each move takes the camera to the next step; between moves it holds so the words can be read.
   0.00-0.05 all four steps, headline   0.05-0.18 to Cornerstone   0.28-0.41 to Curio Island
   0.51-0.64 to OTC Learn               0.74-0.87 to LogiCubed     0.87-1.00 hold, then the page carries on */
const MOVES = [[0.05, 0.18], [0.28, 0.41], [0.51, 0.64], [0.74, 0.87]];

const GAP = 2.35, RISE = 0.72, DEPTH = 2.9, WIDE = 2.25;
const stepX = (i) => (i - 1.5) * GAP;
const stepTop = (i) => (i + 1) * RISE;

const APPS = [
  { img: "/cs-home.webp", aspect: 1067 / 600, cap: 0x1b2947, yaw: -0.3 },
  { img: "/curio/img/1-hub.webp", aspect: 2, cap: 0x2f9fdb, yaw: 0.24 },
  { img: "/otc-home.webp", aspect: 1333 / 600, cap: 0x24211a, yaw: -0.24 },
  { img: "/logicubed/home.webp", aspect: 1146 / 540, cap: 0x43349f, yaw: 0.26 },
];

const mat = (color, roughness = 0.65, metalness = 0) => new MeshStandardMaterial({ color, roughness, metalness });
function solid(geometry, material, x = 0, y = 0, z = 0) {
  const m = new Mesh(geometry, material);
  m.position.set(x, y, z);
  m.castShadow = m.receiveShadow = true;
  return m;
}

function roundRect(w, h, r) {
  const s = new Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y);
  s.lineTo(x + w - r, y); s.absarc(x + w - r, y + r, r, -Math.PI / 2, 0);
  s.lineTo(x + w, y + h - r); s.absarc(x + w - r, y + h - r, r, 0, Math.PI / 2);
  s.lineTo(x + r, y + h); s.absarc(x + r, y + h - r, r, Math.PI / 2, Math.PI);
  s.lineTo(x, y + r); s.absarc(x + r, y + r, r, Math.PI, Math.PI * 1.5);
  return s;
}

/* A phone as tall as its own screenshot, so nothing is cropped. */
function makePhone(texture, aspect) {
  const w = 1.14, h = w * aspect, rim = 0.055, g = new Group();
  const body = new ExtrudeGeometry(roundRect(w + rim * 2, h + rim * 2, 0.17), { depth: 0.09, bevelEnabled: true, bevelSize: 0.018, bevelThickness: 0.018, bevelSegments: 3, curveSegments: 10 });
  g.add(solid(body, mat(0x15201b, 0.35, 0.35), 0, 0, -0.09));
  const face = new ShapeGeometry(roundRect(w, h, 0.125), 10);
  const p = face.attributes.position, uv = new Float32Array(p.count * 2);
  for (let i = 0; i < p.count; i++) { uv[i * 2] = p.getX(i) / w + 0.5; uv[i * 2 + 1] = p.getY(i) / h + 0.5; }
  face.setAttribute("uv", new BufferAttribute(uv, 2));
  const screen = new Mesh(face, new MeshBasicMaterial({ map: texture, toneMapped: false }));
  screen.position.z = 0.022;
  g.add(screen);
  g.userData.half = h / 2 + rim + 0.02;
  return g;
}

/* Cornerstone: a gold corner block with three study cards fanned above it. */
function makeCards() {
  const g = new Group(), gold = mat(0xd9ae58, 0.35, 0.35), cream = mat(0xf7f2e6, 0.8), ink = mat(0x1b2947, 0.7);
  g.add(solid(new RoundedBoxGeometry(0.62, 0.3, 0.5, 3, 0.05), gold, 0, 0.15, 0));
  const fan = new Group();
  fan.position.y = 0.4;
  for (let i = 0; i < 3; i++) {
    const card = new Group(), a = (i - 1) * -0.34;
    card.add(solid(new RoundedBoxGeometry(0.46, 0.62, 0.025, 2, 0.012), i === 1 ? cream : i ? gold : ink, 0, 0.36, 0));
    if (i === 1) for (let k = 0; k < 3; k++) card.add(solid(new RoundedBoxGeometry(k ? 0.28 : 0.2, 0.035, 0.012, 1, 0.005), k ? ink : gold, k ? 0 : -0.04, 0.5 - k * 0.12, 0.018));
    card.rotation.z = a;
    card.position.z = i === 1 ? 0.05 : i * -0.03;
    fan.add(card);
  }
  g.add(fan);
  g.userData.turn = (t) => { fan.children.forEach((c, i) => { c.rotation.z = (i - 1) * -lerp(0.12, 0.4, t); }); fan.rotation.y = lerp(-0.5, 0.1, t); };
  return g;
}

/* Curio Island: a small island with trees and the flask from the app's icon. */
function makeIsland() {
  const g = new Group(), isle = new Group();
  isle.add(solid(new CylinderGeometry(0.58, 0.5, 0.1, 40), mat(0xf6e7b4, 0.9), 0, 0.05, 0));
  isle.add(solid(new CylinderGeometry(0.47, 0.54, 0.09, 40), mat(0x8fdc63, 0.85), 0, 0.14, 0));
  const leaf = mat(0x2f9a5a, 0.8), trunk = mat(0x8a5a33, 0.9);
  for (const [x, z, s] of [[-0.36, -0.08, 0.85], [-0.16, -0.32, 0.7], [0.36, -0.14, 0.8]]) {
    isle.add(solid(new CylinderGeometry(0.025 * s, 0.03 * s, 0.14 * s, 8), trunk, x, 0.18 + 0.07 * s, z));
    isle.add(solid(new ConeGeometry(0.13 * s, 0.3 * s, 7), leaf, x, 0.18 + 0.28 * s, z));
  }
  const pts = [[0, 0], [0.2, 0], [0.225, 0.03], [0.07, 0.3], [0.07, 0.42], [0.095, 0.44]].map(([x, y]) => new Vector2(x, y));
  const glass = new MeshStandardMaterial({ color: 0x8fd0ea, emissive: 0x7cc4e2, emissiveIntensity: 0.35, roughness: 0.15, transparent: true, opacity: 0.5, depthWrite: false });
  const flask = new Group();
  const drink = solid(new LatheGeometry([[0, 0.012], [0.195, 0.012], [0.205, 0.035], [0.125, 0.19], [0, 0.19]].map(([x, y]) => new Vector2(x, y)), 28), mat(0xf0458c, 0.35));
  const shell = new Mesh(new LatheGeometry(pts, 28), glass);
  const fizz = [0, 1, 2].map((i) => solid(new SphereGeometry(0.035 - i * 0.006, 14, 10), mat(0xffb72e, 0.4)));
  flask.add(drink, shell, ...fizz);
  flask.position.set(0, 0.185, 0.16);
  flask.scale.setScalar(1.3);
  isle.add(flask);
  g.add(isle);
  g.userData.turn = (t) => { isle.rotation.y = lerp(-1.5, 0.15, t); fizz.forEach((b, i) => { b.position.set((i - 1) * 0.06, lerp(0.15, 0.55 + i * 0.13, t), 0); b.visible = t > 0.03; }); };
  return g;
}

/* OTC Learn: two linked rings, the two sides of a swap. */
function makeRings() {
  const g = new Group(), pair = new Group();
  const ring = new TorusGeometry(0.3, 0.07, 18, 56);
  const a = solid(ring, mat(0x6fa8e8, 0.3, 0.2), -0.18, 0, 0), b = solid(ring, mat(0xf1e9d6, 0.45), 0.18, 0, 0);
  pair.add(a, b);
  pair.position.y = 0.52;
  g.add(pair);
  g.userData.turn = (t) => { a.rotation.set(0.25, lerp(-1.3, 0.25, t), 0); b.rotation.set(Math.PI / 2 - 0.25, lerp(1.4, 0.35, t), 0); pair.rotation.y = lerp(-0.8, 0.1, t); };
  return g;
}

/* LogiCubed: the cube, whose top layer turns as you arrive. */
function makeCube() {
  const g = new Group(), cube = new Group(), top = new Group(), s = 0.235;
  const box = new RoundedBoxGeometry(s * 0.95, s * 0.95, s * 0.95, 2, 0.03);
  const set = [mat(0x6d5cf0, 0.4), mat(0xf7f4ff, 0.5), mat(0xf7b733, 0.4), mat(0x43349f, 0.45)];
  for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) {
    if (!x && !y && !z) continue;
    (y === 1 ? top : cube).add(solid(box, set[Math.abs(x * 5 + y * 3 + z * 7 + 21) % 4], x * s, y * s, z * s));
  }
  cube.add(top);
  cube.position.y = 0.48;
  g.add(cube);
  g.userData.turn = (t) => { cube.rotation.set(0.12, lerp(-0.9, 0.55, t), 0); top.rotation.y = lerp(0.9, 0, smooth(range(t, 0.35, 1))) + 0.001; };
  return g;
}

export async function start({ hero, canvas, onReady, onFail }) {
  const copy = hero.querySelector(".copy"), caps = [...hero.querySelectorAll(".cap")];
  const renderer = new WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "low-power" });
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFSoftShadowMap;
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.25;
  renderer.setClearColor(0, 0);

  const loader = new TextureLoader();
  const textures = await Promise.all(APPS.map((a) => loader.loadAsync(a.img)));
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  textures.forEach((t) => { t.colorSpace = SRGBColorSpace; t.anisotropy = aniso; });

  const scene = new Scene(), camera = new PerspectiveCamera(28, 1, 0.5, 80);
  const sky = new HemisphereLight(0xffffff, 0xcfc4a8, 1.9);
  const sun = new DirectionalLight(0xfff3dd, 2.6);
  sun.position.set(-5, 11, 8);
  sun.target.position.set(0, 1.5, 0);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 7, bottom: -6, near: 1, far: 30 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.025;
  sun.shadow.radius = 5;
  scene.add(sky, sun, sun.target, new AmbientLight(0xffffff, 0.35));

  const shade = new ShadowMaterial({ opacity: 0.17 });
  const ground = new Mesh(new PlaneGeometry(40, 30), shade);
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  scene.add(ground);

  const stone = mat(0xefe7d5, 0.9);
  const makers = [makeCards, makeIsland, makeRings, makeCube];
  const steps = APPS.map((app, i) => {
    const g = new Group(), h = stepTop(i), lid = 0.13;
    g.position.x = stepX(i);
    g.add(solid(new RoundedBoxGeometry(WIDE, h - lid, DEPTH, 3, 0.05), stone, 0, (h - lid) / 2, 0));
    g.add(solid(new RoundedBoxGeometry(WIDE + 0.06, lid, DEPTH + 0.06, 3, 0.05), mat(app.cap, 0.55), 0, h - lid / 2, 0));
    const phone = makePhone(textures[i], app.aspect);
    phone.position.set(-0.24, h + phone.userData.half, -0.25);
    const thing = makers[i]();
    thing.position.set(0.6, h, 0.78);
    g.add(phone, thing);
    scene.add(g);
    return { g, phone, thing, h };
  });

  const dark = matchMedia("(prefers-color-scheme: dark)");
  function theme() {
    stone.color = new Color(dark.matches ? 0x56645b : 0xefe7d5);
    shade.opacity = dark.matches ? 0.5 : 0.17;
    sky.intensity = dark.matches ? 1.4 : 1.9;
    wake();
  }

  /* Where the camera looks and how much it must fit: all four steps, then each one. */
  const views = [
    { at: new Vector3(0.1, 2.35, 0), yaw: -0.42, pitch: 0.27, w: 9.9, h: 7 },
    ...APPS.map((a, i) => ({ at: new Vector3(stepX(i) + 0.12, stepTop(i) + 1.16, 0), yaw: a.yaw, pitch: 0.13, w: 3.1, h: 3.55 })),
  ];

  let W = 0, H = 0, wide = true;
  function resize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    if (!w || !h || (w === W && h === H)) return;
    W = w; H = h;
    wide = matchMedia("(min-width: 62rem)").matches;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, wide ? 2 : 1.75));
    renderer.setSize(W, H, false);
    camera.aspect = W / H;
    wake();
  }

  const target = new Vector3(), pointer = { x: 0, tx: 0 };
  let p = -1, intro = 0, active = -2;

  function progress() {
    const r = hero.getBoundingClientRect(), pin = canvas.parentElement.offsetHeight, top = parseFloat(getComputedStyle(canvas.parentElement).top) || 0;
    return { v: clamp((top - r.top) / Math.max(1, r.height - pin)), seen: r.bottom > 0 && r.top < window.innerHeight };
  }

  function draw() {
    const k = MOVES.map(([a, b]) => smooth(range(p, a, b)));
    const at = k[0] + k[1] + k[2] + k[3], i = Math.min(3, Math.floor(at)), t = at - i;
    const A = views[i], B = views[i + 1];
    target.lerpVectors(A.at, B.at, t);
    /* Between two apps the camera lifts back a little, so a move reads as a step up and not a slide. */
    const lift = i > 0 ? Math.sin(t * Math.PI) * 0.9 : 0;
    const needW = lerp(A.w, B.w, t) + lift, needH = lerp(A.h, B.h, t) + lift;
    const yaw = lerp(A.yaw, B.yaw, t) + pointer.x * 0.07, pitch = lerp(A.pitch, B.pitch, t);
    const tan = Math.tan((camera.fov * Math.PI) / 360);
    /* The words take the left half on a wide screen and the top half on a phone; the scene is fitted to what is left. */
    const shareW = wide ? 0.54 : 0.98, shareH = wide ? 0.9 : lerp(0.44, 0.56, Math.min(1, at));
    const dist = Math.max(needW / (2 * tan * camera.aspect * shareW), needH / (2 * tan * shareH));
    camera.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * dist, target.y + Math.sin(pitch) * dist, target.z + Math.cos(yaw) * Math.cos(pitch) * dist);
    camera.lookAt(target);
    camera.setViewOffset(W, H, wide ? -W * 0.225 : 0, wide ? 0 : -H * lerp(0.235, 0.2, Math.min(1, at)), W, H);

    steps.forEach((s, n) => {
      const near = clamp(1 - Math.abs(at - (n + 1)));
      const grow = easeOut(range(intro, n * 0.12, n * 0.12 + 0.5)), pop = easeOut(range(intro, 0.25 + n * 0.12, 0.62 + n * 0.12));
      s.g.scale.y = lerp(0.35, 1, grow);
      /* A step already climbed sinks out of view, so it never ends up behind the words. */
      s.g.position.y = -6 * smooth(range(at - (n + 1), 0.3, 1));
      s.phone.scale.setScalar(Math.max(0.001, pop));
      s.phone.position.y = s.h + s.phone.userData.half * pop;
      s.phone.rotation.y = lerp(-0.36, APPS[n].yaw * 0.55, smooth(near));
      s.thing.scale.setScalar(Math.max(0.001, pop * lerp(0.95, 1.12, near)));
      s.thing.userData.turn(smooth(near));
    });
    renderer.render(scene, camera);

    const now = at < 0.5 ? -1 : Math.min(3, Math.round(at) - 1);
    const fade = 1 - range(p, 0.05, 0.1);
    copy.style.opacity = fade;
    copy.style.visibility = fade ? "" : "hidden";
    if (now !== active) { active = now; caps.forEach((c, n) => c.classList.toggle("on", n === now)); }
  }

  /* Draw only while something is changing and the stage is on screen. */
  let raf = 0, last = 0, ready = false, dead = false;
  function wake() { if (ready && !raf && !dead) { last = 0; raf = requestAnimationFrame(tick); } }
  function tick(time) {
    raf = 0;
    const dt = last ? Math.min(0.05, (time - last) / 1000) : 0.016;
    last = time;
    const { v, seen } = progress();
    if (!seen) { p = v; return; }
    const ease = 1 - Math.exp(-dt * 9);
    p = Math.abs(v - p) < 0.0004 ? v : lerp(p, v, ease);
    pointer.x = Math.abs(pointer.tx - pointer.x) < 0.002 ? pointer.tx : lerp(pointer.x, pointer.tx, ease * 0.5);
    intro = Math.min(1, intro + dt / 1.5);
    draw();
    if (p !== v || pointer.x !== pointer.tx || intro < 1) { raf = requestAnimationFrame(tick); } else last = 0;
  }

  function fail() { if (dead) return; dead = true; cancelAnimationFrame(raf); copy.style.opacity = copy.style.visibility = ""; onFail(); }
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); fail(); });

  resize();
  p = progress().v;
  if (p > 0.02) intro = 1;
  draw();
  ready = true;
  theme();
  onReady();
  new ResizeObserver(resize).observe(canvas);
  addEventListener("scroll", wake, { passive: true });
  dark.addEventListener("change", theme);
  if (matchMedia("(hover: hover) and (pointer: fine)").matches) hero.addEventListener("pointermove", (e) => { pointer.tx = (e.clientX / innerWidth) * 2 - 1; wake(); }, { passive: true });
}
