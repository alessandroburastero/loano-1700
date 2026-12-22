const places = [
  {
    name: 'Palazzo Doria', date: 'Secondo Cinquecento', point: [53, 25, -31],
    view: [-24, 5, 47],
    objects: ['PalazzoDoria', 'Torrepentagonale', 'Galleriadellatorre'],
    text: 'Il palazzo-fortezza fu la residenza di Giovanni Andrea Doria e Zenobia Del Carretto. Una galleria lo collega alla torre pentagonale.',
    source: 'https://catalogo.beniculturali.it/detail/ArchitecturalOrLandscapeHeritage/0700111607',
  },
  {
    name: 'San Giovanni Battista', date: '1633–1638', point: [-8, 39, 3],
    view: [47, 5, -12],
    objects: ['SanGiovanniBattista', 'Presbiterio'],
    text: 'La parrocchiale aveva una copertura a cuspide in ardesia. Il plastico ne propone una forma indicativa, anteriore alla cupola costruita dopo il terremoto del 1887.',
    source: 'https://catalogo.beniculturali.it/detail/ArchitecturalOrLandscapeHeritage/0700111605',
  },
  {
    name: 'Oratorio delle Cappe Turchine', date: '1661', point: [32, 16, 36],
    view: [-9, 10, -33],
    objects: ['OratoriodelleCappeTurchine', 'Campanile'],
    text: 'L’oratorio del Rosario sorse sul sito della precedente parrocchiale. Accanto si conserva la parte inferiore del vecchio campanile.',
    source: 'https://catalogo.beniculturali.it/detail/ArchitecturalOrLandscapeHeritage/0700111613',
  },
  {
    name: 'Casa Richeri', date: '1310', point: [4.5, 16, 113.5],
    view: [-11, 24, 27],
    objects: ['CasaRicheri'],
    text: 'Il portico a due arcate è ancora riconoscibile nei pressi di piazza Rocca. La posizione della casa nel plastico è indicativa.',
    source: 'https://www.comune.loano.sv.it/it/page/il-territorio',
  },
  {
    name: 'Porta Passorino', date: 'Cinta cinquecentesca', point: [-119, 10, 121],
    view: [-28, 8, 7],
    objects: ['PortaPassorino'],
    text: 'La porta chiudeva la strada di Mezzo verso ponente. La torretta dell’orologio venne aggiunta nel 1774.',
    source: 'https://www.visitloano.it/territorio/storia-e-cultura/',
  },
  {
    name: 'Giardino del Principe', date: 'Complesso di Palazzo Doria', point: [117, 8, -2],
    view: [-27, 24, 40],
    objects: ['GiardinodelPrincipe'],
    text: 'Il giardino faceva parte del complesso del palazzo. Il disegno delle aiuole nel plastico è ipotetico.',
    source: 'https://www.visitloano.it/territorio/storia-e-cultura/',
  },
  {
    name: 'Ponte di San Sebastiano', date: 'Ricostruito nel 1691', point: [191, 7, -2],
    view: [37, 14, 33],
    objects: ['PontediSanSebastiano'],
    text: 'Il ponte sul Nimbalto era visibile dalla Loggetta. Nel plastico la forma delle arcate è indicativa.',
    source: 'https://www.visitloano.it/territorio/storia-e-cultura/',
  },
];

const list = document.querySelector('#places');
const pins = document.querySelector('#pins');
const status = document.querySelector('#status');
const viewport = document.querySelector('.viewport');
const viewLabel = document.querySelector('#view-label');
let moveToPlace;
let activePlace = null;
const detail = document.querySelector('#detail');
const guide = document.querySelector('#guide');
const toggle = document.querySelector('#guide-toggle');
const closeCard = document.querySelector('#close');
let updateFraming;

function showGuide(open) {
  toggle.setAttribute('aria-expanded', open);
  guide.hidden = !open;
  detail.hidden = open || activePlace === null;
  updateFraming?.();
}

function dismiss() {
  activePlace = null;
  showGuide(false);
  for (const {button, pin} of places) {
    button.setAttribute('aria-pressed', false);
    pin.setAttribute('aria-pressed', false);
  }
}

toggle.onclick = () => showGuide(guide.hidden);
closeCard.onclick = () => {
  dismiss();
  toggle.focus();
};
document.querySelector('#prev').onclick = () => select((activePlace + places.length - 1) % places.length);
document.querySelector('#next').onclick = () => select((activePlace + 1) % places.length);
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  if (!guide.hidden) showGuide(false);
  else if (!detail.hidden) dismiss();
  else return;
  toggle.focus();
});

