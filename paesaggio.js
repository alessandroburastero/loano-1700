import * as THREE from 'three';

const { smoothstep, lerp, clamp } = THREE.MathUtils;
const longitudeOrigin = 252.56;
const latitudeOrigin = 253.32;
const metresPerPixel = 54.86;

// Coordinate del modello ruotate di 55° rispetto agli assi est/nord.
function createElevation(grid) {
  return (x, z) => {
    const u = clamp(longitudeOrigin + (.574*x + .819*z)/metresPerPixel, 0, 510);
    const v = clamp(latitudeOrigin - (.819*x - .574*z)/metresPerPixel, 0, 510);
    const offset = Math.floor(v)*512 + Math.floor(u);
    const a = lerp(grid[offset], grid[offset+1], u%1);
    const b = lerp(grid[offset+512], grid[offset+513], u%1);
    return lerp(a, b, v%1) - 8;
  };
}

function river(z) {
  return z > 5 ? 191 + (z-5)*.084 : 191 + (z-5)*.463 + Math.sin(z*.023)*smoothstep(-z, 40, 350)*45;
}

function shore(x) {
  return 176 + x*.078 + Math.sin(x*.058)*1.3 + Math.sin(x*.19)*.55
    + smoothstep(Math.abs(x), 240, 950)*Math.sin(x*.004)*72;
}

function terrainHeight(elevation, x, z) {
  const d = Math.hypot(x,z);
  const inland = shore(x)-z;
  const bank = Math.abs(x-river(z));
  const beach = clamp(inland*.106-1.77, -6, 0);
  const stream = -3.2*(1-smoothstep(bank, 8, 12))*(1-smoothstep(-z, 190, 500));
  const hills = Math.max(0, elevation(x,z)) * smoothstep(d, 210, 900);
  return lerp(beach + stream + hills*smoothstep(inland, 10, 170), elevation(x,z), smoothstep(d, 1100, 2200));
}

