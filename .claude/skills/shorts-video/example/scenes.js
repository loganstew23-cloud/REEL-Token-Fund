// Example project. A project folder holds scenes.js (+ optional words.json, models).
export const duration = 6;
export const vo = [
  { t: 0.2, text: 'This tiny cube' },
  { t: 1.6, text: 'just broke the internet.' },
  { t: 3.4, text: 'Here is how it happened!' },
];
export const shots = [
  { start: 0, end: 2, move: 'push', from: { pos: [0, 1, 6], look: [0, 0.5, 0] }, to: { pos: [0, 0.8, 3.5], look: [0, 0.5, 0] } }, // hook: subject alone
  { start: 2, end: 2.6, move: 'swoosh', from: { pos: [0, 0.8, 3.5], look: [0, 0.5, 0] }, to: { pos: [4, 1.5, 1], look: [2, 0.5, 0] } },
  { start: 2.6, end: 4.5, move: 'static', from: { pos: [4, 1.5, 1], look: [2, 0.5, 0] } },
  { start: 4.5, end: 6, move: 'shake', amount: 0.1, from: { pos: [4, 1.5, 1], look: [2, 0.5, 0] } },
];
let cube;
export function setup({ THREE, scene }) {
  scene.background = new THREE.Color('#1b1f3b');
  scene.add(new THREE.HemisphereLight('#ffffff', '#334', 1.5));
  const d = new THREE.DirectionalLight('#ffd7a8', 2); d.position.set(3, 5, 4); scene.add(d);
  cube = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: '#ff5fa2' }));
  cube.position.y = 0.5; scene.add(cube);
  const pal = new THREE.Mesh(new THREE.SphereGeometry(0.5), new THREE.MeshStandardMaterial({ color: '#3ec1d3' }));
  pal.position.set(2.5, 0.5, -0.5); scene.add(pal);
  scene.add(new THREE.Mesh(new THREE.PlaneGeometry(30, 30).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#2b2f55' })));
}
export function update(t) { cube.rotation.y = t * 0.8; }
