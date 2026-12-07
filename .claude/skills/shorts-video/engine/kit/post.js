// Post pipeline (L8): two scene render targets -> composite (iris-wipe transition + zoom blur, gravitational lens,
// shockwave ripple, Einstein ring) -> Unreal bloom -> grade (vignette, saturation, chromatic aberration) -> output.
// Use from a scene's `export function render(ctx, t)`; main.js calls it instead of renderer.render when present.
//   const post = makePost(THREE, renderer, { bloom: 0.5 });
//   post.frame({ drawA: () => renderer.render(scene, camA), drawB: mix < 1 ? () => ... : null, mix, lens, shock, blur, ca, bloom })
// lens = [x, y, rs, k] (uv; rs in screen-height units), shock = [x, y, radius, amp].
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const VS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`;
const COMP = {
  uniforms: { tDiffuse: { value: null }, tA: { value: null }, tB: { value: null }, mixK: { value: 1 }, aspect: { value: 1080 / 1920 },
    lens: { value: [0, 0, 0, 0] }, lens2: { value: [0, 0, 0, 0] }, shock: { value: [0, 0, 0, 0] }, blur: { value: 0 } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tA, tB; uniform float mixK, aspect, blur; uniform vec4 lens, lens2, shock; varying vec2 vUv;
  vec2 bend(vec2 uv, vec4 L, inout float ring){ if (L.w <= 0.) return uv; vec2 d = uv - L.xy; d.x *= aspect; float r = length(d) + 1e-5;
    float rs = L.z; float def = L.w * rs * rs / max(r, rs * 0.75); ring += exp(-pow((r - rs * 1.25) / (rs * 0.07), 2.)) * L.w;
    vec2 n = d / r; n.x /= aspect; return uv - n * def; }
  vec3 zsample(sampler2D t, vec2 uv, float b){ if (b < 0.001) return texture2D(t, uv).rgb; vec3 c = vec3(0.); vec2 dir = uv - 0.5;
    for (int i = 0; i < 10; i++) c += texture2D(t, uv - dir * b * float(i) / 10.).rgb; return c / 10.; }
  void main(){ float ring = 0.; vec2 uv = bend(vUv, lens, ring); uv = bend(uv, lens2, ring);
    if (shock.w > 0.) { vec2 d = uv - shock.xy; d.x *= aspect; float r = length(d) + 1e-5; float w = exp(-pow((r - shock.z) / 0.035, 2.)); vec2 n = d / r; n.x /= aspect; uv -= n * w * shock.w; }
    float tb = mixK < 1. ? sin(3.14159 * mixK) * 0.12 : 0.;
    vec3 a = zsample(tA, uv, blur + tb); a += vec3(0.75, 0.88, 1.) * ring * 0.55;
    if (mixK < 1.) { vec3 b = zsample(tB, vUv, tb * 1.5); float dist = length(vec2((vUv.x - 0.5) * aspect, vUv.y - 0.5));
      float R = mixK * 0.8; float m = 1. - smoothstep(R - 0.1, R, dist); float edge = exp(-pow((dist - R + 0.05) / 0.03, 2.)) * sin(3.14159 * mixK);
      a = mix(b, a, m) + vec3(1., 0.95, 0.85) * edge * 0.45; }
    gl_FragColor = vec4(min(a, vec3(1.0)), 1.); }`,
};
const GRADE = {
  uniforms: { tDiffuse: { value: null }, ca: { value: 0 }, vig: { value: 0.28 }, sat: { value: 1.08 }, aspect: { value: 1080 / 1920 } },
  vertexShader: VS,
  fragmentShader: `uniform sampler2D tDiffuse; uniform float ca, vig, sat, aspect; varying vec2 vUv;
  void main(){ vec2 d = vUv - 0.5; vec3 c;
    if (ca > 0.) { c = vec3(texture2D(tDiffuse, vUv + d * ca).r, texture2D(tDiffuse, vUv).g, texture2D(tDiffuse, vUv - d * ca).b); } else c = texture2D(tDiffuse, vUv).rgb;
    float l = dot(c, vec3(0.299, 0.587, 0.114)); c = mix(vec3(l), c, sat);
    c *= 1. - vig * smoothstep(0.35, 0.85, length(d * vec2(aspect / 0.5625, 1.) * 1.25));
    gl_FragColor = vec4(c, 1.); }`,
};

export function makePost(T, renderer, o = {}) {
  const size = renderer.getSize(new T.Vector2()); const pr = o.pr ?? 1; const W = Math.round(size.x * pr), H = Math.round(size.y * pr);
  const rt = () => new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, samples: o.samples ?? 4 });
  const rtA = rt(), rtB = rt();
  const composer = new EffectComposer(renderer); composer.setPixelRatio(1); composer.setSize(W, H); if (pr !== 1) { renderer.setPixelRatio(pr); renderer.setSize(size.x, size.y); composer.setSize(W, H); }
  const comp = new ShaderPass(COMP); comp.uniforms.tA.value = rtA.texture; comp.uniforms.tB.value = rtB.texture; composer.addPass(comp);
  const bloom = new UnrealBloomPass(new T.Vector2(W / 2, H / 2), o.bloom ?? 0.5, o.radius ?? 0.45, o.threshold ?? 0.82); composer.addPass(bloom);
  const grade = new ShaderPass(GRADE); composer.addPass(grade); composer.addPass(new OutputPass());
  return { rtA, rtB, composer, comp, bloom, grade,
    frame({ drawA, drawB = null, mix = 1, lens = [0, 0, 0, 0], lens2 = [0, 0, 0, 0], shock = [0, 0, 0, 0], blur = 0, ca = 0, bloom: bs, threshold, vig, sat }) {
      renderer.setRenderTarget(rtA); renderer.clear(); drawA();
      if (drawB && mix < 1) { renderer.setRenderTarget(rtB); renderer.clear(); drawB(); }
      renderer.setRenderTarget(null);
      const u = comp.uniforms; u.mixK.value = drawB ? mix : 1; u.lens.value = lens; u.lens2.value = lens2; u.shock.value = shock; u.blur.value = blur;
      if (bs != null) bloom.strength = bs; if (threshold != null) bloom.threshold = threshold;
      grade.uniforms.ca.value = ca; if (vig != null) grade.uniforms.vig.value = vig; if (sat != null) grade.uniforms.sat.value = sat;
      composer.render();
    } };
}
// screen position (uv, y up) and projected radius (screen-height units) of a world-space sphere
export function screenOf(T, cam, worldPos, radius = 0) {
  const v = worldPos.clone().project(cam); const d = cam.position.distanceTo(worldPos);
  const rs = radius / (d * Math.tan(T.MathUtils.degToRad(cam.fov / 2))) / 2;
  return { x: v.x * 0.5 + 0.5, y: v.y * 0.5 + 0.5, rs, front: v.z < 1 && d > 0 };
}
