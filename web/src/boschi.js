// Boschi a impostori: un riquadro per albero (o per gruppo di chiome), rivolto alla camera, illuminato come una chioma tonda.
import * as THREE from 'three'; import { RUMORE } from './materiali.js';
function rnd(s){ return ()=>{ s=(s*16807)%2147483647; return (s-1)/2147483646; }; }
// atlante 5x1: rosso = luce della foglia, verde = profondita' nella chioma, blu = tronco
function atlante(){ const N=256,c=document.createElement('canvas'); c.width=N*5; c.height=N; const g=c.getContext('2d'), R=rnd(4177);
  const ciuffo=(x,y,r,l)=>{ for(let i=0;i<r*r*.11;i++){ const a=R()*6.283,q=Math.sqrt(R())*r,k=Math.max(0,Math.min(255,(l*(.62+.6*R())*(1-.32*(q*Math.sin(a))/r))*255|0)); g.fillStyle=`rgb(${k},${Math.min(255,90+q/r*165)|0},0)`; g.beginPath(); g.ellipse(x+Math.cos(a)*q,y+Math.sin(a)*q,2.2+R()*2.6,1.4+R()*1.6,R()*6.28,0,6.29); g.fill(); } };
  const legno=(x,w,y0,y1)=>{ g.fillStyle='rgb(90,150,255)'; g.beginPath(); g.moveTo(x-w,y0); g.lineTo(x+w,y0); g.lineTo(x+w*.5,y1); g.lineTo(x-w*.5,y1); g.fill(); };
  const cel=(i,f)=>{ g.save(); g.beginPath(); g.rect(i*N+3,0,N-6,N); g.clip(); g.translate(i*N,0); f(); g.restore(); };
  cel(0,()=>{ legno(128,8,256,150); for(let i=0;i<34;i++){ const a=R()*6.283,q=Math.sqrt(R()); ciuffo(128+Math.cos(a)*q*82,112+Math.sin(a)*q*72,30,.62+.25*R()); } });
  cel(1,()=>{ legno(118,9,256,150); legno(140,7,256,140); for(let i=0;i<30;i++){ const a=R()*6.283,q=Math.sqrt(R()); ciuffo(128+Math.cos(a)*q*88,112+Math.sin(a)*q*66,25,.72+.25*R()); } });
  cel(2,()=>{ legno(128,8,256,70); legno(104,3,120,60); legno(152,3,120,60); for(let i=0;i<30;i++) ciuffo(128+(R()-.5)*196,58+(R()-.5)*46-18*Math.cos((R()-.5)*3),25,.60+.25*R()); });
  cel(3,()=>{ legno(128,9,256,225); for(let i=0;i<60;i++){ const t=R(); ciuffo(128+(R()-.5)*150*Math.sin(Math.min(1,t*1.25+.08)*Math.PI*.55+.1)*(t>.85?.8:1),14+t*216,22,.50+.25*R()); } });
  cel(4,()=>{ for(let i=0;i<70;i++){ const x=16+R()*224, b=Math.pow(1-Math.pow(Math.abs(x-128)/122,2.6),.7); ciuffo(x,256-(R()*b*190+8),32,.52+.35*R()); } });
  const t=new THREE.CanvasTexture(c); t.generateMipmaps=true; t.minFilter=THREE.LinearMipmapLinearFilter; t.anisotropy=4; return t; }
