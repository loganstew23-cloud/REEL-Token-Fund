// L12 laser + destruction kit. Every effect is a pure function of t (parallel, out-of-order rendering safe).
//   const fx = makeFX(THREE, scene, { ground: (x, z) => L.h(x, z) });
//   const eyes = fx.eyeBeams(hero);                      // twin eye lasers (core + glow + streaks + eye/impact flares + sparks + light)
//   eyes.set(t, target /*Vector3*/, k /*0..1*/, { w })    // per frame
//   fx.blast({ t0, pos: [x, y, z], r, power, spare })   // fireball + flash + shock ring + crater + scorch + fires + smoke + debris
//     spare: [x, z, rad] keeps a pillar of ground under the shooter (cartoon: he stands on it in the crater; pass L.burn(fx.burnZones()) so the cut skips it)
//   fx.prop(obj, { kind: 'wood'|'metal'|'stone'|'brick'|'glass'|'dirt'|'plant', mode: 'shatter'|'topple', n })  // splash victim
//   fx.char(obj, { t, center, size, crumble })          // target kill: charcoal husk with ember cracks -> crumbles to ash
//   fx.build()  (after all blasts/props are registered)  ;  fx.update(t, camera)  per frame  ;  fx.shake(t, camPos) -> metres
// Splash rule: every blast destroys every registered prop whose footprint is inside its radius, in the order the shock front reaches it.
const hs = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 0.13) * 43758.5453; return x - Math.floor(x); };
const ss = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
const N3 = `float lh(vec3 p){ return fract(sin(dot(p, vec3(12.99, 78.23, 37.71))) * 43758.55); }
  float ln(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(mix(lh(i), lh(i + vec3(1,0,0)), f.x), mix(lh(i + vec3(0,1,0)), lh(i + vec3(1,1,0)), f.x), f.y), mix(mix(lh(i + vec3(0,0,1)), lh(i + vec3(1,0,1)), f.x), mix(lh(i + vec3(0,1,1)), lh(i + vec3(1,1,1)), f.x), f.y), f.z); }
  float lf(vec3 p){ float s = 0., a = .5; for (int i = 0; i < 4; i++){ s += a * ln(p); p = p * 2.07 + 3.1; a *= .5; } return s; }`;
export const KIND = { wood: ['#7a5232', '#9a6a42', '#5a3a22'], metal: ['#8a9096', '#5c6268', '#b8bec4'], stone: ['#8a8680', '#6e6a64', '#a8a49c'], brick: ['#8e4a36', '#a65a42', '#6e3a2a'],
  glass: ['#cfe8f4', '#a8d4ea', '#e8f6ff'], dirt: ['#5a4632', '#6e5a42', '#463626'], plant: ['#3a5a22', '#2a4418', '#4a6a2a'], ash: ['#2a2622', '#3a3632', '#1a1816'], red: ['#b8282a', '#8a1a1c', '#d83a3a'] };
