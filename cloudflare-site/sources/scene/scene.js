/* Scène d'ouverture : le rocher IDO se dresse, puis devient une structure de lumière.
   Contours du logo : contour.json (échantillonnés sur sources/ido-logo.svg). */
import {
  ACESFilmicToneMapping, AdditiveBlending, BackSide, BufferGeometry, BoxGeometry, CanvasTexture, Color, CylinderGeometry, DirectionalLight,
  EdgesGeometry, ExtrudeGeometry, Float32BufferAttribute, Fog, Group, HemisphereLight, IcosahedronGeometry, LineBasicMaterial, LineSegments,
  Mesh, MeshBasicMaterial, MeshStandardMaterial, Path, PerspectiveCamera, Plane, PlaneGeometry, PointLight, Points, PointsMaterial,
  RepeatWrapping, Scene, ShaderMaterial, Shape, SphereGeometry, SRGBColorSpace, Vector2, Vector3, WebGLRenderer, PCFShadowMap,
} from 'three';
import contour from './contour.json';

const K = .01, EP = 1.15;
const paires = l => { const o = []; for (let i = 0; i < l.length; i += 2) o.push(new Vector2(l[i] * K, l[i + 1] * K)); return o; };
const borne = (x, a, b) => Math.min(1, Math.max(0, (x - a) / (b - a)));
const doux = x => x * x * (3 - 2 * x);
const mix = (a, b, t) => a + (b - a) * t;
const hasard = (g => () => (g = (g * 16807) % 2147483647) / 2147483647)(20261);

function grain() {
  const c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d');
  x.fillStyle = '#808080'; x.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5200; i++) {
    const r = hasard() ** 5 * 13 + .6, v = hasard() > .55 ? 0 : 255;
    x.fillStyle = `rgba(${v},${v},${v},${.05 + hasard() * .16})`; x.beginPath(); x.ellipse(hasard() * 512, hasard() * 512, r, r * (.35 + hasard()), hasard() * 3, 0, 7); x.fill();
  }
  const t = new CanvasTexture(c); t.wrapS = t.wrapT = RepeatWrapping; return t;
}

/* Trame technique du bloc : arêtes avant et arrière, montants, quadrillage des faces. */
function trame(anneaux, pas) {
  const v = [], seg = (a, b, za, zb) => v.push(a.x, a.y, za, b.x, b.y, zb);
  for (const pts of anneaux) pts.forEach((p, i) => {
    const q = pts[(i + 1) % pts.length];
    seg(p, q, 0, 0); seg(p, q, EP, EP); if (i % 2 === 0) seg(p, q, EP / 2, EP / 2);
    if (i % 5 === 0) seg(p, p, 0, EP);
  });
  const coupe = (axe, val) => {
    const o = axe === 'x' ? 'y' : 'x', r = [];
    for (const pts of anneaux) pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; if ((p[axe] > val) !== (q[axe] > val)) r.push(p[o] + (val - p[axe]) / (q[axe] - p[axe]) * (q[o] - p[o])); });
    r.sort((a, b) => a - b);
    for (let i = 0; i + 1 < r.length; i += 2) for (const z of [0, EP]) {
      const a = axe === 'x' ? { x: val, y: r[i] } : { x: r[i], y: val }, b = axe === 'x' ? { x: val, y: r[i + 1] } : { x: r[i + 1], y: val }; seg(a, b, z, z);
    }
  };
  for (let t = pas / 2; t < 6; t += pas) { coupe('x', t); if (t < 3.3) coupe('y', t); }
  const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(v, 3)); return g;
}