let mat_=null;
export function boschi(sc,D,uni,CELLA=700){
  const celle=new Map(); for(let i=0;i<D.length;i+=7){ const k=Math.floor(D[i]/CELLA)*1000+Math.floor(D[i+2]/CELLA); let c=celle.get(k); if(!c) celle.set(k,c=[]); c.push(i); }
  const m=mat_??=new THREE.ShaderMaterial({fog:true,side:THREE.DoubleSide,uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),tA:{value:atlante()},uL:uni.uSoleDir,uC:uni.uSoleCol,uB:uni.uAmb,uTe:uni.uTempo},
   vertexShader:`attribute vec3 base; attribute vec4 dati; varying vec2 vU; varying vec2 vQ; varying float vTi,vTn; varying vec3 vP,vDx,vDz;
    #include <fog_pars_vertex>
    void main(){ vec3 v=cameraPosition-base; vec2 h=normalize(v.xz+1e-4); vec3 dx=vec3(h.y,0.,-h.x); float el=clamp(v.y/max(length(v),1.),0.,1.);
     float giro=fract(base.x*.37+base.z*.71)<.5?-1.:1.; vec3 su=normalize(vec3(-h.x*el*.75,1.,-h.y*el*.75));            // visto dall'alto il riquadro si inclina
     vec3 w=base+dx*position.x*dati.x+su*position.y*dati.y; vU=vec2((dati.z+.5+position.x*giro*.97)/5.,position.y); vQ=vec2(position.x*2.,position.y*2.-1.); vTi=dati.z; vTn=dati.w; vP=w; vDx=dx; vDz=vec3(h.x,0.,h.y);
     vec4 mvPosition=viewMatrix*vec4(w,1.); gl_Position=projectionMatrix*mvPosition; vec4 worldPosition=vec4(w,1.);
     #ifdef USE_FOG
      vFogW=w;
     #endif
    }`,
   fragmentShader:`uniform sampler2D tA; uniform vec3 uL,uC,uB; varying vec2 vU; varying vec2 vQ; varying float vTi,vTn; varying vec3 vP,vDx,vDz;
    #include <common>
    #include <fog_pars_fragment>
    void main(){ vec4 t=texture2D(tA,vU); vec2 fw=fwidth(vU*vec2(1280.,256.)); float a=t.a*(1.+.22*max(0.,log2(max(max(fw.x,fw.y),1.)))); if(a<.42) discard; t.rgb/=max(t.a,.2);
     vec3 N=normalize(vDx*vQ.x*.85+vec3(0.,vQ.y*.9+.35,0.)+vDz*sqrt(max(.08,1.-dot(vQ,vQ)*.6)));
     vec3 c=vTi<.5?mix(vec3(.060,.088,.026),vec3(.130,.145,.045),vTn):vTi<1.5?mix(vec3(.125,.140,.085),vec3(.190,.195,.125),vTn):vTi<2.5?mix(vec3(.050,.078,.030),vec3(.085,.110,.040),vTn):vTi<3.5?vec3(.036,.055,.024):mix(vec3(.052,.078,.024),vec3(.120,.135,.042),vTn);
     float tro=step(.7,t.b); c=mix(vec3(dot(c,vec3(.35,.5,.15))),c,.80)*vec3(.64,.69,.55)*(.72+.56*fract(vTn*7.3)); c=mix(c,vec3(.34,.28,.21),tro); float l=t.r*1.45, ao=mix(.42,1.,smoothstep(-1.,.35,vQ.y))*(.65+.35*t.g); float nl=dot(N,uL), d=max(0.,nl*.75+.25)*mix(.55,1.,ao); vec3 V=normalize(cameraPosition-vP); float tr=pow(max(0.,dot(-V,uL)),3.)*.45;
     vec3 o=c*l*(uC*(d+tr*vec3(1.1,1.2,.5))+uB*ao*(.7+.3*N.y))/PI*1.15; gl_FragColor=vec4(o,1.);
     #include <fog_fragment>
    }`});
  const P=new THREE.Float32BufferAttribute([-.5,0,0,.5,0,0,.5,1,0,-.5,1,0],3); const out=[];
  for(const L of celle.values()){ const g=new THREE.InstancedBufferGeometry(), b=new Float32Array(L.length*3), q=new Float32Array(L.length*4), bx=new THREE.Box3(), v=new THREE.Vector3(); g.setAttribute('position',P); g.setIndex([0,1,2,0,2,3]); L.forEach((i,j)=>{ b.set([D[i],D[i+1],D[i+2]],j*3); q.set([D[i+3],D[i+4],D[i+5],D[i+6]],j*4); bx.expandByPoint(v.set(D[i],D[i+1],D[i+2])); }); g.setAttribute('base',new THREE.InstancedBufferAttribute(b,3)); g.setAttribute('dati',new THREE.InstancedBufferAttribute(q,4)); g.instanceCount=L.length; bx.expandByScalar(60); g.boundingSphere=bx.getBoundingSphere(new THREE.Sphere()); const o=new THREE.Mesh(g,m); o.userData.bosco=true; sc.add(o); out.push(o); }
  return out; }
