import * as THREE from 'three';
import { OrbitControls } from '../../vendor/three/controls/OrbitControls.js';
import { GLTFLoader } from '../../vendor/three/loaders/GLTFLoader.js';

const views = [
  {
    eye: [52, 39, 67], focus: [-5, 4, 4],
    text: 'Intorno al 1700 Verzi apparteneva alla podesteria genovese di Pietra. Le case seguono a grandi linee gli ingombri attuali. Volumi, aperture e campanile sono ipotesi ricostruttive.'
  },
  {
    eye: [16, 5, 10], focus: [-10, 7, -1],
    text: 'Nel 1624 Giovanni Ambrogio Paneri descrive Santa Maria delle Grazie su un poggio con un ampio sagrato. La chiesa aveva una navata, il coro a ponente e una Madonna col Bambino dipinta in facciata, qui evocata in forma stilizzata.'
  },
  {
    eye: [-90, 185, 347], focus: [-78, 0, 40],
    text: 'Il Nimbalto scorre a ovest di Borgata Chiesa. Il rilievo deriva dalle quote attuali, adattate sul poggio. Sentieri, coltivi, vegetazione e larghezza del torrente sono indicativi.'
  }
];
const status = document.querySelector('#status');
const buttons = document.querySelectorAll('footer button');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xd0e0df);
scene.fog = new THREE.FogExp2(0xd0e0df, 0.00115);
const camera = new THREE.PerspectiveCamera(43, 1, 0.25, 2200);
const canvas = document.querySelector('canvas');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true});
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const controls = new OrbitControls(camera, canvas);
controls.minDistance = 6;
controls.maxDistance = 510;
controls.maxPolarAngle = Math.PI * .485;
controls.enablePan = false;
scene.add(new THREE.HemisphereLight(0xfffaff, 0xe0d4c6, 1.42));
const sun = new THREE.DirectionalLight(0xfff0da, 2.85);
sun.position.set(95, 98, 36);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, {left:-106,right:106,top:106,bottom:-106,near:1,far:300});
sun.shadow.camera.updateProjectionMatrix();
sun.shadow.normalBias = .07;
scene.add(sun);

function render() {
  renderer.render(scene, camera);
}
function show(index) {
  const view = views[index];
  controls.target.fromArray(view.focus);
  camera.position.fromArray(view.eye);
  controls.update();
  document.querySelector('#info').textContent = view.text;
  buttons.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
  render();
}
function resize() {
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.6));
  renderer.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight;
  camera.fov = camera.aspect < 1 ? 64 : 43;
  camera.updateProjectionMatrix();
  render();
}
window.addEventListener('resize', resize);
controls.addEventListener('change', render);
buttons.forEach((button, i) => button.onclick = () => show(i));
resize();
show(0);
try {
  const model = await new GLTFLoader().loadAsync('data/verzi.glb');
  model.scene.traverse(obj => {
    if (!obj.isMesh) return;
    if (!obj.geometry.hasAttribute('normal')) obj.geometry.computeVertexNormals();
    obj.castShadow = obj.name !== 'Valle';
    obj.receiveShadow = true;
    obj.material.flatShading = obj.name !== 'Valle';
    if (obj.material.map) obj.material.map.anisotropy = 4;
  });
  scene.add(model.scene);
  render();
  renderer.shadowMap.autoUpdate = false;
  status.hidden = true;
} catch (error) {
  status.textContent = 'Impossibile caricare Verzi. Ricarica la pagina.';
  console.error(error);
}
