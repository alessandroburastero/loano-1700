const surfaces = [
  { file: 'plaster', size: 2.8, strength: .32, names: 'ead3aa ffedca ddd7bc e6b28b dfb887 e5a078 edbb69 ce7758 f8cd85 eabc91 efd9ac d88d68 e0b988' },
  { file: 'stone', size: 3.2, strength: .46, names: 'b8a48c b69a7b ae8663' },
  { file: 'roof', size: 3.6, strength: .48, names: '887262 96513e b95334 ce6846 d1754b ac4d36' },
  { file: 'sand', size: 5, strength: .32, names: 'efcf98' },
  { file: 'cobble', size: 3.5, strength: .3, names: 'dec9a7 eed7ab' },
];

function applySurface(material, texture, normal, { file, size, strength }) {
  // The GLB has no UVs. Blend three projections in world space so scale
  // stays consistent on rotated buildings, pitched roofs and street surfaces.
  material.onBeforeCompile = (shader) => {
    shader.uniforms.surfaceTexture = { value: texture };
    shader.uniforms.detailNormal = { value: normal };
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 surfacePoint;')
      .replace('#include <project_vertex>', 'surfacePoint = (modelMatrix * vec4(transformed, 1.0)).xyz;\n#include <project_vertex>');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 surfacePoint;\nuniform sampler2D surfaceTexture, detailNormal;')
      .replace('#include <map_fragment>', `
        #include <map_fragment>
        vec3 weights = abs(cross(dFdx(surfacePoint), dFdy(surfacePoint)));
        weights /= max(weights.x + weights.y + weights.z, 1e-8);
        vec3 p = surfacePoint / ${size.toFixed(2)};
        float textureTone = dot(weights, vec3(
          texture2D(surfaceTexture, p.zy).r,
          texture2D(surfaceTexture, p.xz).r,
          texture2D(surfaceTexture, p.xy).r
        ));
        float age = texture2D(surfaceTexture,p.xy*.31+p.z*.2).r;
        float contact = mix(.44,1.,smoothstep(0.,3.8,surfacePoint.y));
        float patina = texture2D(surfaceTexture,p.xz*.19+p.y*.032).g;
        diffuseColor.rgb *= mix(.64,1.12,smoothstep(.15,.7,patina));
        diffuseColor.rgb *= mix(1.,textureTone*1.48,${Math.min(1,strength*2).toFixed(2)}) * (.74+.46*age) * contact;
      `)
      .replace('#include <normal_fragment_maps>', `
        #include <normal_fragment_maps>
        ${normal ? `vec3 facets = texture2D(detailNormal,p.xz).xyz*2.-1.;
        vec2 side = texture2D(detailNormal,vec2(p.x+p.z,p.y)).xy*2.-1.;
        vec3 relief = vec3(side.x*weights.z + facets.x*weights.y,side.y*(1.-weights.y),side.x*weights.x+facets.y*weights.y);
        normal=normalize(normal+mat3(viewMatrix)*relief*.72);` : ''}
      `);
  };
  material.customProgramCacheKey = () => file;
}

