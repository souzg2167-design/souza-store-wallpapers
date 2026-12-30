// A loja em 3D: um quiosque por modelo em cima de um prato que gira.
(() => {
  const T = window.THREE, tela = document.getElementById('cena');
  const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let r;
  try { r = new T.WebGLRenderer({ canvas: tela, antialias: true, alpha: true, preserveDrawingBuffer: location.search.includes('gravar') }); } catch { document.documentElement.classList.add('sem3d'); return; }
  r.outputColorSpace = T.SRGBColorSpace; r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
  r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap;
  const cena = new T.Scene(), cam = new T.PerspectiveCamera(30, 1, .1, 80);
  const pm = new T.PMREMGenerator(r); cena.environment = pm.fromScene(new T.RoomEnvironment(), .04).texture; cena.environmentIntensity = .42;
  const sol = new T.DirectionalLight('#fff1dc', 2.3); sol.position.set(5, 9, 8); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -6, right: 6, top: 7, bottom: -4, near: 1, far: 30 }); sol.shadow.bias = -.0004; sol.shadow.normalBias = .03; cena.add(sol);
  const contra = new T.DirectionalLight('#9cc4ff', 1.4); contra.position.set(-7, 5, -5); cena.add(contra);

  const m = (cor, o = {}) => new T.MeshStandardMaterial({ color: cor, roughness: .55, metalness: 0, ...o });
  const luz = (cor, f = 2) => new T.MeshStandardMaterial({ color: '#111', emissive: cor, emissiveIntensity: f, roughness: .5 });
  const caixa = (w, h, d, mat, x = 0, y = 0, z = 0, raio = .05) => { const o = new T.Mesh(new T.RoundedBoxGeometry(w, h, d, 3, Math.min(raio, w / 2.1, h / 2.1, d / 2.1)), mat); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o; };
  const cil = (a, b, h, mat, x = 0, y = 0, z = 0, s = 40) => { const o = new T.Mesh(new T.CylinderGeometry(a, b, h, s), mat); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o; };
  const anel = (raio, tubo, mat, x, y, z) => { const o = new T.Mesh(new T.TorusGeometry(raio, tubo, 12, 48), mat); o.position.set(x, y, z); return o; };
  const desenho = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; };
  const placa = (w, h, tex, x, y, z, brilho) => { const o = new T.Mesh(new T.PlaneGeometry(w, h), brilho ? new T.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false }) : m('#fff', { map: tex, transparent: true })); o.position.set(x, y, z); return o; };

  const creme = m('#f6ead6'), madeira = m('#c98f5a', { roughness: .7 }), grafite = m('#20242d', { roughness: .4, metalness: .35 }), prato = new T.Group(); cena.add(prato);
  const mexe = []; // peças que se mexem o tempo todo

  // ---- produtos ----
  function pc(g, cor) {
    const p = new T.Group(); p.position.set(-.55, 1.62, .95); p.rotation.y = .5; g.add(p);
    p.add(caixa(.72, 1.25, 1.1, grafite, 0, 0, 0, .06));
    p.add(caixa(.02, 1.06, .92, m('#0b1020', { roughness: .08, metalness: .6 }), .36, 0, 0, .01));
    [-.36, 0, .36].forEach((y, i) => { p.add(anel(.145, .02, luz(cor, 2.6), 0, y, .56)); const h = new T.Group(); h.position.set(0, y, .557);
      for (let k = 0; k < 5; k++) { const a = caixa(.05, .12, .012, m('#dfe8f5'), 0, .065, 0, .01); const e = new T.Group(); e.add(a); e.rotation.z = k * Math.PI * .4; h.add(e); } p.add(h); mexe.push(t => h.rotation.z = -t * 5 - i); });
    p.add(caixa(.03, .13, .74, luz(cor, 1.8), .375, -.12, .02, .01)); [0, 1, 2, 3].forEach(i => p.add(caixa(.03, .3, .035, luz('#ffffff', 1.1), .375, .27, .12 + i * .075, .01)));
    // monitor com o gráfico subindo
    const mo = new T.Group(); mo.position.set(.72, 1.55, .8); mo.rotation.y = -.22; g.add(mo);
    mo.add(caixa(1.2, .74, .06, grafite, 0, .15, 0, .04), cil(.045, .06, .4, grafite, 0, -.35, -.03), caixa(.5, .04, .3, grafite, 0, -.55, 0, .02));
    mo.add(placa(1.1, .64, desenho(550, 320, (c, w, h) => { c.fillStyle = '#0a1330'; c.fillRect(0, 0, w, h); c.strokeStyle = '#1d2c5c'; c.lineWidth = 3; for (let y = 60; y < h; y += 60) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); } c.strokeStyle = cor; c.lineWidth = 16; c.lineJoin = c.lineCap = 'round'; c.beginPath(); [[30, 260], [130, 215], [210, 232], [310, 150], [400, 120], [515, 50]].forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.stroke(); }), 0, .15, .034, true));
    const ra = caixa(.2, .09, .3, m('#f3f5fa'), 1.32, 1.05, 1.18, .045); g.add(ra);
  }
  const icone = (cor, qual) => desenho(256, 256, (c) => { c.fillStyle = cor; c.beginPath(); c.roundRect(0, 0, 256, 256, 46); c.fill(); c.fillStyle = c.strokeStyle = '#fff'; c.lineWidth = 24; c.lineCap = c.lineJoin = 'round';
    if (qual === 'play') { c.beginPath(); c.moveTo(98, 72); c.lineTo(188, 128); c.lineTo(98, 184); c.closePath(); c.fill(); c.lineWidth = 14; c.stroke(); }
    if (qual === 'baixar') { c.beginPath(); c.moveTo(128, 60); c.lineTo(128, 150); c.moveTo(86, 112); c.lineTo(128, 154); c.lineTo(170, 112); c.moveTo(72, 196); c.lineTo(184, 196); c.stroke(); }
    if (qual === 'nota') { c.beginPath(); c.moveTo(104, 180); c.lineTo(104, 76); c.lineTo(184, 60); c.lineTo(184, 162); c.stroke(); c.beginPath(); c.ellipse(84, 182, 26, 20, 0, 0, 7); c.ellipse(164, 164, 26, 20, 0, 0, 7); c.fill(); }
    if (qual === 'pasta') { c.beginPath(); c.moveTo(56, 78); c.lineTo(112, 78); c.lineTo(132, 100); c.lineTo(200, 100); c.lineTo(200, 186); c.lineTo(56, 186); c.closePath(); c.stroke(); } });
  function digital(g, cor) {
    const p = new T.Group(); p.position.set(0, 1.02, .95); p.scale.setScalar(.84); g.add(p); const pap = m('#d9a066', { roughness: .85 });
    p.add(caixa(1.5, .06, .95, pap, 0, .03, 0, .02), caixa(1.5, .72, .05, pap, 0, .37, .46, .02), caixa(1.5, .72, .05, pap, 0, .37, -.46, .02), caixa(.05, .72, .95, pap, .73, .37, 0, .02), caixa(.05, .72, .95, pap, -.73, .37, 0, .02));
    const ab = (x, z, rx, rz, w, d) => { const a = caixa(w, .04, d, pap, x, .78, z, .015); a.rotation.set(rx, 0, rz); p.add(a); };
    ab(0, .62, .75, 0, 1.46, .42); ab(0, -.62, -.75, 0, 1.46, .42); ab(.88, 0, 0, -.7, .42, .9); ab(-.88, 0, 0, .7, .42, .9);
    p.add(caixa(.26, .3, .02, m(cor), 0, .4, .49, .02));
    [['play', '#e5484d', -.62, 1.08, .1, .62], ['baixar', '#0f9d63', .02, 1.42, -.05, .72], ['nota', '#3b82f6', .66, 1.06, .1, .6], ['pasta', '#f0a020', .1, .82, .28, .52]].forEach(([q, c, x, y, z, s], i) => {
      const k = new T.Group(); k.position.set(x, y, z); k.add(caixa(s, s, .09, m(c, { roughness: .3 }), 0, 0, 0, .04)); k.add(placa(s * .98, s * .98, icone(c, q), 0, 0, .048)); k.children[1].material.roughness = .3; p.add(k);
      mexe.push(t => { k.position.y = y + Math.sin(t * 1.4 + i * 1.7) * .06; k.rotation.y = Math.sin(t * .9 + i) * .28; k.rotation.z = Math.sin(t * .7 + i * 2) * .07; }); });
  }
  function estudio(g, cor) {
    const p = new T.Group(); p.position.set(.28, 1.42, .95); p.rotation.x = -.62; g.add(p);
    p.add(caixa(1.75, 1.05, .08, grafite, 0, 0, 0, .07));
    p.add(placa(1.55, .87, desenho(780, 440, (c, w, h) => { c.fillStyle = '#fff6ea'; c.fillRect(0, 0, w, h); c.lineCap = 'round'; c.lineWidth = 44; c.strokeStyle = '#2563eb'; c.beginPath(); c.moveTo(90, 330); c.bezierCurveTo(180, 40, 330, 40, 370, 220); c.stroke(); c.strokeStyle = cor; c.beginPath(); c.moveTo(370, 220); c.bezierCurveTo(410, 400, 560, 400, 660, 120); c.stroke(); c.fillStyle = '#ffc93c'; c.beginPath(); c.arc(640, 330, 52, 0, 7); c.fill(); }), 0, 0, .045, true));
    const cn = new T.Group(); cn.add(cil(.05, .05, .95, m('#fff'), 0, .62, 0), cil(.05, .012, .16, m(cor), 0, .065, 0), cil(.052, .052, .16, m(cor), 0, 1.1, 0)); cn.rotation.set(1.05, 0, -.5); cn.position.set(.42, .22, .06); p.add(cn);
    mexe.push(t => { cn.position.x = .3 + Math.sin(t * 1.1) * .22; cn.position.y = .12 + Math.sin(t * 2.2) * .1; });
    // claquete
    const cl = new T.Group(); cl.position.set(-1.05, 1.42, .95); cl.rotation.y = .42; g.add(cl); cl.add(caixa(.88, .62, .07, grafite, 0, 0, 0, .04));
    const zebra = desenho(440, 80, (c, w, h) => { c.fillStyle = '#fff'; c.fillRect(0, 0, w, h); c.fillStyle = '#20242d'; for (let x = -40; x < w; x += 110) { c.beginPath(); c.moveTo(x, h); c.lineTo(x + 55, h); c.lineTo(x + 100, 0); c.lineTo(x + 45, 0); c.fill(); } });
    const br = new T.Group(); br.position.set(-.42, .33, 0); br.add(caixa(.88, .15, .07, grafite, .44, .08, 0, .02), placa(.86, .14, zebra, .44, .08, .037)); cl.add(br, placa(.86, .12, zebra, 0, .24, .037));
    mexe.push(t => { const k = (t % 3.4) / 3.4; br.rotation.z = k < .8 ? .42 * Math.min(1, k * 6) : .42 * Math.max(0, 1 - (k - .8) * 26); });
    [cor, '#ffc93c', '#2563eb', '#3ddc97'].forEach((c, i) => g.add(cil(.085, .085, .2, m(c, { roughness: .3 }), 1.42, 1.1 + (i % 2) * .201, 1.08 - Math.floor(i / 2) * .24)));
  }

  // ---- quiosque ----
  const pes = [], produtos = [pc, digital, estudio];
  MODELOS.forEach((mo, i) => {
    const g = new T.Group(), a = i * Math.PI * 2 / 3; g.position.set(Math.sin(a) * 2.55, 0, Math.cos(a) * 2.55); g.rotation.y = a; prato.add(g);
    const cor = m(mo.forte, { roughness: .45 }), parede = m(new T.Color(mo.cor).lerp(new T.Color('#fff'), .25));
    g.add(caixa(3.7, .16, 2.9, madeira, 0, .08, 0, .06), caixa(3.4, 2.75, .14, parede, 0, 1.5, -1.1, .05), caixa(.14, 2.75, 1.3, parede, -1.64, 1.5, -.5, .05), caixa(.14, 2.75, 1.3, parede, 1.64, 1.5, -.5, .05));
    g.add(caixa(3.5, .82, .72, creme, 0, .55, .95, .07), caixa(3.7, .1, .92, madeira, 0, .97, .95, .04)); for (let k = 0; k < 6; k++) g.add(caixa(.44, .56, .04, k % 2 ? creme : cor, -1.375 + k * .55, .54, 1.32, .05));
    // prateleiras com caixinhas
    [1.72, 2.22].forEach((y, n) => { g.add(caixa(2.9, .06, .34, madeira, 0, y, -.86, .02)); for (let k = 0; k < 7; k++) { const h = .18 + ((k * 7 + n * 3 + i) % 4) * .045; g.add(caixa(.26, h, .2, m([mo.forte, '#fff6ea', '#ffc93c', mo.cor][(k + n + i) % 4]), -1.2 + k * .4, y + .03 + h / 2, -.86, .03)); } });
    // toldo listrado
    const td = new T.Group(); td.position.set(0, 3.12, .1); td.rotation.x = .27; g.add(td);
    for (let k = 0; k < 9; k++) { const mt = k % 2 ? creme : cor, x = -1.72 + k * .43; td.add(caixa(.43, .07, 2.25, mt, x, 0, .3, .01)); const b = cil(.215, .215, .07, mt, x, 0, 1.42, 28); td.add(b); }
    // letreiro
    const lt = desenho(1200, 260, (c, w, h) => { c.font = '800 italic 168px Exo2'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#fff'; c.fillText(mo.nome, w / 2, h / 2 + 8); });
    g.add(caixa(3.1, .72, .16, grafite, 0, 3.62, .12, .1), placa(3.0, .65, lt, 0, 3.62, .205, true)); const tubo = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3([[-1.62, 3.21], [1.62, 3.21], [1.62, 4.03], [-1.62, 4.03]].map(([x, y]) => new T.Vector3(x, y, .2)), true, 'catmullrom', .02), 160, .025, 8, true), luz(mo.cor, 2.4)); g.add(tubo);
    // luzinhas
    for (let k = 0; k < 6; k++) { const s = new T.Mesh(new T.SphereGeometry(.055, 16, 12), luz('#ffd9a0', 3)); s.position.set(-1.35 + k * .54, 2.6 - Math.sin((k + .5) / 6 * Math.PI) * .07, 1.1); g.add(s); }
    const dentro = new T.PointLight('#ffd2a0', 5, 4.5, 1.8); dentro.position.set(0, 2.4, .3); g.add(dentro);
    produtos[i](g, mo.cor); pes.push({ g, dentro });
  });
  prato.add(cil(5.2, 5.2, .22, m('#e9dcc6', { roughness: .8 }), 0, -.12, 0, 96), cil(5.32, 5.32, .16, grafite, 0, -.26, 0, 96));
  const borda = anel(5.33, .035, luz('#fff', 2.2), 0, -.2, 0); borda.rotation.x = Math.PI / 2; cena.add(borda);
  const base = cil(4.3, 4.7, .5, m('#14161c'), 0, -.6, 0, 96); cena.add(base);
  // vaso no meio
  prato.add(cil(.5, .4, .7, creme, 0, .34, 0)); for (let k = 0; k < 9; k++) { const f = new T.Mesh(new T.SphereGeometry(.42, 18, 14), m(k % 2 ? '#3f9a5c' : '#2f7d49', { roughness: .9 })); f.position.set(Math.sin(k * 2.4) * .42, 1.1 + (k % 3) * .3, Math.cos(k * 2.4) * .42); f.castShadow = true; prato.add(f); }

  let w = 0, h = 0, alvo = 0, giro = 0, mx = 0, my = 0, sx = 0, sy = 0, visivel = true, corAlvo = new T.Color('#fff'), arr = null;
  function tamanho() { const b = tela.parentElement.getBoundingClientRect(); w = Math.round(b.width); h = Math.round(b.height); r.setPixelRatio(Math.min(devicePixelRatio, w < 900 ? 1.75 : 1.5)); r.setSize(w, h, false); cam.aspect = w / h; cam.clearViewOffset();
    if (w > 1000) cam.setViewOffset(w, h, w * .262, h * -.085, w, h); cam.updateProjectionMatrix(); }
  function quadro(t) { const largo = w > 1000, d = largo ? 19 : 15.5; mexe.forEach(f => f(calmo ? 1.2 : t));
    prato.rotation.y = giro; cam.position.set(sx * 1.1, 4.7 + sy * .5, d); cam.lookAt(0, 1.72, 1.4); borda.material.emissive.lerp(corAlvo, .08);
    pes.forEach((p, i) => { const c = Math.cos(giro + i * Math.PI * 2 / 3); p.dentro.intensity = 1 + Math.max(0, c) * 7; }); r.render(cena, cam); }
  let antes = performance.now(), v = 0;
  function laco(agora) { requestAnimationFrame(laco); if (!visivel || document.hidden || window.LOJA3D.parado) return; const dt = Math.min(.05, (agora - antes) / 1000); antes = agora;
    if (!arr) { v += ((alvo - giro) * 34 - v * 9.2) * dt; giro += calmo ? alvo - giro : v * dt; } sx += (mx - sx) * .05; sy += (my - sy) * .05; quadro(agora / 1000); }
  addEventListener('resize', tamanho); new ResizeObserver(tamanho).observe(tela.parentElement);
  addEventListener('pointermove', e => { if (calmo || e.pointerType === 'touch') return; mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; });
  new IntersectionObserver(([e]) => visivel = e.isIntersecting).observe(tela);
  // arrastar o prato troca de modelo
  tela.addEventListener('pointerdown', e => { arr = { x: e.clientX, g: giro }; tela.setPointerCapture(e.pointerId); });
  tela.addEventListener('pointermove', e => { if (arr) giro = arr.g + (e.clientX - arr.x) * .006; });
  const solta = () => { if (!arr) return; arr = null; v = 0; const passo = Math.PI * 2 / 3, n = Math.round(-giro / passo); alvo = -n * passo; window.irPara(((n % 3) + 3) % 3, true); };
  tela.addEventListener('pointerup', solta); tela.addEventListener('pointercancel', solta);
  window.LOJA3D = { ir(i, ja) { const passo = Math.PI * 2 / 3; let a = -i * passo; a += Math.round((alvo - a) / (Math.PI * 2)) * Math.PI * 2; alvo = a; if (ja) giro = a; corAlvo = new T.Color(MODELOS[i].cor); }, passo(dt, t) { for (let k = 0; k < 4; k++) { v += ((alvo - giro) * 34 - v * 9.2) * dt / 4; giro += v * dt / 4; } quadro(t); } };
  tamanho(); requestAnimationFrame(laco);
})();
