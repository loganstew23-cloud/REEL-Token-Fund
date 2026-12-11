// L11 sky: shader dome (zenith->horizon gradient, sun disc + Mie glow, horizon haze, two lit cloud layers that drift,
// stars + moon at night), matching sun (soft shadows that follow the action), hemisphere fill, PMREM env for reflections,
// and fog = horizon colour so the land fades into the sky (aerial perspective) instead of ending in a hard edge.
//   const sky = makeSky(THREE, scene, renderer, { preset: 'golden' });
//   per frame: sky.update(t, camera, focus /* Vector3 the shadows centre on */)
//   sky.set('dusk')  sky.sun (DirectionalLight)  sky.P (current preset colours, e.g. for water)
const VS = `varying vec3 vDir; void main(){ vDir = normalize((modelMatrix * vec4(position, 1.)).xyz - cameraPosition);
  vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.); gl_Position = p.xyww; }`;
export const NOISE_GLSL = `float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
  float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hh(i), hh(i + vec2(1., 0.)), f.x), mix(hh(i + vec2(0., 1.)), hh(i + vec2(1., 1.)), f.x), f.y); }
  float fbm(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 5; i++){ s += a * vn(p); p = p * 2.03 + vec2(1.7, 9.2); a *= .5; } return s; }`;