function createWater(THREE, time) {
  return new THREE.ShaderMaterial({
    uniforms: { time },
    vertexShader: `
      varying vec3 waterPoint;
      void main() {
        vec4 world = modelMatrix * vec4(position, 1.0);
        waterPoint = world.xyz;
        gl_Position = projectionMatrix * viewMatrix * world;
      }
    `,
    fragmentShader: `
      uniform float time;
      varying vec3 waterPoint;

      float hash(vec2 p) {
        vec3 v = fract(vec3(p.xyx)*.1031);
        v += dot(v,v.yzx+33.33);
        return fract((v.x+v.y)*v.z);
      }
      float noise2(vec2 p) {
        vec2 i=floor(p), f=fract(p);
        f=f*f*(3.-2.*f);
        return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
      }
      float wave(vec2 point, vec2 direction, float length, float speed) {
        return dot(point, direction) * (6.28318 / length) + time * speed;
      }

      void main() {
        vec2 p = waterPoint.xz;
        // Distance from the beach edge in the Blender generator.
        float coast=176.+p.x*.078+sin(p.x*.058)*1.3+sin(p.x*.19)*.55+smoothstep(240.,950.,abs(p.x))*sin(p.x*.004)*72.;
        float distanceToBeach=p.y-coast;
        float chop=noise2(p*.61+time*vec2(.31,.44))+.52*noise2(p*1.82-time*.32);
        p+=chop*.57+noise2(p*.11)*2.1;
        float openSea = smoothstep(-16.0, 0.0, distanceToBeach);
        float depth = max(distanceToBeach, 0.0);
        float longWave = wave(p, vec2(.15, .99), 11.0, 1.48);
        float crossWave = wave(p, vec2(.64, .77), 5.2, 2.05);
        float ripples = wave(p, vec2(-.82, .57), 1.9, 3.1);

        vec3 normal = normalize(vec3(
          .047 * cos(crossWave) + .021 * cos(ripples),
          1.0,
          .093 * cos(longWave) + .041 * cos(crossWave) - .019 * cos(ripples)
        ));
        vec3 viewDirection = normalize(cameraPosition - waterPoint);
        float fresnel = .035 + .78 * pow(1.0 - clamp(dot(viewDirection, normal), 0.0, 1.0), 5.0);
        vec3 shallow = vec3(.084, .34, .27);
        vec3 deep = vec3(.006, .072, .127);
        vec3 body = mix(shallow, deep, smoothstep(0.0, 63.0, depth));
        body = mix(vec3(.041, .23, .21), body, openSea);
        body *= 1.0 + .045 * sin(longWave) + .045 * sin(crossWave);
        vec3 reflectSky = vec3(.39, .55, .65);
        vec3 halfVector = normalize(viewDirection + normalize(vec3(-.57, .81, .22)));
        float glint = pow(max(dot(normal, halfVector), 0.0), 95.0);
        float haze=smoothstep(400.,5300.,length(cameraPosition-waterPoint));
        float skyShimmer = smoothstep(.96,1.29,chop)*smoothstep(.12,.95,sin(crossWave+longWave));
        vec3 color=mix(body,reflectSky,fresnel)+glint*vec3(.36,.31,.23)+skyShimmer*vec3(.21,.23,.22);
        color*=.78+.29*chop;
        color=mix(color,vec3(.49,.61,.68),haze);

        float crest = sin(depth * .94 + time * 1.48 + .42 * sin(p.x * .27) + .32 * chop);
        float lace = smoothstep(.25,1.12,chop+sin(depth*.8+time*1.1)*.18);
        float gaps = smoothstep(-.5, .82, sin(p.x * .61 + sin(p.y * 1.7)) + .3 * sin(p.x * 2.7));
        float foam = smoothstep(.86, .995, crest) * gaps * (1.0 - smoothstep(.1, 13.0, depth));
        foam *= openSea * smoothstep(0.0, 1.1, depth);
        color = mix(color, vec3(.66, .76, .68), max(foam*.9,(1.-smoothstep(.0,4.2,depth))*openSea*lace*.86));
        color *= mix(.8, 1.0, smoothstep(-2.0, -1.78, waterPoint.y));

        gl_FragColor = vec4(color, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  });
}

export function styleModel(THREE, renderer, model) {
  const materials = new Map();
  model.traverse((object) => {
    if (!object.isMesh) return;
    object.castShadow = true;
    object.receiveShadow = true;
    for (const material of Array.isArray(object.material) ? object.material : [object.material]) {
      materials.set(material.name, material);
    }
  });

  details(THREE, model);
  const loader = new THREE.TextureLoader();
  const ready = Promise.allSettled(surfaces.map(async (surface) => {
    const texture = await loader.loadAsync('./textures/'+surface.file+'.jpg');
    const normal = ['roof','stone','cobble'].includes(surface.file)
      ? await loader.loadAsync('./textures/'+surface.file+'_nor.jpg') : null;
    if (normal) normal.wrapS = normal.wrapT = THREE.RepeatWrapping;
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.anisotropy = Math.min(renderer.capabilities.getMaxAnisotropy(), 4);
    for (const name of surface.names.split(' ')) {
      const material = materials.get(name);
      if (!material) continue;
      material.color.lerp(new THREE.Color(0xb1937b),surface.file==='plaster' ? .31 : .12);
      applySurface(material, texture, normal, surface);
      material.needsUpdate = true;
    }
  }));

  const glass=materials.get('243839');
  glass.roughness=.29;
  glass.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec3 pane;\n'+shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\npane=(modelMatrix*vec4(position,1.)).xyz;');
    shader.fragmentShader='varying vec3 pane;\n'+shader.fragmentShader.replace('#include <emissivemap_fragment>',`
      vec2 tint=vec2(pane.x+pane.z,pane.y);
      float warmth=fract(sin(dot(floor(tint*.42),vec2(53.3,17.1)))*235.11);
      float light=smoothstep(.70,.97,warmth);
      float angle=1.-abs(dot(normalize(vViewPosition),normal));
      totalEmissiveRadiance += vec3(.034,.063,.071)*(.26+angle) + vec3(.087,.043,.012)*light;
    `);
  };
  const shutters=materials.get('306458');
  shutters.onBeforeCompile=shader=>{
    shader.vertexShader='varying float level;\n'+shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nlevel=position.y;');
    shader.fragmentShader='varying float level;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
      diffuseColor.rgb *= .74 + .24*cos(level*62.)*(1.-smoothstep(.01,.08,fwidth(level)));
    `);
  };
  const time = { value: 0 };
  const water = createWater(THREE, time);
  return { time, ready, water };
}