export function creerScene(canvas, { accent = '#3ec0f0' } = {}) {
  const rendu = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'low-power' });
  rendu.toneMapping = ACESFilmicToneMapping; rendu.toneMappingExposure = 1.05;
  rendu.shadowMap.enabled = true; rendu.shadowMap.type = PCFShadowMap; rendu.localClippingEnabled = true;
  const bleu = new Color(accent), scene = new Scene(), camera = new PerspectiveCamera(30, 1, .1, 200);
  scene.fog = new Fog(0x9fc4d6, 16, 62);

  // Ciel : l'aube sur l'estuaire, puis la nuit.
  const uCiel = { nuit: { value: 0 }, accent: { value: bleu } };
  scene.add(new Mesh(new SphereGeometry(90, 32, 24), new ShaderMaterial({
    side: BackSide, depthWrite: false, fog: false, uniforms: uCiel,
    vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform float nuit;uniform vec3 accent;
      void main(){float h=clamp(normalize(d).y,0.,1.);
      vec3 a=mix(vec3(.93,.80,.66),vec3(.62,.79,.87),smoothstep(0.,.13,h));a=mix(a,vec3(.27,.52,.68),smoothstep(.10,.5,h));
      vec3 n=mix(vec3(.0025,.011,.019),vec3(.0008,.003,.006),smoothstep(0.,.3,h));
      vec3 c=mix(vec3(.10,.24,.34),vec3(.02,.08,.15),smoothstep(0.,.4,h));
      gl_FragColor=vec4(nuit<.5?mix(a,c,nuit*2.):mix(c,n,nuit*2.-1.),1.);
      #include <colorspace_fragment>
      }`,
  })));

  const rugueux = grain(); rugueux.repeat.set(.42, .42);
  const solSurface = rugueux.clone(); solSurface.repeat.set(22, 22);
  const pierre = new MeshStandardMaterial({ color: 0x4a4b4d, roughness: .82, metalness: .05, bumpMap: rugueux, bumpScale: 3 });
  const matSol = new MeshStandardMaterial({ color: 0x2a2f33, roughness: .9, bumpMap: solSurface, bumpScale: 5 });
  const sol = new Mesh(new PlaneGeometry(160, 160), matSol); sol.rotation.x = -Math.PI / 2; sol.receiveShadow = true; scene.add(sol);

  // Le bloc IDO. Pivot : coin inférieur gauche, comme on redresse une pierre.
  const coupePierre = new Plane(new Vector3(0, 1, 0), 10), coupeTrame = new Plane(new Vector3(0, -1, 0), -10);
  pierre.clippingPlanes = [coupePierre]; pierre.clipShadows = true;
  const pivot = new Group(); scene.add(pivot);
  const [corps, trou, barre] = [paires(contour.corps), paires(contour.trou), paires(contour.barre)];
  const forme = new Shape(corps); forme.holes.push(new Path(trou));
  const opt = { depth: EP - .06, bevelEnabled: true, bevelThickness: .03, bevelSize: .02, bevelOffset: -.02, bevelSegments: 2, curveSegments: 1 };
  for (const f of [forme, new Shape(barre)]) { const m = new Mesh(new ExtrudeGeometry(f, opt), pierre); m.position.z = .03; m.castShadow = m.receiveShadow = true; pivot.add(m); }
  const cx = .665, cy = 2.4, matDisque = new MeshBasicMaterial({ color: bleu.clone(), toneMapped: false });
  const disque = new Mesh(new CylinderGeometry(.655, .655, EP, 72), matDisque); disque.rotation.x = Math.PI / 2; disque.position.set(cx, cy, EP / 2); pivot.add(disque);
  const lampe = new PointLight(bleu, 0, 16, 1.6); lampe.position.set(cx, cy, EP + .9); pivot.add(lampe);
  const matTrame = new LineBasicMaterial({ color: 0xbfe9fb, transparent: true, opacity: .62, blending: AdditiveBlending, depthWrite: false, clippingPlanes: [coupeTrame] });
  const cercle = [...Array(48)].map((_, i) => new Vector2(cx + .655 * Math.cos(i * Math.PI / 24), cy + .655 * Math.sin(i * Math.PI / 24)));
  pivot.add(new LineSegments(trame([corps, trou], .27), matTrame), new LineSegments(trame([barre], .27), matTrame), new LineSegments(trame([cercle], .27), matTrame));
  const matScan = new MeshBasicMaterial({ color: bleu.clone(), transparent: true, opacity: 0, blending: AdditiveBlending, depthWrite: false, side: 2 });
  const scan = new Mesh(new PlaneGeometry(4.4, 2.4), matScan); scan.rotation.x = -Math.PI / 2; scene.add(scan);

  // Rochers alentour.
  for (let i = 0; i < 26; i++) {
    const r = .12 + hasard() ** 2 * .75, a = hasard() * Math.PI * 2, d = 6 + hasard() * 22, x = Math.cos(a) * d, z = Math.sin(a) * d * .8;
    if (z > 3 && Math.abs(x) < 9) continue;
    const g = new IcosahedronGeometry(r, 1), p = g.attributes.position;
    for (let k = 0; k < p.count; k++) { const s = 1 + .22 * Math.sin(p.getX(k) * 9 / r + i) * Math.cos(p.getZ(k) * 7 / r); p.setXYZ(k, p.getX(k) * s * 1.4, p.getY(k) * s * .72, p.getZ(k) * s); }
    g.computeVertexNormals(); const m = new Mesh(g, matSol); m.position.set(x, r * .1, z); m.rotation.y = a; m.castShadow = m.receiveShadow = true; scene.add(m);
  }

  // La nuit : quadrillage du socle, particules, et six volumes qui s'élèvent (les six produits).
  const uGrille = { force: { value: 0 }, accent: { value: bleu }, rayon: { value: 0 } };
  const grille = new Mesh(new PlaneGeometry(80, 80), new ShaderMaterial({
    transparent: true, depthWrite: false, blending: AdditiveBlending, uniforms: uGrille,
    vertexShader: 'varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec2 p;uniform float force,rayon;uniform vec3 accent;
      float l(vec2 q,float w){vec2 g=abs(fract(q-.5)-.5)/fwidth(q);return 1.-min(min(g.x,g.y)/w,1.);}
      void main(){float r=length(p);float f=smoothstep(30.,4.,r)*smoothstep(rayon,rayon-5.,r);float bord=smoothstep(2.2,0.,abs(r-rayon+2.));
      float a=(l(p,1.1)*.34+l(p/5.,1.6)*.3)*f+l(p,1.4)*bord*.6;gl_FragColor=vec4(mix(accent,vec3(.8,.95,1.),.25),a*force);}`,
  }));
  grille.rotation.x = -Math.PI / 2; grille.position.y = .012; scene.add(grille);

  const matBlocs = new LineBasicMaterial({ color: bleu.clone().lerp(new Color('#fff'), .3), transparent: true, opacity: 0, blending: AdditiveBlending, depthWrite: false });
  const blocs = [[-7.2, -3.5, 2.2, 3.4], [-4.9, -6, 1.8, 5], [-9.6, -8, 2.6, 6.2], [2.4, -5.4, 2, 4.4], [5.2, -3.2, 2.2, 2.9], [7.4, -7.4, 2.8, 5.6]].map(([x, z, l, h], i) => {
    const g = new Group(), n = Math.round(h / .7);
    for (let k = 0; k < n; k++) { const e = new LineSegments(new EdgesGeometry(new BoxGeometry(l, h / n, l)), matBlocs); e.position.y = h / n * (k + .5); g.add(e); }
    g.position.set(x, 0, z); g.rotation.y = i * .37; scene.add(g); return g;
  });
  const np = 900, pos = new Float32Array(np * 3);
  for (let i = 0; i < np; i++) pos.set([(hasard() - .5) * 34, hasard() * 13, (hasard() - .6) * 26], i * 3);
  const gp = new BufferGeometry(); gp.setAttribute('position', new Float32BufferAttribute(pos, 3));
  const matPoints = new PointsMaterial({ color: 0xbfe9fb, size: .045, transparent: true, opacity: 0, depthWrite: false, blending: AdditiveBlending });
  const poussiere = new Points(gp, matPoints); scene.add(poussiere);

  const ambiance = new HemisphereLight(0xb9dcec, 0x2a2a2a, 1.1), soleil = new DirectionalLight(0xffd9b0, 3.4);
  soleil.position.set(-11, 5.5, -9); soleil.castShadow = true; soleil.shadow.mapSize.set(1024, 1024);
  Object.assign(soleil.shadow.camera, { left: -11, right: 11, top: 11, bottom: -11, near: 1, far: 40 }); soleil.shadow.bias = -.0006; soleil.shadow.normalBias = .03;
  const face = new DirectionalLight(0xcfe6f2, .9); face.position.set(5, 6, 12);
  scene.add(ambiance, soleil, face);

  const jour = new Color(0xc9cfca), entre = new Color(0x3b6478), nuitC = new Color(0x04121c), regard = new Vector3();
  let haut = false;

  function poser(p) {
    const leve = doux(borne(p, .1, .42)), nuit = doux(borne(p, .36, .66)), tram = borne(p, .42, .72), fin = doux(borne(p, .66, 1));
    pivot.rotation.z = leve * Math.PI / 2 + Math.sin(borne(p, .36, .5) * Math.PI) * .018;
    // On garde le bloc au centre pendant qu'il bascule autour de son appui.
    pivot.position.set(mix(-2.78, 1.56, leve), -.21 * leve, -EP / 2);
    const y = mix(-.2, 5.9, tram); coupePierre.constant = tram <= 0 ? 10 : -y; coupeTrame.constant = tram <= 0 ? -10 : y;
    scan.position.y = y; matScan.opacity = tram > 0 && tram < 1 ? .1 : 0;
    matDisque.color.copy(bleu).multiplyScalar(1 + nuit * .5); disque.visible = true;
    lampe.intensity = mix(16, 34, nuit);
    uCiel.nuit.value = nuit; nuit < .5 ? scene.fog.color.lerpColors(jour, entre, nuit * 2) : scene.fog.color.lerpColors(entre, nuitC, nuit * 2 - 1); scene.fog.near = mix(16, 12, nuit); scene.fog.far = mix(62, 42, nuit);
    soleil.intensity = mix(3.4, .0, nuit); ambiance.intensity = mix(1.1, .16, nuit); face.intensity = mix(.55, .12, nuit);
    uGrille.force.value = nuit; uGrille.rayon.value = mix(4, 36, doux(borne(p, .5, .95)));
    matPoints.opacity = nuit * .75; poussiere.position.y = -p * 1.6;
    matBlocs.opacity = fin * .34; blocs.forEach((g, i) => { g.scale.y = Math.max(.001, doux(borne(p, .68 + i * .035, .84 + i * .03))); });
    // Caméra : au ras du sol, puis elle contourne le personnage et prend de la hauteur.
    const tour = doux(borne(p, .06, 1)), angle = mix(-.1, .62, tour), dist = mix(haut ? 26 : 16.6, haut ? 21.5 : 18.2, doux(borne(p, .04, .3))) + fin * (haut ? 4 : 3.4);
    const cy2 = mix(1.05, 2.5, leve) + fin * 1.6;
    camera.position.set(Math.sin(angle) * dist, cy2 + mix(0, 1.2, nuit) + fin * 1.4, Math.cos(angle) * dist);
    regard.set(0, mix(haut ? .6 : .35, haut ? 2.3 : 2.05, leve) + fin * .35, 0); camera.lookAt(regard);
    // Le personnage laisse la place au texte : à droite sur ordinateur, en haut sur téléphone.
    const l = canvas.clientWidth, h = canvas.clientHeight, e = haut ? mix(.1, .13, leve) : .2 * leve, v = haut ? e : mix(.045, -.035, leve);
    camera.setViewOffset(l, h, haut ? 0 : -e * l, v * h, l, h);
  }
  let dernier = 0;
  const peindre = p => { dernier = p; poser(p); rendu.render(scene, camera); };
  function cadrer() {
    const l = canvas.clientWidth, h = canvas.clientHeight; haut = l < h;
    rendu.setPixelRatio(Math.min(devicePixelRatio, haut ? 1.75 : 1.5)); rendu.setSize(l, h, false); camera.aspect = l / h; camera.updateProjectionMatrix(); peindre(dernier);
  }
  cadrer(); addEventListener('resize', cadrer);
  return { peindre };
}