export function makeFX(T, scene, o = {}) {
  const ground = o.ground ?? (() => 0), G = 9.8, root = new T.Group(); root.name = 'fx'; scene.add(root);
  // craters: bowl (radius CR * r, depth D) + raised rough rim; craterAt adds every crater formed by time t (debris, fires and props use it)
  const CR = o.crater ?? 0.5; const prof = (u, B) => (u < 1 ? -B.D * (1 - u * u) : 0) + B.Hr * ss(0.75, 1.1, u) * (1 - ss(1.1, 1.6, u));
  const rough = (x, z) => (Math.sin(x * 1.7 + Math.sin(z * 2.3)) * Math.sin(z * 1.9 + Math.sin(x * 1.1)) + Math.sin(x * 4.1 + z * 3.7) * 0.4);
  const blastsC = []; const craterAt = (x, z, t) => { let y = 0; for (const B of blastsC) { if (t < B.t0) continue; if (B.spare && Math.hypot(x - B.spare[0], z - B.spare[1]) < B.spare[2]) continue; const u = Math.hypot(x - B.pos.x, z - B.pos.z) / B.rc; if (u < 1.6) y += prof(u, B) + rough(x, z) * B.rc * 0.025 * Math.sin(Math.min(1, u / 1.6) * Math.PI); } return y; };
  const groundT = (x, z, t = 1e9) => ground(x, z) + craterAt(x, z, t);
  const blasts = [], props = [], chars = [], pieces = [], flames = [], puffs = [], beams = [];
  const C = (h) => new T.Color(h);
  const FOG = () => T.UniformsUtils.clone(T.UniformsLib.fog); // scene fog for custom shaders (needs fog_* chunks + fog: true)
  // ---------- shared textures / materials ----------
  const glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.18, 'rgba(255,255,255,0.75)'); gr.addColorStop(0.45, 'rgba(255,255,255,0.18)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    const t = new T.CanvasTexture(c); return t; })();
  const sprite = (col, add = true) => { const s = new T.Sprite(new T.SpriteMaterial({ map: glowTex, color: col, blending: add ? T.AdditiveBlending : T.NormalBlending, depthWrite: false, transparent: true, fog: false }));
    s.renderOrder = 20; root.add(s); s.visible = false; return s; };
  // ---------- BEAM ----------
  const BEAM_VS = `varying vec3 vN, vV; varying vec2 vUv; void main(){ vUv = uv; vec4 mv = modelViewMatrix * vec4(position, 1.); vV = -mv.xyz; vN = normalMatrix * normal; gl_Position = projectionMatrix * mv; }`;
  const BEAM_FS = `uniform vec3 uCol; uniform float uK, uTime, uLen, uPow, uCore; varying vec3 vN, vV; varying vec2 vUv;
    void main(){ float f = abs(dot(normalize(vN), normalize(vV))); float a = pow(f, uPow);
      float s = 0.78 + 0.22 * sin(vUv.y * uLen * 7. - uTime * 70.) * sin(vUv.y * uLen * 2.3 - uTime * 31.); float tip = smoothstep(0., 0.02, vUv.y);
      vec3 c = uCol * mix(1., s, 1. - uCore); gl_FragColor = vec4(c * a * uK * tip, 1.); }`;
  const beamMat = (col, pow, core) => new T.ShaderMaterial({ uniforms: { uCol: { value: C(col).multiplyScalar(1) }, uK: { value: 0 }, uTime: { value: 0 }, uLen: { value: 1 }, uPow: { value: pow }, uCore: { value: core } },
    vertexShader: BEAM_VS, fragmentShader: BEAM_FS, blending: T.AdditiveBlending, depthWrite: false, transparent: true, side: T.DoubleSide, fog: false });
  const cyl = new T.CylinderGeometry(1, 1, 1, 18, 1, true).translate(0, 0.5, 0);
  const sparkGeo = new T.BoxGeometry(0.02, 0.02, 0.22); const SPN = 48;
  function beam() {
    const g = new T.Group(); g.renderOrder = 21; root.add(g); g.visible = false;
    const layers = [[0.032, '#ffffff', 1.0, 1, 5.0], [0.08, '#ff7a4a', 1.5, 0.6, 2.6], [0.22, '#ff1a1a', 2.4, 0, 1.3], [0.6, '#ff0a14', 4.0, 0, 0.42]].map(([r, col, pow, core, I]) => {
      const m = new T.Mesh(cyl, beamMat(col, pow, core)); m.userData = { r, I }; m.frustumCulled = false; g.add(m); return m; });
    const fA = sprite('#ff4a3a'), fB = sprite('#ffd0a0'), fB2 = sprite('#ff3020');
    const sp = new T.InstancedMesh(sparkGeo, new T.MeshBasicMaterial({ color: C('#ffb060').multiplyScalar(4), fog: false, toneMapped: false }), SPN); sp.frustumCulled = false; root.add(sp); sp.visible = false;
    const light = new T.PointLight('#ff4a2a', 0, 18, 1.6); root.add(light);
    const Q = new T.Quaternion(), Y = new T.Vector3(0, 1, 0), D = new T.Vector3(), M = new T.Matrix4(), P = new T.Vector3(), S = new T.Vector3(), E = new T.Euler();
    const b = { g, set(t, a, bp, k, { w = 1 } = {}) {
      const on = k > 0.003; g.visible = on; fA.visible = fB.visible = fB2.visible = sp.visible = on; light.intensity = 0; if (!on) return;
      D.subVectors(bp, a); const len = D.length(); D.normalize(); Q.setFromUnitVectors(Y, D); const fl = 0.85 + 0.15 * Math.sin(t * 61) * Math.sin(t * 23);
      for (const m of g.children) { const r = m.userData.r * w * (0.92 + 0.08 * fl) * (0.55 + 0.45 * k); m.position.copy(a); m.quaternion.copy(Q); m.scale.set(r, len, r);
        const u = m.material.uniforms; u.uK.value = k * m.userData.I * fl; u.uTime.value = t; u.uLen.value = len; }
      fA.position.copy(a); fA.scale.setScalar(0.5 * w * k * fl); fA.material.opacity = 1;
      fB.position.copy(bp).addScaledVector(D, -0.15); fB.scale.setScalar(2.2 * w * k * fl); fB2.position.copy(fB.position); fB2.scale.setScalar(5.5 * w * k * fl); fB2.material.opacity = 0.55;
      light.position.copy(bp).addScaledVector(D, -0.6); light.intensity = 28 * k * fl * w;
      for (let i = 0; i < SPN; i++) { const per = 0.32 + hs(i, 3) * 0.2, age = ((t + hs(i, 1) * 5) % per) / per;
        P.set(hs(i, 4) - 0.5, hs(i, 5) * 0.9 + 0.1, hs(i, 6) - 0.5).normalize().addScaledVector(D, -0.8).normalize(); const sp0 = (5 + hs(i, 7) * 9) * w;
        const pos = new T.Vector3().copy(bp).addScaledVector(P, sp0 * age * per); pos.y -= 0.5 * G * (age * per) ** 2;
        M.compose(pos, new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 0, 1), P), S.setScalar((1 - age) * (0.6 + w * 0.6) * k)); sp.setMatrixAt(i, M); }
      sp.instanceMatrix.needsUpdate = true; } };
    beams.push(b); return b;
  }
  // twin beams out of an HD rig's eyes (rig.eyes[i].e)
  function eyeBeams(rig) { const L = beam(), R = beam(), a = new T.Vector3(), c = new T.Vector3(), off = new T.Vector3();
    return { L, R, set(t, target, k, o2 = {}) { rig.g.updateMatrixWorld(true); [L, R].forEach((bm, i) => { const e = rig.eyes[i].e; e.getWorldPosition(a);
        c.copy(target); if (o2.spread) c.add(off.set((i ? 1 : -1) * o2.spread, 0, 0)); bm.set(t, a, c, k, o2); }); } }; }
  // ---------- FIREBALL ----------
  const FB_VS = `${N3} uniform float uAge, uSeed; varying vec3 vP, vN, vV; varying float vNz;
    #include <fog_pars_vertex>
    void main(){ vec3 p = position; float n = lf(p * 1.6 + vec3(uSeed, uSeed * 1.7, -uAge * 1.2)); vNz = n; p *= 0.62 + 0.95 * n;
      vec4 mvPosition = modelViewMatrix * vec4(p, 1.); vV = -mvPosition.xyz; vN = normalMatrix * normal; vP = position; gl_Position = projectionMatrix * mvPosition;
      #include <fog_vertex>
    }`;
  const FB_FS = `${N3} uniform float uAge, uLife, uSeed, uOp; varying vec3 vP, vN, vV; varying float vNz;
    #include <fog_pars_fragment>
    void main(){ float f = clamp(dot(normalize(vN), normalize(vV)), 0., 1.); float n = lf(vP * 3.1 + vec3(-uAge * 2.2, uSeed, uAge));
      float heat = clamp(0.95 - uAge / uLife * 1.5 + (n - 0.5) * 1.1 + f * 0.25 + 0.35 * exp(-uAge * 9.), 0., 1.);
      vec3 smoke = mix(vec3(0.06, 0.055, 0.05), vec3(0.22, 0.2, 0.19), n);
      vec3 c = heat < 0.3 ? mix(smoke, vec3(1.6, 0.22, 0.04), heat / 0.3) : heat < 0.65 ? mix(vec3(1.6, 0.22, 0.04), vec3(4.2, 1.5, 0.25), (heat - 0.3) / 0.35) : mix(vec3(4.2, 1.5, 0.25), vec3(5.2, 3.4, 1.3), (heat - 0.65) / 0.35);
      float a = (0.55 + 0.45 * f) * uOp * smoothstep(0.05, 0.4, n + f * 0.5) * smoothstep(0.02, 0.4, f); gl_FragColor = vec4(c, a);
      #include <fog_fragment>
    }`;
  const fbGeo = new T.IcosahedronGeometry(1, 5);
  const ringMat = () => new T.ShaderMaterial({ uniforms: { uK: { value: 0 }, uCol: { value: C('#ffd2a0') } }, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, fog: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
    fragmentShader: `uniform float uK; uniform vec3 uCol; varying vec2 vUv; void main(){ float r = length(vUv - 0.5) * 2.; float a = smoothstep(0.72, 0.95, r) * (1. - smoothstep(0.95, 1., r)); gl_FragColor = vec4(uCol * 3. * a * uK, a * uK); }` });
  // ---------- SCORCH decal (conforms to the ground) ----------
  const SC_FS = `${N3} uniform float uAge, uSeed, uR; varying vec2 vUv;
    #include <fog_pars_fragment>
    void main(){ vec2 q = (vUv - 0.5) * 2.; float d = length(q); float n = lf(vec3(q * 3.2, uSeed)); float edge = 0.62 + 0.3 * n;
      float m = 1. - smoothstep(edge - 0.18, edge + 0.08, d); if (m < 0.01) discard;
      vec3 c = mix(vec3(0.1, 0.085, 0.07), vec3(0.025, 0.02, 0.018), smoothstep(0.1, 0.7, 1. - d / edge));
      float cr = smoothstep(0.47, 0.5, ln(vec3(q * 9., uSeed + 4.))) * (1. - smoothstep(0.5, 0.53, ln(vec3(q * 9., uSeed + 4.))));
      c += vec3(3.2, 0.9, 0.15) * cr * exp(-uAge * 0.5) * smoothstep(0.45, 0.05, d) * 0.45;   // glowing cracks only on the crater floor
      gl_FragColor = vec4(c, m * mix(0.28, 0.88, smoothstep(0.5, 0.72, d)) * smoothstep(0., 0.15, uAge));
      #include <fog_fragment>
    }`;
  function scorch(x, z, r, seed, gfn = ground) { const n = 28, g = new T.PlaneGeometry(2 * r, 2 * r, n, n).rotateX(-Math.PI / 2); const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setY(i, gfn(x + p.getX(i), z + p.getZ(i)) + 0.035);
    const m = new T.Mesh(g, new T.ShaderMaterial({ uniforms: { ...FOG(), uAge: { value: 0 }, uSeed: { value: seed }, uR: { value: r } }, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, fog: true,
      vertexShader: `varying vec2 vUv;\n#include <fog_pars_vertex>\nvoid main(){ vUv = uv; vec4 mvPosition = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * mvPosition;\n#include <fog_vertex>\n}`, fragmentShader: SC_FS }));
    m.position.set(x, 0, z); m.renderOrder = 2; m.visible = false; root.add(m); return m; }
  // ---------- CRATER mesh (bowl + rim, lit, shadowed; surfaces above are cut open by land.js craterCut) ----------
  function craterMesh(B, seed) { const NR = 40, NS = 96, pos = [], col = [], idx = [], c = new T.Color(), cA = C('#0e0a08'), cB = C('#33251a'), cR = C('#4e3824'), cR2 = C('#6a5034'), cE = C('#5c4a30');
    for (let i = 0; i <= NR; i++) { const k = i / NR, u = k < 0.62 ? k / 0.62 : 1 + (k - 0.62) / 0.38 * 0.6;
      for (let j = 0; j < NS; j++) { const a = (j / NS) * 6.2832, wob = ss(1.0, 1.25, u), ww = 1 + wob * (0.1 * Math.sin(a * 5 + seed) + 0.06 * Math.sin(a * 11 + seed * 2) + 0.05 * (hs(j, seed + 3) - 0.5)); // bowl stays round (matches the ground cut), rim + ejecta go ragged
        const x = B.pos.x + Math.cos(a) * u * B.rc * ww, z = B.pos.z + Math.sin(a) * u * B.rc * ww; const uu = Math.min(1.6, u);
        let y = ground(x, z) + craterAt(x, z, B.t0 - 1e-4) + prof(uu, B) + rough(x, z) * B.rc * 0.03 * Math.sin(Math.min(1, uu / 1.6) * Math.PI) + (u > 0.85 && u < 1.4 ? (hs(i * 131 + j, seed + 5) - 0.5) * B.Hr * 0.5 : 0);
        if (u >= 1.58) y -= 0.02; pos.push(x - B.pos.x, y, z - B.pos.z); const n = hs(i * 97 + j, seed);
        if (u < 1) c.copy(cA).lerp(cB, ss(0.25, 1, u) * 0.85 + n * 0.2); else c.copy(cR).lerp(cR2, n * 0.6).lerp(cE, ss(1.2, 1.6, u) * 0.7);
        col.push(c.r, c.g, c.b, u < 1.3 ? 1 : 1 - ss(1.3, 1.6, u) * (0.75 + 0.25 * n)); } }   // ejecta thins out into the grass
    for (let i = 0; i < NR; i++) for (let j = 0; j < NS; j++) { const a = i * NS + j, b = i * NS + (j + 1) % NS, cc2 = (i + 1) * NS + j, d = (i + 1) * NS + (j + 1) % NS; idx.push(a, b, cc2, b, d, cc2); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 4)); g.setIndex(idx); g.computeVertexNormals();
    const mat = new T.MeshLambertMaterial({ vertexColors: true, transparent: true });
    mat.onBeforeCompile = (sh) => { sh.vertexShader = 'varying vec3 vCw;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vCw = (modelMatrix * vec4(position, 1.)).xyz;');
      sh.fragmentShader = 'varying vec3 vCw;\n' + N3 + '\n' + sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
        float cn = lf(vCw * 1.7), cf = ln(vCw * 9.), cs = ln(vCw * 0.45 + 7.);
        diffuseColor.rgb *= 0.62 + 0.55 * cn + 0.22 * (cf - 0.5) + 0.2 * (cs - 0.5);          // clods, grit and patches
        diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(0.55, 0.5, 0.48), smoothstep(0.6, 0.75, cf) * 0.6);`); };
    const m = new T.Mesh(g, mat); m.position.set(B.pos.x, 0, B.pos.z); m.receiveShadow = true; m.castShadow = false; m.renderOrder = 1; m.visible = false; root.add(m); return m; }
  // spare: [x, z, rad] -> the ground under the shooter survives as a cartoon pillar of earth standing in the crater
  function pillarMesh(B, seed) { const [sx, sz, rad] = B.spare, N = 28, NV = 8, pos = [], idx = [], g0 = ground(sx, sz);
    const u0 = Math.hypot(sx - B.pos.x, sz - B.pos.z) / B.rc; const bot = g0 + Math.min(0, prof(Math.max(0, u0 - rad / B.rc), B)) - 0.3;
    for (let j = 0; j <= NV; j++) { const k = j / NV; for (let i = 0; i < N; i++) { const a = i / N * 6.2832, rr = rad * (1 + 0.07 * Math.sin(a * 3 + seed + k * 2) + 0.12 * k * k) * (1 + 0.04 * hs(i * 7 + j, seed));
        pos.push(Math.cos(a) * rr, (bot - g0) * k - 0.02 * (1 - k), Math.sin(a) * rr); } }
    for (let j = 0; j < NV; j++) for (let i = 0; i < N; i++) { const a = j * N + i, b = j * N + (i + 1) % N, c2 = (j + 1) * N + i, d = (j + 1) * N + (i + 1) % N; idx.push(a, c2, b, b, c2, d); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
    const m = new T.Mesh(g, B.crMesh.material.clone()); m.material.vertexColors = false; m.material.transparent = false; m.material.color = C('#4a3524'); m.material.side = T.DoubleSide; m.material.onBeforeCompile = B.crMesh.material.onBeforeCompile;
    m.position.set(sx, g0, sz); m.receiveShadow = m.castShadow = true; m.visible = false; root.add(m); return m; }
  // ---------- BLAST ----------
  function blast(b) { const B = { power: 1, life: 2.2, fires: true, smoke: true, dust: true, ...b }; B.pos = new T.Vector3(...b.pos); const r = B.r, seed = blasts.length * 7.3 + 1;
    B.lobes = []; const nl = 8; for (let i = 0; i < nl; i++) { const m = new T.Mesh(fbGeo, new T.ShaderMaterial({ uniforms: { ...FOG(), uAge: { value: 0 }, uLife: { value: B.life }, uSeed: { value: seed + i * 3.1 }, uOp: { value: 1 } },
        vertexShader: FB_VS, fragmentShader: FB_FS, transparent: true, depthWrite: false, fog: true }));
      m.userData = { off: new T.Vector3(i ? (hs(i, seed) - 0.5) * 0.9 : 0, i ? hs(i, seed + 1) * 0.7 : 0.15, i ? (hs(i, seed + 2) - 0.5) * 0.9 : 0), s: i ? 0.45 + hs(i, seed + 3) * 0.35 : 0.75, d: i * 0.04 };
      m.renderOrder = 10; m.visible = false; m.frustumCulled = false; root.add(m); B.lobes.push(m); }
    B.flash = sprite('#fff1d0'); B.flash2 = sprite('#ff7a3a');
    B.ring = new T.Mesh(new T.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), ringMat()); B.ring.renderOrder = 11; B.ring.visible = false; root.add(B.ring);
    if (B.crater !== false) { B.rc = r * CR; B.D = Math.min(B.rc * 0.42, 9); B.Hr = B.rc * 0.11; blastsC.push(B); B.crMesh = craterMesh(B, seed); if (B.spare) B.pillar = pillarMesh(B, seed); }
    B.scorch = scorch(B.pos.x, B.pos.z, r * 0.8, seed, (x, z) => groundT(x, z, B.t0));
    // ground debris + dirt
    const gy = groundT(B.pos.x, B.pos.z, B.t0) + (B.crater !== false ? B.D * 0.5 : 0); const nd = Math.round(18 + r * 14);
    for (let i = 0; i < nd; i++) { const a = hs(i, seed + 9) * 6.283, d = hs(i, seed + 10) * r * 0.45, up = 0.55 + hs(i, seed + 11) * 0.65, sp = Math.sqrt((r * 1.4 + 4) * G / (2 * up)) * (0.35 + 0.65 * hs(i, seed + 12)) * Math.min(1.15, B.power); /* range <= ~1.4 r: no dirt hanging in the air for seconds */
      pieces.push({ t0: B.t0 + d / (r * 3), p: [B.pos.x + Math.cos(a) * d, gy + 0.1, B.pos.z + Math.sin(a) * d], v: [Math.cos(a) * sp, sp * up, Math.sin(a) * sp], s: (0.06 + hs(i, seed + 13) * 0.16) * (0.7 + r * 0.03), kind: 'dirt', hot: hs(i, seed + 14) < 0.12, seed: seed * 31 + i }); }
    // fires that keep burning, smoke column, dust ring
    if (B.fires) { const nf = Math.round(3 + r * 0.7); for (let i = 0; i < nf; i++) { const a = hs(i, seed + 20) * 6.283, d = Math.sqrt(hs(i, seed + 21)) * r * 0.75, x = B.pos.x + Math.cos(a) * d, z = B.pos.z + Math.sin(a) * d;
      flames.push({ p: [x, groundT(x, z, B.t0), z], s: (0.45 + hs(i, seed + 22) * 0.7) * (0.8 + r * 0.03), t0: B.t0 + 0.15 + d / (r * 3) + hs(i, seed + 23) * 0.3, t1: B.fireEnd ?? 1e9, seed: hs(i, seed + 24) * 100 }); } }
    if (B.smoke) { const np = Math.round(10 + r * 0.8); for (let i = 0; i < np; i++) puffs.push({ p: [B.pos.x + (hs(i, seed + 30) - 0.5) * r * 0.5, gy, B.pos.z + (hs(i, seed + 31) - 0.5) * r * 0.5], t0: B.t0 + 0.4, per: 4 + hs(i, seed + 32) * 2, ph: hs(i, seed + 33),
      s: 1.2 + r * 0.22, rise: 6 + r * 0.6, drift: [0.6, 0.15], mode: 0, dark: 0.12 + hs(i, seed + 34) * 0.08 }); }
    if (B.dust) { const nq = Math.round(12 + r * 1.2); for (let i = 0; i < nq; i++) { const a = (i / nq) * 6.283 + hs(i, seed + 40) * 0.3; puffs.push({ p: [B.pos.x, gy, B.pos.z], t0: B.t0 + 0.02, per: 2.6, ph: 0, s: 0.8 + r * 0.12, rise: 0.9,
      v: [Math.cos(a) * r * 1.1, Math.sin(a) * r * 1.1], mode: 1, dark: 0.38 + hs(i, seed + 41) * 0.12 }); } }
    blasts.push(B); return B; }
  // ---------- PROPS (splash victims) ----------
  function prop(obj, po = {}) { props.push({ obj, kind: po.kind ?? 'wood', mode: po.mode ?? 'shatter', n: po.n, fire: po.fire ?? true, colors: po.colors, tHit: Infinity, B: null, ...po }); return obj; }
  function char(obj, co) { chars.push({ obj, t: co.t, center: new T.Vector3(...co.center), size: co.size ?? [0.5, 1.8, 0.5], crumble: co.crumble ?? 0.55, ash: co.ash ?? 140, mats: null, blowDir: co.blowDir ?? [0, 0, 0] }); }
  // ---------- build ----------
  let chunkM, plankM, shardM, sparkM, flameM, puffM, NP = 0; const box = new T.Box3(), v3 = new T.Vector3(), cc = new T.Color();
  function build() {
    scene.updateMatrixWorld(true);
    for (const P of props) { box.setFromObject(P.obj); const c = box.getCenter(new T.Vector3()), sz = box.getSize(new T.Vector3()); P.c = c; P.sz = sz; const rad = Math.max(sz.x, sz.z) * 0.5;
      for (const B of blasts) { const d = Math.hypot(c.x - B.pos.x, c.z - B.pos.z); if (d - rad * 0.6 > B.r) continue; const th = B.t0 + Math.max(0, d - rad * 0.5) / (B.r * 3); if (th < P.tHit) { P.tHit = th; P.B = B; P.d = d; } }
      if (!P.B) continue; const B = P.B, cols = P.colors ?? KIND[P.kind] ?? KIND.wood; const vol = Math.max(0.05, sz.x * sz.y * sz.z); const n = P.n ?? Math.round(Math.min(260, 10 + vol * 26));
      if (P.mode === 'shatter') for (let i = 0; i < n; i++) { const s0 = P.seed ?? props.indexOf(P) * 13.7; const x = box.min.x + hs(i, s0 + 1) * sz.x, y = box.min.y + hs(i, s0 + 2) * sz.y, z = box.min.z + hs(i, s0 + 3) * sz.z;
        const dx = x - B.pos.x, dz = z - B.pos.z, dl = Math.hypot(dx, dz) + 0.3, f = Math.max(0.25, 1 - P.d / (B.r * 1.15)), sp = Math.min(Math.sqrt((B.r * 0.9 + 4) * G / 2.6), (6 + B.r * 0.7) * f * B.power * (0.5 + hs(i, s0 + 4))); /* capped: chunks land within ~r of the prop */
        const kind = P.kind === 'glass' ? 'glass' : (P.planks ?? (P.kind === 'wood' || P.kind === 'metal')) && hs(i, s0 + 9) < 0.55 ? 'plank' : 'chunk';
        pieces.push({ t0: P.tHit, p: [x, y, z], v: [dx / dl * sp + (hs(i, s0 + 5) - 0.5) * 2, sp * (0.35 + hs(i, s0 + 6) * 0.6) + 1.5, dz / dl * sp + (hs(i, s0 + 7) - 0.5) * 2], kind,
          s: Math.min(0.55, (0.05 + hs(i, s0 + 8) * 0.12) * Math.cbrt(vol) * 1.4 + 0.03) * (0.25 + 0.75 * hs(i, s0 + 11) ** 2.2), /* mostly small, a few big: reads as rubble */ col: cols[i % cols.length], hot: hs(i, s0 + 10) < 0.1, seed: s0 * 17 + i }); }
      if (P.fire) { const nf = Math.max(1, Math.round(Math.min(6, vol * 0.8))); for (let i = 0; i < nf; i++) { const x = c.x + (hs(i, 91 + P.c.x) - 0.5) * sz.x, z = c.z + (hs(i, 93 + P.c.z) - 0.5) * sz.z;
        flames.push({ p: [x, groundT(x, z, P.tHit), z], s: 0.5 + Math.min(1.4, Math.cbrt(vol) * 0.6), t0: P.tHit + 0.2, t1: B.fireEnd ?? 1e9, seed: hs(i, P.c.x) * 100 }); } } }
    // char victims -> ash
    for (const Ch of chars) { const n = Ch.ash; for (let i = 0; i < n; i++) { const s0 = Ch.center.x * 3.1 + i; const p = [Ch.center.x + (hs(i, s0) - 0.5) * Ch.size[0], Ch.center.y + (hs(i, s0 + 1) - 0.5) * Ch.size[1], Ch.center.z + (hs(i, s0 + 2) - 0.5) * Ch.size[2]];
      const bd = Ch.blowDir; pieces.push({ t0: Ch.t + Ch.crumble, p, v: [(hs(i, s0 + 3) - 0.5) * 1.6 + bd[0] * (0.5 + hs(i, s0 + 6)), hs(i, s0 + 4) * 1.2 + bd[1], (hs(i, s0 + 5) - 0.5) * 1.6 + bd[2] * (0.5 + hs(i, s0 + 6))], kind: 'chunk', s: 0.025 + hs(i, s0 + 7) * 0.05, col: KIND.ash[i % 3], hot: i % 5 === 0, seed: s0, ash: true }); }
      puffs.push({ p: [Ch.center.x, Ch.center.y - Ch.size[1] * 0.3, Ch.center.z], t0: Ch.t + Ch.crumble, per: 2.2, ph: 0, s: 0.9, rise: 1.6, v: [Ch.blowDir[0], Ch.blowDir[2]], mode: 1, dark: 0.18 }); }
    // ballistic landing solve (2 passes so the landing height uses the ground where it lands)
    for (const p of pieces) { let yg = groundT(p.p[0], p.p[2], p.t0); for (let k = 0; k < 3; k++) { const a = 0.5 * G, b = -p.v[1], c = yg + p.s * 0.35 - p.p[1]; const disc = b * b - 4 * a * c; let tl = disc > 0 ? (-b + Math.sqrt(disc)) / (2 * a) : 0.5; tl = Math.max(0.05, tl);
        p.tl = tl; p.xl = p.p[0] + p.v[0] * tl; p.zl = p.p[2] + p.v[2] * tl; yg = groundT(p.xl, p.zl, p.t0 + tl); }
      p.yl = yg + p.s * 0.32; p.ax = new T.Vector3(hs(p.seed, 1) - 0.5, hs(p.seed, 2) - 0.5, hs(p.seed, 3) - 0.5).normalize(); p.w = 4 + hs(p.seed, 4) * 12; }
    const mk = (geo, mat, list) => { const m = new T.InstancedMesh(geo, mat, Math.max(1, list.length)); m.count = list.length; m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; root.add(m);
      list.forEach((p, i) => m.setColorAt(i, cc.set(p.col ?? KIND.dirt[i % 3]))); if (m.instanceColor) m.instanceColor.needsUpdate = true; m.userData.list = list; return m; };
    const chunkGeo = new T.DodecahedronGeometry(1, 0); chunkGeo.scale(1, 0.7, 0.85); const plankGeo = new T.BoxGeometry(1, 0.22, 2.6); const shardGeo = new T.TetrahedronGeometry(1, 0); shardGeo.scale(1, 0.12, 1.3);
    const lit = (o2 = {}) => { const m = new T.MeshToonMaterial({ color: '#ffffff', ...o2 }); m.onBeforeCompile = (sh) => { sh.vertexShader = 'attribute float aHot; varying float vHot;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vHot = aHot;');
        sh.fragmentShader = 'varying float vHot;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += vec3(2.2, 0.55, 0.08) * vHot * vHot;'); }; m.customProgramCacheKey = () => 'debrisHot'; return m; };
    chunkM = mk(chunkGeo, lit(), pieces.filter((p) => p.kind === 'chunk' || p.kind === 'dirt')); plankM = mk(plankGeo, lit(), pieces.filter((p) => p.kind === 'plank'));
    shardM = mk(shardGeo, new T.MeshStandardMaterial({ color: '#ffffff', metalness: 0.2, roughness: 0.05, transparent: true, opacity: 0.75, envMapIntensity: 1.5 }), pieces.filter((p) => p.kind === 'glass'));
    for (const m of [chunkM, plankM]) m.geometry.setAttribute('aHot', new T.InstancedBufferAttribute(new Float32Array(Math.max(1, m.count)), 1));
    // flames + smoke puffs: instanced camera-facing quads, animated in the shader (pure in uTime)
    flameM = billboards(flames, FLAME_FS, true); puffM = billboards(puffs, PUFF_FS, false); NP = pieces.length; return api; }
  const FLAME_FS = `${N3} uniform float uTime; varying vec2 vUv; varying vec4 vD;
    void main(){ vec2 q = vUv; float x = (q.x - 0.5) * 2.; float age = uTime - vD.x;
      float n = lf(vec3(x * 1.8, q.y * 2.6 - uTime * 3.2, vD.z)), n2 = lf(vec3(x * 4.5, q.y * 5.5 - uTime * 6.5, vD.z + 7.));
      float w = 0.62 * pow(max(0., 1. - q.y), 0.65) + 0.04; float d = abs(x + (n - 0.5) * 0.9 * q.y);
      float shape = (1. - smoothstep(w * 0.45, w, d)) * smoothstep(0., 0.08, q.y);
      float t2 = shape * smoothstep(0.1, 0.6, n2 * 0.55 + (1. - q.y) * 0.85 - 0.15);
      float heat = t2 * (1.15 - q.y * 0.7) * (1. - d / max(w, 1e-3) * 0.5);
      vec3 c = mix(vec3(0.55, 0.05, 0.01), vec3(1.6, 0.35, 0.05), smoothstep(0.05, 0.4, heat)); c = mix(c, vec3(2.6, 1.3, 0.35), smoothstep(0.4, 0.75, heat)); c = mix(c, vec3(3., 2.4, 1.3), smoothstep(0.8, 1.05, heat));
      float a = smoothstep(0.02, 0.25, t2) * smoothstep(0., 0.3, age) * vD.y; if (a < 0.01) discard; gl_FragColor = vec4(c * a, a); }`;
  const PUFF_FS = `${N3} uniform float uTime; varying vec2 vUv; varying vec4 vD;
    #include <fog_pars_fragment>
    void main(){ vec2 q = (vUv - 0.5) * 2.; float n = lf(vec3(q * 1.6, vD.z)); float d = length(q) + (n - 0.5) * 0.7; float a = (1. - smoothstep(0.35, 0.95, d)) * vD.y; if (a < 0.01) discard;
      vec3 c = vec3(vD.w) * (0.75 + 0.5 * n) + vec3(0.9, 0.35, 0.08) * vD.x; gl_FragColor = vec4(c, a * 0.85);
      #include <fog_fragment>
    }`;
  function billboards(list, fs, flame) {
    const n = Math.max(1, list.length), geo = new T.InstancedBufferGeometry(); const q = new T.PlaneGeometry(1, 1).translate(0, flame ? 0.5 : 0, 0); geo.index = q.index; geo.attributes.position = q.attributes.position; geo.attributes.uv = q.attributes.uv;
    const A = new Float32Array(n * 4), B = new Float32Array(n * 4), V = new Float32Array(n * 4);
    list.forEach((f, i) => { A.set([f.p[0], f.p[1], f.p[2], f.s], i * 4); B.set(flame ? [f.t0, f.t1, f.seed, 0] : [f.t0, f.per, f.ph, f.mode], i * 4); V.set(flame ? [0, 0, 0, 0] : [f.v?.[0] ?? f.drift?.[0] ?? 0, f.v?.[1] ?? f.drift?.[1] ?? 0, f.rise, f.dark], i * 4); });
    geo.setAttribute('aP', new T.InstancedBufferAttribute(A, 4)); geo.setAttribute('aT', new T.InstancedBufferAttribute(B, 4)); geo.setAttribute('aV', new T.InstancedBufferAttribute(V, 4)); geo.instanceCount = list.length;
    const VS = `uniform float uTime; attribute vec4 aP, aT, aV; varying vec2 vUv; varying vec4 vD;
      #include <fog_pars_vertex>
      void main(){ vUv = uv; vec3 c = aP.xyz; float s = aP.w; vec3 R = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]); vec3 U = vec3(0., 1., 0.);
        ${flame ? `float age = uTime - aT.x; float on = step(0., age) * step(uTime, aT.y); float fl = 0.85 + 0.15 * sin(uTime * 13. + aT.z) + 0.1 * sin(uTime * 29. + aT.z * 3.);
          s *= on * smoothstep(0., 0.35, age) * fl; vD = vec4(aT.x, on, aT.z, 0.);`
        : `float age = uTime - aT.x; float k; float vis = step(0., age); vec3 off;
          if (aT.w < 0.5) { k = fract(age / aT.y + aT.z); off = vec3(aV.x * k * aV.z * 0.3, aV.z * k, aV.y * k * aV.z * 0.3); s *= 0.4 + 1.8 * k; vis *= smoothstep(0., 0.12, k) * (1. - smoothstep(0.55, 1., k)) * smoothstep(0., 1.5, age); }
          else { k = clamp(age / aT.y, 0., 1.); float e = 1. - pow(1. - k, 3.); off = vec3(aV.x * e, aV.z * e + 0.4 * s * k, aV.y * e); s *= 0.5 + 1.6 * e; vis *= (1. - smoothstep(0.35, 1., k)) * step(age, aT.y); }
          c += off; R = vec3(viewMatrix[0][0], viewMatrix[1][0], viewMatrix[2][0]); U = vec3(viewMatrix[0][1], viewMatrix[1][1], viewMatrix[2][1]);
          vD = vec4(aT.w < 0.5 ? (1. - k) * 0.35 : 0.08 * (1. - k), vis, aT.z * 37. + float(gl_InstanceID), aV.w);`}
        vec3 wp = c + R * position.x * s + U * position.y * s; vec4 mvPosition = viewMatrix * vec4(wp, 1.); gl_Position = projectionMatrix * mvPosition;
        #include <fog_vertex>
      }`;
    const m = new T.Mesh(geo, new T.ShaderMaterial({ uniforms: { ...FOG(), uTime: { value: 0 } }, vertexShader: VS, fragmentShader: fs, transparent: true, depthWrite: false, fog: !flame,
      blending: flame ? T.CustomBlending : T.NormalBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor }));
    m.frustumCulled = false; m.renderOrder = flame ? 12 : 13; root.add(m); return m; }
  // ---------- per frame ----------
  const M = new T.Matrix4(), Q = new T.Quaternion(), P = new T.Vector3(), S = new T.Vector3(), lights = [new T.PointLight('#ff7a3a', 0, 60, 1.4), new T.PointLight('#ff8a40', 0, 60, 1.4)]; lights.forEach((l) => root.add(l));
  const CH = C('#120d0a'), EMB = C('#ff5a1a');
  function update(t, cam) {
    for (const B of blasts) { const age = t - B.t0, on = age > 0; const r = B.r;
      B.lobes.forEach((m) => { const a = age - m.userData.d; m.visible = on && a > 0 && a < B.life * 1.6; if (!m.visible) return; const u = m.material.uniforms; u.uAge.value = a;
        const gr = 1 - Math.exp(-a * 5.5); const R = r * 0.42 * m.userData.s * (0.25 + 0.75 * gr) * (1 + a * 0.12); m.scale.setScalar(R);
        m.position.copy(B.pos).addScaledVector(m.userData.off, r * 0.6 * gr); m.position.y += r * 0.08 + a * r * 0.12 + R * 0.4; u.uOp.value = 1 - ss(B.life * 0.8, B.life * 1.6, a); });
      const fk = on ? Math.exp(-age * 9) : 0; B.flash.visible = B.flash2.visible = fk > 0.01; B.flash.position.copy(B.pos).setY(B.pos.y + r * 0.2); B.flash.scale.setScalar(r * 1.6 * (0.6 + 0.4 * fk)); B.flash.material.opacity = fk * 0.85;
      B.flash2.position.copy(B.flash.position); B.flash2.scale.setScalar(r * 2.6 * (1.2 - fk * 0.4)); B.flash2.material.opacity = fk * 0.4;
      const rk = on ? Math.min(1, age / (0.35 + r * 0.012)) : 0; B.ring.visible = on && rk < 1; B.ring.position.set(B.pos.x, ground(B.pos.x, B.pos.z) + 0.25, B.pos.z); B.ring.scale.setScalar(r * 1.5 * (1 - (1 - rk) ** 3)); B.ring.material.uniforms.uK.value = (1 - rk) ** 1.5;
      B.scorch.visible = on; B.scorch.material.uniforms.uAge.value = Math.max(0, age); if (B.crMesh) B.crMesh.visible = on; if (B.pillar) B.pillar.visible = on; }
    // lights: the two most recent active blasts, then lingering fire glow
    const act = blasts.filter((B) => t > B.t0).sort((a, b) => b.t0 - a.t0).slice(0, 2);
    lights.forEach((l, i) => { const B = act[i]; if (!B) { l.intensity = 0; return; } const age = t - B.t0; l.position.copy(B.pos).setY(B.pos.y + B.r * 0.35 + 1);
      l.distance = B.r * 6; l.intensity = (Math.exp(-age * 3) * 260 + (B.fires ? 30 * (0.85 + 0.15 * Math.sin(t * 9 + i)) : 0)) * (0.3 + B.r * 0.05); });
    // debris
    for (const m of [chunkM, plankM, shardM]) { if (!m) continue; const list = m.userData.list, hot = m.geometry.attributes.aHot;
      for (let i = 0; i < list.length; i++) { const p = list[i], dt = t - p.t0; if (dt < 0) { m.setMatrixAt(i, M.makeScale(0, 0, 0)); continue; }
        let x, y, z, ang; if (dt < p.tl) { x = p.p[0] + p.v[0] * dt; z = p.p[2] + p.v[2] * dt; y = p.p[1] + p.v[1] * dt - 0.5 * G * dt * dt; ang = p.w * dt; }
        else { const u = dt - p.tl, sl = 0.12 * (1 - Math.exp(-u * 5)); x = p.xl + p.v[0] * sl; z = p.zl + p.v[2] * sl; y = p.yl; ang = p.w * p.tl; }
        let sc = p.s; if (p.ash) sc *= 1 - ss(1.2, 3.2, dt) * 0.85; Q.setFromAxisAngle(p.ax, ang); m.setMatrixAt(i, M.compose(P.set(x, y, z), Q, S.setScalar(sc)));
        if (hot) hot.array[i] = p.hot ? Math.max(0, 1 - dt / 1.6) : 0; }
      m.instanceMatrix.needsUpdate = true; if (hot) hot.needsUpdate = true; }
    // props: hide at the shock front (debris takes over) or topple
    for (const P2 of props) { if (!P2.B) continue; const dt = t - P2.tHit;
      if (P2.mode === 'topple') { const o2 = P2.obj; o2.userData.r0 ??= o2.rotation.clone(); const k = dt > 0 ? Math.min(1, (dt / 0.9) ** 2) : 0; const dx = P2.c.x - P2.B.pos.x, dz = P2.c.z - P2.B.pos.z, dl = Math.hypot(dx, dz) || 1;
        o2.rotation.set(o2.userData.r0.x + (dz / dl) * k * 1.45, o2.userData.r0.y, o2.userData.r0.z - (dx / dl) * k * 1.45); }
      else P2.obj.visible = dt < 0; }
    // char victims: flash -> charcoal husk with ember cracks -> crumble
    for (const Ch of chars) { const dt = t - Ch.t; if (!Ch.mats) { Ch.mats = []; Ch.obj.traverse((m) => { if (!m.isMesh || !m.material) return; (Array.isArray(m.material) ? m.material : [m.material]).forEach((x) => { if (x.color && !Ch.mats.some((q) => q.m === x)) Ch.mats.push({ m: x, c: x.color.clone(), e: x.emissive?.clone() }); }); }); }
      const k = ss(0, 0.22, dt), em = dt > 0 ? (dt < 0.12 ? 3 : (0.6 + 0.4 * Math.sin(dt * 40)) * (1 - ss(0.1, Ch.crumble, dt)) * 1.4) : 0;
      for (const q of Ch.mats) { q.m.color.copy(q.c).lerp(CH, k); if (q.e) q.m.emissive.copy(q.e).lerp(EMB, Math.min(1, em)).multiplyScalar(Math.max(1, em)); }
      Ch.obj.visible = dt < Ch.crumble; }
    for (const m of [flameM, puffM]) if (m) m.material.uniforms.uTime.value = t;
  }
  function shake(t, camPos) { let s = 0; for (const B of blasts) { const age = t - B.t0; if (age < 0 || age > 2.5) continue; const d = camPos ? camPos.distanceTo(B.pos) : 10;
      s += B.r * 0.05 * B.power * Math.exp(-age * 4.5) * Math.min(1.5, (B.r * 3) / (d + 1)); } return Math.min(0.6, s); }
  // camera helper: add shake to a camera that was just placed (deterministic noise)
  function shakeCam(cam, t) { const a = shake(t, cam.position); if (a <= 1e-4) return; cam.position.x += Math.sin(t * 71) * Math.sin(t * 23) * a; cam.position.y += Math.sin(t * 59 + 1) * Math.sin(t * 31) * a * 0.8; cam.rotation.z += Math.sin(t * 47) * a * 0.06; }
  const api = { root, groundT, craterAt, beam, eyeBeams, blast, prop, char, build, update, shake, shakeCam, blasts, props, flames, pieces, puffs,
    burnZones: () => blasts.map((B) => [B.pos.x, B.pos.z, B.r, B.t0, ...(B.spare && B.crater !== false ? B.spare : [])]), fire: (p, s, t0, t1 = 1e9) => flames.push({ p, s, t0, t1, seed: hs(flames.length, 77) * 100 }) };
  return api;
}