// Gli infissi seguono i quattro vertici di ciascun vano esportato da Blender.
function details(THREE, model) {
  model.updateMatrixWorld(true);
  const elements = [];
  const point = new THREE.Vector3();
  const box = (center, width, height, depth, angle, color) => {
    const matrix = new THREE.Matrix4().makeRotationY(angle);
    matrix.scale(new THREE.Vector3(width,height,depth));
    matrix.setPosition(center);
    elements.push({matrix,color});
  };
  model.traverse(mesh => {
    if (!mesh.isMesh) return;
    const geo = mesh.geometry;
    const positions = geo.attributes.position;
    if (mesh.material.name === '243839') {
      for (let i=0;i<positions.count;i+=4) {
        const bounds = new THREE.Box3();
        for (let k=i;k<i+4;k++) bounds.expandByPoint(point.fromBufferAttribute(positions,k));
        const size = bounds.getSize(new THREE.Vector3());
        const width = Math.hypot(size.x,size.z);
        if (width<.6 || width>4 || size.y<.75 || size.y>5) continue;
        const center = bounds.getCenter(new THREE.Vector3()).applyMatrix4(mesh.matrixWorld);
        const normal = point.fromBufferAttribute(geo.attributes.normal,i).transformDirection(mesh.matrixWorld);
        const angle = Math.atan2(normal.x,normal.z);
        center.addScaledVector(normal,.025);
        box(center,.052,size.y,.07,angle,0x765741);
        box(center,width,.048,.07,angle,0x765741);
        center.y -= size.y*.5;
        box(center,width+.35,.105,.36,angle,0xb7a58d);
      }
    }
    if (!mesh.parent.name.startsWith('Casa_del_borgo') || !surfaces[2].names.split(' ').includes(mesh.material.name)) return;
    const peak = new THREE.Vector3(0,-Infinity,0);
    for(let i=0;i<positions.count;i++) {
      point.fromBufferAttribute(positions,i);
      if (point.y>peak.y) peak.copy(point);
    }
    peak.applyMatrix4(mesh.matrixWorld);
    if (Math.sin(peak.x*47)<-.45) return;
    peak.y+=.52;
    box(peak,.6,1.7,.73,0,0xc0a084);
    peak.y+=.89;
    box(peak,.68,.22,.79,0,0x48322a);
    peak.y+=.2;
    box(peak,.88,.18,.95,0,0xad6a48);
  });
  const result = new THREE.InstancedMesh(new THREE.BoxGeometry(),new THREE.MeshStandardMaterial(),elements.length);
  elements.forEach(({matrix,color},i)=>{
    result.setMatrixAt(i,matrix);
    result.setColorAt(i,new THREE.Color(color));
  });
  result.castShadow=result.receiveShadow=true;
  model.add(result);
}