function select(index) {
  const fromGuide = !guide.hidden;
  activePlace = index;
  const place = places[index];
  document.querySelector('#date').textContent = place.date;
  document.querySelector('#place-name').textContent = place.name;
  document.querySelector('#description').textContent = place.text;
  document.querySelector('#reference').href = place.source;
  for (const [i, candidate] of places.entries()) {
    candidate.button.setAttribute('aria-pressed', i === index);
    candidate.pin.setAttribute('aria-pressed', i === index);
  }
  document.querySelector('#counter').textContent = (index + 1) + ' / ' + places.length;
  showGuide(false);
  detail.scrollTop = 0;
  if (fromGuide) closeCard.focus({preventScroll:true});
  moveToPlace?.(place);
}

for (const [index, place] of places.entries()) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'place';
  button.innerHTML = '<span class="number" aria-hidden="true"></span><span></span><span class="arrow" aria-hidden="true">↗</span>';
  button.children[0].textContent = index + 1;
  button.children[1].textContent = place.name;
  button.addEventListener('click', () => select(index));
  list.append(button);

  const pin = document.createElement('button');
  pin.type = 'button';
  pin.className = 'pin';
  pin.textContent = index + 1;
  pin.setAttribute('aria-label', place.name);

  pin.hidden = true;
  pin.addEventListener('click', () => select(index));
  pins.append(pin);
  Object.assign(place, { button, pin });
}
dismiss();