const FS = `uniform vec3 zen, hor, gnd, sunDir, sunCol, cloudCol, shadeCol; uniform float time, cover, night, sunSize; varying vec3 vDir;
  ${NOISE_GLSL}
  void main(){ vec3 d = normalize(vDir); float h = d.y; float cs = dot(d, sunDir);
    vec3 col = mix(hor, zen, pow(clamp(h, 0., 1.), 0.42));
    col = mix(col, gnd, smoothstep(0.0, -0.12, h));
    float haze = exp(-abs(h) * 9.); col += sunCol * haze * pow(max(cs, 0.), 3.) * 0.45;              // warm band under the sun
    col += sunCol * (pow(max(cs, 0.), 10.) * 0.35 + pow(max(cs, 0.), 90.) * 0.7);                      // Mie glow
    float disc = smoothstep(1. - sunSize, 1. - sunSize * 0.6, cs); col = mix(col, sunCol * 6., disc * (1. - night));
    // clouds: cumulus layer + high cirrus, projected on a dome-shaped plane, lit from the sun side
    if (h > -0.02) { vec2 uv = d.xz / (h + 0.12); vec2 w = vec2(time * 0.012, time * 0.004);
      float n = fbm(uv * 1.15 + w), dens = smoothstep(cover, cover + 0.28, n);
      float nl = fbm(uv * 1.15 + w + sunDir.xz * 0.06); float lit = clamp(1. - (nl - n) * 4.5, 0.35, 1.15);
      vec3 cc = mix(shadeCol, cloudCol, lit) + sunCol * pow(max(cs, 0.), 6.) * (1. - dens) * 0.9;
      float fade = smoothstep(-0.02, 0.18, h); col = mix(col, cc, dens * fade * 0.96);
      float ci = fbm(vec2(uv.x * 0.6, uv.y * 3.5) + w * 2.) ; float cir = smoothstep(0.55, 0.85, ci) * 0.35 * fade * (1. - dens);
      col = mix(col, cloudCol * 1.05, cir); }
    if (night > 0.) { vec3 sd = floor(d * 380.); float st = step(0.9965, fract(sin(dot(sd, vec3(12.9, 78.2, 37.7))) * 43758.5)); col += vec3(st) * night * smoothstep(0., 0.2, h) * 1.4;
      float moon = smoothstep(0.99955, 0.9997, dot(d, normalize(vec3(-0.5, 0.45, -0.7)))); col = mix(col, vec3(1.6, 1.55, 1.4), moon * night); }
    gl_FragColor = vec4(col, 1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;
// elev/azim in degrees; colours sRGB hex
export const SKY = {
  day: { zen: '#2c6fd8', hor: '#bfdcf5', gnd: '#8d9a86', sun: '#fff1d6', elev: 42, azim: -35, cover: 0.52, sunI: 3.0, hemiSky: '#cfe6ff', hemiGnd: '#5d6a3c', hemiI: 1.15, fog: [60, 900], night: 0, cloud: '#ffffff', shade: '#9fb0c8', exp: 1 },
  golden: { zen: '#3b63b0', hor: '#ffcf96', gnd: '#8a7a62', sun: '#ffb469', elev: 9, azim: -60, cover: 0.55, sunI: 2.6, hemiSky: '#ffd9b0', hemiGnd: '#5a4a32', hemiI: 0.95, fog: [50, 750], night: 0, cloud: '#fff0dc', shade: '#9a8aa0', exp: 1 },
  dusk: { zen: '#1d2a5c', hor: '#ff9a6a', gnd: '#4a3a40', sun: '#ff7a4a', elev: 2.5, azim: -70, cover: 0.58, sunI: 1.5, hemiSky: '#8a8ad0', hemiGnd: '#3a2a2a', hemiI: 0.75, fog: [40, 600], night: 0.25, cloud: '#ffb08a', shade: '#5a4a78', exp: 1 },
  night: { zen: '#040818', hor: '#1a2852', gnd: '#0a0e18', sun: '#9fb6ff', elev: 35, azim: 140, cover: 0.62, sunI: 0.45, hemiSky: '#4a5a9a', hemiGnd: '#10141e', hemiI: 0.45, fog: [30, 420], night: 1, cloud: '#3a4a7a', shade: '#121a30', exp: 1 },
  overcast: { zen: '#8a98a8', hor: '#c9d0d6', gnd: '#6a6e66', sun: '#f2f0ea', elev: 40, azim: -30, cover: 0.3, sunI: 1.2, hemiSky: '#d8dee4', hemiGnd: '#5a5e52', hemiI: 1.5, fog: [30, 500], night: 0, cloud: '#e4e8ec', shade: '#8a929e', exp: 1 },
};
export function sunVec(T, elev, azim) { const e = (elev * Math.PI) / 180, a = (azim * Math.PI) / 180; return new T.Vector3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)).normalize(); }
export function makeSky(T, scene, renderer, o = {}) {
  const C = (h) => new T.Color(h);
  const U = { zen: { value: C('#000') }, hor: { value: C('#000') }, gnd: { value: C('#000') }, sunDir: { value: new T.Vector3() }, sunCol: { value: C('#fff') }, cloudCol: { value: C('#fff') }, shadeCol: { value: C('#888') },
    time: { value: 0 }, cover: { value: 0.5 }, night: { value: 0 }, sunSize: { value: 0.00035 } };
  const dome = new T.Mesh(new T.SphereGeometry(1, 48, 24), new T.ShaderMaterial({ uniforms: U, vertexShader: VS, fragmentShader: FS, side: T.BackSide, depthWrite: false, depthTest: false, fog: false }));
  dome.scale.setScalar(o.radius ?? 4000); dome.renderOrder = -10; dome.frustumCulled = false; scene.add(dome);
  const sun = new T.DirectionalLight('#fff', 3); sun.castShadow = true; const sh = sun.shadow; sh.mapSize.set(o.shadowRes ?? 2048, o.shadowRes ?? 2048); sh.bias = -0.0004; sh.normalBias = 0.02; sh.radius = 3;
  const S = o.shadowSize ?? 18; Object.assign(sh.camera, { left: -S, right: S, top: S, bottom: -S, near: 1, far: 400 }); scene.add(sun, sun.target);
  const hemi = new T.HemisphereLight('#fff', '#444', 1); scene.add(hemi);
  scene.fog = new T.Fog('#fff', 60, 900);
  let envRT = null, P = null; const pm = new T.PMREMGenerator(renderer);
  const api = { dome, sun, hemi, U, get P() { return P; },
    set(name, extra = {}) { P = { ...(SKY[name] ?? SKY.day), ...extra }; U.zen.value.set(P.zen); U.hor.value.set(P.hor); U.gnd.value.set(P.gnd); U.sunCol.value.set(P.sun); U.cloudCol.value.set(P.cloud); U.shadeCol.value.set(P.shade);
      U.cover.value = P.cover; U.night.value = P.night; U.sunDir.value.copy(sunVec(T, P.elev, P.azim)); sun.color.set(P.sun); sun.intensity = P.sunI; hemi.color.set(P.hemiSky); hemi.groundColor.set(P.hemiGnd); hemi.intensity = P.hemiI;
      scene.fog.color.set(P.hor).lerp(C(P.sun), 0.12); scene.fog.near = P.fog[0]; scene.fog.far = P.fog[1];
      // env map from the dome alone (cheap, matches the sky): reflections in glass/water
      const es = new T.Scene(); const d2 = new T.Mesh(dome.geometry, dome.material); d2.scale.setScalar(100); es.add(d2); if (envRT) envRT.dispose(); envRT = pm.fromScene(es, 0, 0.1, 400); scene.environment = envRT.texture; scene.environmentIntensity = o.envI ?? 0.6;
      return api; },
    update(t, cam, focus) { U.time.value = t; if (cam) dome.position.copy(cam.position); const f = focus ?? cam?.position ?? new T.Vector3();
      const sd = U.sunDir.value, snap = 0.5; const fx = Math.round(f.x / snap) * snap, fz = Math.round(f.z / snap) * snap; // texel-snapped follow: no shadow shimmer
      sun.target.position.set(fx, f.y ?? 0, fz); sun.position.set(fx + sd.x * 150, (f.y ?? 0) + Math.max(0.12, sd.y) * 150, fz + sd.z * 150); } };
  api.set(o.preset ?? 'day'); return api;
}