// Campionamento fitto sul borgo e progressivamente più rado fino allo spartiacque.
function createGround(height, grass, sand, paving) {
  const axis = [0];
  for (let x=2; x<12500; x+=Math.max(2, (x-230)*.042)) axis.push(x);
  axis.unshift(...axis.slice(1).reverse().map(x => -x));
  const positions = [], indices = [], masks = [];
  for (const [j,z] of axis.entries()) {
    for (const [i,x] of axis.entries()) {
      const y = height(x,z);
      positions.push(x,y,z);
      const edge = Math.min(x+114+.06*z, 174-.043*z-x, 152+.08*x-z,
        z+69-Math.max((14-x)*.42,(x-14)*.45));
      const urban = smoothstep(edge, -2, 1);
      const sandiness = 1-smoothstep(shore(x)-z, 16, 26);
      masks.push(urban, sandiness, smoothstep(y, 30, 480));
      if (!i || !j) continue;
      const n = j*axis.length+i;
      indices.push(n-axis.length-1,n-1,n,n-axis.length-1,n,n-axis.length);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setIndex(indices);
  geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
  geo.setAttribute('color',new THREE.Float32BufferAttribute(masks,3));
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({vertexColors:true, roughness:1});
  mat.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, { grass: {value:grass}, sand: {value:sand}, paving: {value:paving} });
    shader.vertexShader = 'varying vec3 ground;\n'+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\n ground=position;');
    shader.fragmentShader = 'varying vec3 ground; uniform sampler2D grass, sand, paving;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
      vec2 uvG = ground.xz;
      vec3 base = texture2D(grass,uvG/9.).rgb;
      float variation = texture2D(grass,uvG/93.+.12*sin(uvG.yx/45.)).g;
      variation += .4 * (texture2D(grass,uvG.yx/243.).r-.3);
      vec3 lawn = base * vec3(.56,.93,.84) * (.58+variation*1.1);
      vec3 forest = mix(vec3(.054,.099,.063),vec3(.19,.28,.155),variation);
      lawn = mix(lawn,forest, max(vColor.b, smoothstep(170.,720.,length(uvG))));
      vec3 coast = texture2D(sand,uvG/6.).rgb * vec3(1.46,1.39,1.24);
      vec3 road = texture2D(paving,uvG/5.).rgb * vec3(1.45,1.21,.96);
      diffuseColor.rgb = mix(mix(lawn,coast,vColor.g),road,vColor.r);
    `);
  };
  const mesh = new THREE.Mesh(geo,mat);
  mesh.receiveShadow = true;
  return mesh;
}

function addTrees(scene,height,grass) {
  const random = () => THREE.MathUtils.seededRandom();
  THREE.MathUtils.seededRandom(1700);
  const trees = [];
  for (let i=0;i<15500;i++) {
    const radius = 30 + random()**1.65*1620;
    const theta = random()*Math.PI*2;
    const x = Math.cos(theta)*radius, z = Math.sin(theta)*radius;
    const inTown = x>-122 && x<180 && z>Math.max((14-x)*.42,(x-14)*.45)-76;
    if (inTown || z>shore(x)-28 || Math.abs(x-river(z))<15 || Math.abs(z+2)<12 && x<220 && x>165) continue;
    if (Math.sin(x*.065)+Math.cos(z*.051)<-.55 && random()<.84) continue;
    trees.push([x,height(x,z),z,5+random()*8]);
  }
  const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(.13,.25,1,5),new THREE.MeshStandardMaterial({color:0x594636}),trees.length);
  const leaf = new THREE.MeshStandardMaterial({map:grass,roughness:1,color:0x9bd5e1});
  const crown = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,0),leaf,trees.length*5);
  const obj = new THREE.Object3D();
  let count=0;
  for (const [x,y,z,h] of trees) {
    obj.position.set(x,y+.28*h,z);
    obj.scale.set(1,h*.65,1);
    obj.rotation.set(0,0,0);
    obj.updateMatrix();
    trunk.setMatrixAt(count/5,obj.matrix);
    const cypress = random()<.13;
    const tone = new THREE.Color().setHSL(.23+random()*.06,.24+random()*.18,.36+random()*.21);
    for(let i=0;i<5;i++) {
      const a=i*2.4;
      const spread=cypress ? .026 : .21;
      obj.position.set(x+h*spread*Math.cos(a), y+h*(cypress ? .38+i*.14 : .62+random()*.21), z+h*spread*Math.sin(a));
      const r=h*(cypress ? .12-i*.011 : .21+random()*.18);
      obj.scale.set(r,h*(cypress ? .27 : .22+random()*.13),r);
      obj.rotation.set(random()*.24,a,random()*.2);
      obj.updateMatrix();
      crown.setMatrixAt(count,obj.matrix);
      crown.setColorAt(count++,tone);
    }
  }
  crown.castShadow = crown.receiveShadow = true;
  scene.add(trunk,crown);
}

export async function landscape(scene,water) {
  const loader = new THREE.TextureLoader();
  const [buffer, sky, grass, sand, paving] = await Promise.all([
    fetch('./textures/rilievo.bin').then(response => response.arrayBuffer()),
    ...['cielo','grass_diff','sand','cobble'].map(name=>loader.loadAsync('./textures/'+name+'.jpg'))
  ]);
  for (const map of [grass,sand,paving]) {
    map.wrapS=map.wrapT=THREE.RepeatWrapping;
    map.colorSpace=THREE.SRGBColorSpace;
    map.anisotropy=4;
  }
  sky.mapping=THREE.EquirectangularReflectionMapping;
  sky.colorSpace=THREE.SRGBColorSpace;
  scene.background=sky;
  scene.backgroundIntensity=1.48;
  scene.backgroundRotation.y=1.9;
  scene.fog=new THREE.FogExp2(0xadbfc9,.00048);
  const elevation=createElevation(new Int16Array(buffer));
  const height=(x,z)=>terrainHeight(elevation,x,z);
  const sea=new THREE.Mesh(new THREE.PlaneGeometry(34000,34000),water);
  sea.rotation.x=-Math.PI/2;
  sea.position.y=-1.77;
  scene.add(sea,createGround(height,grass,sand,paving));
  addTrees(scene,height,grass);
}