async function start() {
  const [THREE, { OrbitControls }, { GLTFLoader }, { styleModel }, { landscape }] = await Promise.all([
    import('three'),
    import('./vendor/three/controls/OrbitControls.js'),
    import('./vendor/three/loaders/GLTFLoader.js'),
    import('./materiali-loano.js'),
    import('./paesaggio.js'),
  ]);
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  } catch {
    status.textContent = 'WebGL non disponibile. Puoi consultare l’anteprima e le schede dei luoghi.';
    return;
  }

  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.02;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  const canvas = renderer.domElement;
  canvas.setAttribute('aria-label', 'Modello 3D di Loano. Usa le frecce per ruotare e i tasti più e meno per lo zoom.');
  canvas.tabIndex = 0;
  document.querySelector('#canvas-host').append(canvas);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight(0xe1efff, 0xb69b87, 1.38));
  const sun = new THREE.DirectionalLight(0xffdebb, 3.1);
  sun.position.set(-310, 204, 182);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -245, right: 245, top: 220, bottom: -240, far: 760 });
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.normalBias = .12;
  sun.shadow.bias = -.0002;
  scene.add(sun);

  const camera = new THREE.PerspectiveCamera(49, 1, .65, 26000);
  camera.position.set(-172, 435, 655);
  const controls = new OrbitControls(camera, canvas);
  controls.target.set(29, 0, 62);
  controls.maxDistance = 1320;
  controls.minDistance = 25;
  controls.maxPolarAngle = Math.PI * .48;
  controls.enablePan = false;
  controls.minPolarAngle = .001;

  const model = (await new GLTFLoader().loadAsync('./Loano.glb')).scene;
  const atmosphere = styleModel(THREE, renderer, model);
  await Promise.all([atmosphere.ready, landscape(scene, atmosphere.water)]);
  for (const object of model.children) {
    if (/^(Costa|Oliveti)/.test(object.name)) object.visible = false;
  }
  scene.add(model);
  renderer.shadowMap.needsUpdate = true;

  let width, height, transition;
  let isOverview = true;
  const projection = new THREE.Vector3();
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  function draw() {
    renderer.render(scene, camera);
    for (const place of places) {
      projection.fromArray(place.point).project(camera);
      place.pin.hidden = Math.abs(projection.x) > .95 || Math.abs(projection.y) > .9 || Math.abs(projection.z) > 1;
      place.pin.style.left = `${(projection.x + 1) * width / 2}px`;
      place.pin.style.top = `${(1 - projection.y) * height / 2}px`;
    }
  }

  function move(target, position) {
    transition = null;
    if (reducedMotion.matches) {
      controls.target.copy(target);
      camera.position.copy(position);
      controls.update();
      return;
    }
    const startTarget = controls.target.clone();
    const startPosition = camera.position.clone();
    const startTime = performance.now();
    const step = (now) => {
      if (transition !== step) return;
      const t = Math.min(1, (now - startTime) / 550);
      const ease = 1 - (1 - t) ** 3;
      controls.target.lerpVectors(startTarget, target, ease);
      camera.position.lerpVectors(startPosition, position, ease);
      controls.update();
      if (t < 1) requestAnimationFrame(step);
      else transition = null;
    };
    transition = step;
    requestAnimationFrame(step);
  }

  function overview() {
    isOverview = true;
    viewLabel.textContent = 'BORGO DI DENTRO';
    const target = new THREE.Vector3(29, 6, 79);
    const offset = new THREE.Vector3(-117, 86, 279).multiplyScalar(Math.max(.96, 1.47 / camera.aspect));
    move(target, offset.add(target));
  }

  moveToPlace = (place) => {
    isOverview = false;
    viewLabel.textContent = place.name.toLocaleUpperCase('it');
    const target = new THREE.Vector3(place.point[0], place.point[1] * .46, place.point[2]);
    const offset = new THREE.Vector3(...place.view).multiplyScalar(Math.max(1, 1.15/camera.aspect));
    move(target, target.clone().add(offset));
  };

  function zoom(factor) {
    isOverview = false;
    transition = null;
    const distance = THREE.MathUtils.clamp(controls.getDistance() * factor, controls.minDistance, controls.maxDistance);
    camera.position.sub(controls.target).setLength(distance).add(controls.target);
    controls.update();
    draw();
  }

  document.querySelector('#zoom-in').onclick = () => zoom(.8);
  document.querySelector('#zoom-out').onclick = () => zoom(1.25);
  document.querySelector('#reset').onclick = () => {
    dismiss();
    overview();
  };
  document.querySelector('#north').onclick = () => {
    dismiss();
    isOverview = false;
    viewLabel.textContent = 'NORD ↑';
    // The local X axis follows the coast at 55 degrees from east.
    const center = new THREE.Vector3(35, 0, 57);
    const altitude = Math.max(610, 610 / camera.aspect);
    move(center, center.clone().add(new THREE.Vector3(-.819, altitude, .574)));
  };
  controls.addEventListener('start', () => {
    transition = null;
    isOverview = false;
  });
  controls.addEventListener('change', () => {
    if (!transition && viewLabel.textContent === 'NORD ↑' && controls.getPolarAngle() > .02) {
      viewLabel.textContent = 'BORGO DI DENTRO';
    }
    draw();
  });

  canvas.addEventListener('keydown', (event) => {
    if (['+', '=', '-'].includes(event.key)) {
      event.preventDefault();
      zoom(event.key === '-' ? 1.25 : .8);
      return;
    }
    const delta = { ArrowLeft: [-.12, 0], ArrowRight: [.12, 0], ArrowUp: [0, -.12], ArrowDown: [0, .12] }[event.key];
    if (!delta) return;
    event.preventDefault();
    transition = null;
    isOverview = false;
    const spherical = new THREE.Spherical().setFromVector3(camera.position.clone().sub(controls.target));
    spherical.theta += delta[0];
    spherical.phi += delta[1];
    camera.position.setFromSpherical(spherical.makeSafe()).add(controls.target);
    controls.update();
    draw();
  });

  // Distinguishes a click on a monument from a drag to orbit.
  let startPoint;
  const raycaster = new THREE.Raycaster();
  canvas.addEventListener('pointerdown', (event) => {
    if (!guide.hidden) showGuide(false);
    startPoint = [event.clientX, event.clientY];
  });
  canvas.addEventListener('pointerup', (event) => {
    if (!startPoint || event.button !== 0 || Math.hypot(event.clientX - startPoint[0], event.clientY - startPoint[1]) > 5) return;
    const bounds = canvas.getBoundingClientRect();
    raycaster.setFromCamera(new THREE.Vector2(
      2 * (event.clientX - bounds.left) / bounds.width - 1,
      1 - 2 * (event.clientY - bounds.top) / bounds.height,
    ), camera);
    const hit = raycaster.intersectObjects(model.children.filter(item => item.visible && !item.isInstancedMesh))[0];
    for (let object = hit?.object; object && object !== model; object = object.parent) {
      const index = places.findIndex((place) => place.objects.some((prefix) => object.name.replaceAll('_', '').startsWith(prefix)));
      if (index >= 0) {
        select(index);
        break;
      }
    }
  });

  updateFraming = () => {
    if (!detail.hidden && width <= 760 && height > 550) {
      camera.setViewOffset(width, height, 0, height * .14, width, height);
    } else {
      camera.clearViewOffset();
    }
    draw();
  };

  function resize() {
    width = viewport.clientWidth;
    height = viewport.clientHeight;
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
    updateFraming();
  }
  resize();
  new ResizeObserver(() => {
    const changed = width !== viewport.clientWidth || height !== viewport.clientHeight;
    if (!changed) return;
    resize();
    if (isOverview) overview();
  }).observe(viewport);
  viewport.classList.add('ready');
  status.hidden = true;
  let lastWaterFrame = 0;
  renderer.setAnimationLoop((now) => {
    if (reducedMotion.matches || document.hidden || now - lastWaterFrame < 33) return;
    lastWaterFrame = now;
    atmosphere.time.value = now * .001;
    if (!transition) renderer.render(scene, camera);
  });
  if (activePlace === null) overview();
  else moveToPlace(places[activePlace]);
}

if (location.protocol === 'file:') {
  status.textContent = 'Apri la pagina tramite un server locale per esplorare il modello 3D.';
} else {
  start().catch((error) => {
    console.error(error);
    status.textContent = 'Il modello 3D non si è caricato. L’anteprima e le schede sono disponibili.';
  });
}
