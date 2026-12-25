{
const $ = id => document.getElementById(id);
const D = CENA;                // desenhos e textos, de cena.js (feito por gerar.py)
const tela = $('cena'), g = tela.getContext('2d'), texto = document.querySelector('main');
const FONTE = '"Cascadia Mono",Consolas,Menlo,"DejaVu Sans Mono",monospace';
const sorte = (a, b) => a + Math.random() * (b - a);
// Nada anda antes do toque; quem desligou animações no sistema também pode ver a cena parada.
const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
let movendo = false, esperando = true;
let W, H, dpr, s, ox, oy, pedido = 0, danca = -1e9, pulo = {};
let ceu, copa, bichos, pecas, pistas = [], recados = [];
let intro = null;           // início da chegada do trenó, em ms; null = cena pronta
const FIM = 13.6;

const flocos = Array.from({length: 120}, () => ({x: Math.random(), y: Math.random(), z: sorte(.35, 1), fase: sorte(0, 7)}));
const brilhos = Array.from({length: 30}, () => ({x: Math.random(), y: sorte(0, .7), fase: sorte(0, 7), v: sorte(.6, 1.6)}));

// Desenha uma camada de caracteres; escala em pixels da tela por unidade da cena.
function pintar(c, cam, e, px, py, forca) {
  const lw = cam.cw * e, lh = cam.ch * e, larg = c.canvas.width, alt = c.canvas.height;
  c.font = `700 ${lh * 1.08}px ${FONTE}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  cam.linhas.forEach((linha, r) => {
    const y = py + r * lh;
    if (y > alt || y + lh < 0) return;
    for (let k = 0; k < linha.length; k++) {
      const x = px + k * lw;
      if (linha[k] === ' ' || x > larg || x + lw < 0) continue;
      c.fillStyle = cam.paleta[parseInt(cam.cores[r].substr(k * 2, 2), 36)];
      // sem fundo: estrela do céu e a beirada de cima da neve
      const solta = (linha[k - 1] === ' ' && linha[k + 1] === ' ') || (cam === D.fundo && (cam.linhas[r - 1]?.[k] ?? ' ') === ' ');
      if (!solta) { c.globalAlpha = forca; c.fillRect(Math.floor(x), Math.floor(y), Math.ceil(lw) + 1, Math.ceil(lh) + 1); }
      c.globalAlpha = 1; c.fillText(linha[k], x + lw / 2, y + lh / 2);
    }
  });
}
// Camada recortada, pronta para ser movida. O fundo preto evita transparência entre as letras.
function recorte(cam, forca, e = s * dpr) {
  const cv = document.createElement('canvas'), c = cv.getContext('2d');
  cv.width = Math.ceil(cam.linhas[0].length * cam.cw * e) + 1;
  cv.height = Math.ceil(cam.linhas.length * cam.ch * e) + 1;
  const preta = {...cam, paleta: cam.paleta.map(() => '#05070e')};
  pintar(c, preta, e, 0, 0, 1);
  pintar(c, cam, e, 0, 0, forca);
  return {cv, x: cam.x, y: cam.y, w: cam.linhas[0].length * cam.cw, h: cam.linhas.length * cam.ch, ch: cam.ch, n: cam.linhas.length};
}

// Deitado: o texto ocupa só o espaço livre acima do vídeo; se faltar altura, o título encolhe ou sai.
function encaixarTexto() {
  const h1 = texto.querySelector('h1');
  h1.style.fontSize = h1.style.display = texto.style.top = '';
  if (W < H) return;
  const radio = $('radio'), teto = 16, piso = radio.hidden ? H - 84 : radio.getBoundingClientRect().top - 16;
  const cheio = texto.offsetHeight, titulo = h1.offsetHeight;
  if (cheio > piso - teto) {
    const letra = parseFloat(getComputedStyle(h1).fontSize) * (piso - teto - cheio + titulo) / titulo;
    if (letra < 7) h1.style.display = 'none'; else h1.style.fontSize = letra + 'px';
  }
  const alto = texto.offsetHeight;
  texto.style.top = Math.max(teto + alto / 2, Math.min(H * .42, piso - alto / 2)) + 'px';
}
function medir() {
  dpr = Math.min(devicePixelRatio || 1, 2);
  W = innerWidth; H = innerHeight;
  tela.width = W * dpr; tela.height = H * dpr;
  encaixarTexto();
  if (W >= H) {                       // deitado: texto à esquerda, cena à direita
    s = Math.min(H / 1260, W * .56 / 920); ox = W * .7 - 540 * s; oy = H - 1405 * s;
  } else {                            // em pé: texto em cima, cena embaixo
    const topo = texto.getBoundingClientRect().bottom, pe = 84;
    s = Math.min(W / 930, (H - topo - pe) / 1180);
    ox = W / 2 - 540 * s; oy = H - pe - 1350 * s - Math.max(0, H - topo - pe - 1180 * s) * .45;
  }
  ceu = document.createElement('canvas'); ceu.width = tela.width; ceu.height = tela.height;
  const c = ceu.getContext('2d'), e = s * dpr;
  c.fillStyle = '#05070e'; c.fillRect(0, 0, ceu.width, ceu.height);
  pintar(c, D.fundo, e, ox * dpr + D.fundo.x * e, oy * dpr + D.fundo.y * e, .38);
  copa = recorte(D.arvore, .7);
  bichos = [D.noel, ...D.caixas].map(b => recorte(b, .62));
  pecas = {};
  for (const n of ['treno', 'vazio', 'rena', 'terra', 'lua']) pecas[n] = recorte(D[n], n === 'terra' || n === 'lua' ? .6 : .62);
  arrumarPistas();
  // balão em cima da cabeça do Noel
  const larg = Math.min(300, W - 24), noel = ox + 790 * s, esq = Math.max(12, Math.min(W - larg - 12, noel - larg * .7));
  Object.assign($('balao').style, {width: larg + 'px', left: esq + 'px', bottom: H - (oy + 800 * s) + 14 + 'px'});
  $('balao').style.setProperty('--bico', Math.max(8, esq + larg - noel - 12) + 'px');
  const lugares = [...bichos, {x: 330, y: 170, w: 310, h: 620}];
  [...$('alvos').children].forEach((b, i) => {
    const l = lugares[i];
    Object.assign(b.style, {left: ox + l.x * s + 'px', top: oy + l.y * s + 'px', width: l.w * s + 'px', height: l.h * s + 'px'});
  });
}

// Quanto a árvore entorta para o lado em cada altura.
function balanco(y, t, forca) {
  const alto = Math.max(0, (D.base - y) / 800);
  return forca * alto ** 1.4 * Math.sin(t * (forca > 20 ? 9 : 1.7) - alto * 1.2);
}

const entre = (a, b, t) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const suave = k => k * k * (3 - 2 * k);
const curva = (p, k) => { const j = 1 - k; return j ** 3 * p[0] + 3 * j * j * k * p[1] + 3 * j * k * k * p[2] + k ** 3 * p[3]; };

// Trenó puxado por três renas. x, y em pixels da tela: meio do comboio, na altura do chão.
function comboio(x, y, esc, giro, t, cheio) {
  const e = s * esc, p = (c, px, py) => g.drawImage(c.cv, px, py, c.w, c.h);
  g.save(); g.translate(x, y); g.rotate(giro); g.scale(e, e); g.globalAlpha = 1;
  const pata = i => -Math.abs(Math.sin(t * 9 + i * 1.1)) * 22;
  g.strokeStyle = '#f8c846'; g.lineWidth = 5; g.beginPath(); g.moveTo(-55, -165);
  for (let i = 0; i < 3; i++) g.lineTo(48 + i * 125, -100 + pata(i));
  g.stroke();
  p(cheio ? pecas.treno : pecas.vazio, -375, -300);
  for (let i = 2; i >= 0; i--) p(pecas.rena, -25 + i * 125, -262 + pata(i));
  // rastro
  g.fillStyle = '#ffd76a'; g.font = `700 30px ${FONTE}`; g.textAlign = 'center';
  for (let i = 0; i < 16; i++) {
    const k = (t * 1.3 + i / 16) % 1;
    g.globalAlpha = (1 - k) * .9; g.fillText(i % 3 ? '*' : '+', -385 - k * 330, -40 - (i * 53 % 190) + k * 40);
  }
  g.restore(); g.globalAlpha = 1;
}

function espaco(t) {
  const baixo = W < H && !$('radio').hidden;   // em pé, o vídeo ocupa o alto da tela
  const m = Math.min(W, H), z = entre(4.9, 6.3, t), k = suave(entre(0, 5.3, t));
  g.fillStyle = '#02030a'; g.fillRect(0, 0, W, H);
  g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (const n of flocos) {                    // estrelas passando para trás
    const x = ((n.x - t * .05 * n.z) % 1 + 1) % 1;
    g.globalAlpha = .3 + n.z * .6; g.font = `${7 + n.z * 7}px ${FONTE}`;
    g.fillText(n.z > .85 ? '+' : '.', x * W, n.y * H);
  }
  g.globalAlpha = 1; g.imageSmoothingEnabled = false;
  const bola = (c, x, y, r) => g.drawImage(c.cv, x - r, y - r, r * 2, r * 2);
  bola(pecas.lua, W * (.24 - t * .012), H * (baixo ? .45 : .27), m * .11);
  const tx = W * (.7 - .2 * z), ty = H * (.64 - .14 * z), r = m * (.2 + .09 * k) * Math.exp(z * z * Math.log(2.6 * Math.max(W, H) / m / .29));
  bola(pecas.terra, tx, ty, r);
  g.imageSmoothingEnabled = true;
  if (k < 1) {
    const some = entre(3.6, 5.3, t), larg = Math.min(1, W * .85 / (750 * s));
    comboio(curva([-.45 * W, .35 * W, .75 * W, tx], k), curva(baixo ? [.6 * H, .47 * H, .44 * H, ty] : [.5 * H, .2 * H, .3 * H, ty], k),
      larg * (.95 - .9 * some), -.22 + .75 * k, t, true);
  }
  g.fillStyle = '#e8f2ff'; g.globalAlpha = entre(5.8, 6.3, t); g.fillRect(0, 0, W, H); g.globalAlpha = 1;
}

// Recados passando no céu, atrás da árvore, sem cruzar o texto da página.
function arrumarPistas() {
  if (!W) return;                              // a tela ainda não foi medida; iniciar() chama de novo
  const tam = Math.max(14, Math.min(24, 24 * s)), m = texto.getBoundingClientRect(), deitado = W >= H;
  const alto = deitado ? tam * 1.4 : m.bottom + tam, chao = oy + 970 * s, passo = tam * 2.3;
  const n = Math.max(1, Math.min(7, Math.floor((chao - alto) / passo) + 1));
  pistas = Array.from({length: n}, (_, i) => {
    const y = alto + i * (n > 1 ? (chao - alto) / (n - 1) : 0);
    const livre = !deitado || y < m.top - tam || y > m.bottom + tam;
    return {y, tam, x0: livre ? 0 : m.right, v: (deitado ? 46 : 34) * (1 + (i * 37 % 10) / 25), itens: [], ciclo: 1};
  });
  g.font = `700 ${tam}px ${FONTE}`;
  const letra = g.measureText('M').width;
  recados.forEach((r, i) => {                  // o mais novo ocupa a primeira pista
    const p = pistas[i % n], l = (r.texto.length + r.nome.length + 3) * letra;
    p.itens.push({r, l, ini: p.soma || 0}); p.soma = (p.soma || 0) + l + letra * 6; p.maior = Math.max(p.maior || 0, l);
  });
  for (const p of pistas) p.ciclo = Math.max(p.soma || 1, W - p.x0 + (p.maior || 0) + letra * 4);
  pistas.letra = letra;
}
function passarRecados(t) {
  g.textAlign = 'left'; g.textBaseline = 'middle';
  for (const [i, p] of pistas.entries()) {
    if (!p.itens.length) continue;
    g.save(); g.beginPath(); g.rect(p.x0, p.y - p.tam, W - p.x0, p.tam * 2); g.clip();
    g.font = `700 ${p.tam}px ${FONTE}`; g.globalAlpha = .92;
    for (const {r, l, ini} of p.itens) {
      const anda = t * p.v + p.ciclo * (.55 + i * .13) - ini, x = W - ((anda % p.ciclo) + p.ciclo) % p.ciclo;
      if (x + l < p.x0) continue;
      g.fillStyle = '#ffd76a'; g.fillText(r.nome + ':', x, p.y);
      g.fillStyle = ['#eef2fa', '#bfe3ff', '#ffd3e0', '#d3f5c9'][i % 4]; g.fillText(r.texto, x + (r.nome.length + 2) * pistas.letra, p.y);
    }
    g.restore();
  }
  g.globalAlpha = 1; g.textAlign = 'center';
}

const LEGENDAS = [[0, 'Em algum lugar do espaço...'], [3, 'Olha a Terra ali!'], [4.9, 'Segura, que vai descer!'], [6.6, 'Au au au!'], [8.8, 'Chegou o ' + D.nome + '!'], [10.2, 'Agora a árvore...'], [11.8, 'E os presentes!']];

function quadro(ms) {
  const t = ms / 1000, forca = ms - danca < 3500 ? 40 : 5;
  let q = esperando ? 0 : intro === null ? 99 : (ms - intro) / 1000;
  if (intro !== null && q >= FIM) { chegou(); q = 99; }
  if (q < FIM && !esperando) {
    const l = LEGENDAS.findLast(l => q >= l[0]) || LEGENDAS[0];
    if ($('legenda').textContent !== l[1]) $('legenda').textContent = l[1];
  }
  const cresce = entre(10.2, 11.7, q), broto = cresce >= 1 ? 1 : 1 - Math.exp(-6 * cresce) * Math.cos(cresce * 11);
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.globalAlpha = 1;
  if (q < 6.3) { g.setTransform(dpr, 0, 0, dpr, 0, 0); espaco(Math.max(0, q)); return; }
  g.drawImage(ceu, 0, 0);
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.textAlign = 'center'; g.textBaseline = 'middle';
  // estrelas do céu
  g.fillStyle = '#fff'; g.font = `${Math.max(12, 24 * s)}px ${FONTE}`;
  for (const b of brilhos) {
    g.globalAlpha = Math.max(0, Math.sin(t * b.v + b.fase)) * .85;
    const y = b.y * H; if (y < oy + 990 * s) g.fillText('+', b.x * W, y);
  }
  if (q === 99) passarRecados(t);
  // clarão da estrela, preso na ponta
  const [ex, ey] = D.estrela, bx = ox + (ex + balanco(ey, t, forca)) * s, by = oy + (D.base - (D.base - ey) * broto) * s;
  const halo = g.createRadialGradient(bx, by, 0, bx, by, 190 * s);
  halo.addColorStop(0, '#ffd76a99'); halo.addColorStop(1, '#ffd76a00');
  g.globalAlpha = (.75 + .25 * Math.sin(t * 2)) * Math.min(1, broto); g.fillStyle = halo;
  g.fillRect(bx - 190 * s, by - 190 * s, 380 * s, 380 * s);
  // árvore: cada linha de letras desliza um pouco
  g.globalAlpha = 1;
  const faixa = copa.cv.height / copa.n;
  for (let r = 0; broto > .01 && r < copa.n; r++) {
    const y = copa.y + r * copa.ch, a = Math.round(r * faixa), b = Math.round((r + 1) * faixa);
    g.drawImage(copa.cv, 0, a, copa.cv.width, b - a, ox + (copa.x + balanco(y, t, forca)) * s,
      broto === 1 ? oy + copa.y * s + a / dpr : oy + (D.base - (D.base - y) * broto) * s, copa.cv.width / dpr, (b - a) / dpr * broto + (broto === 1 ? 0 : 1));
  }
  g.font = `700 ${24 * s}px ${FONTE}`;
  if (broto === 1) D.luzes.forEach(([x, y, cor], i) => {
    const a = .5 + .5 * Math.sin(t * (forca > 20 ? 12 : 2.6) + i % 3 * 2.1);
    const px = ox + (x + balanco(y, t, forca)) * s, py = oy + y * s;
    g.fillStyle = cor;
    g.globalAlpha = a * .35; g.beginPath(); g.arc(px, py, 13 * s, 0, 7); g.fill();
    g.globalAlpha = .35 + a * .65; g.fillText('*', px, py);
  });
  // Noel e presentes; quem foi tocado dá um pulinho
  g.globalAlpha = 1;
  if (q < 11.8) {                              // o trenó pousa, espera o Noel descer e vai embora
    const k = 1 - (1 - entre(6.4, 8.6, q)) ** 1.35, sai = entre(9.7, 11.8, q) ** 2, fora = -ox / s - 480;
    const x = fora + (500 - fora) * k + sai * ((W - ox) / s + 500), y = 230 + 965 * suave(k) - sai * 700;
    comboio(ox + x * s, oy + y * s, .6 + .4 * k, .3 * (1 - k) - .35 * Math.min(1, sai * 3), q > 8.6 && q < 9.7 ? 0 : t, q < 8.7);
  }
  bichos.forEach((b, i) => {
    let dx = 0, dy = 0;
    if (q < 99) {
      const k = i ? entre(11.7 + i * .22, 12.4 + i * .22, q) : entre(8.7, 9.6, q);
      if (!k) return;
      if (i) dy = k < .6 ? -(1 - (k / .6) ** 2) * 1300 : -Math.sin((k - .6) / .4 * Math.PI) * 60;   // cai e quica
      else { dx = -420 * (1 - k); dy = -Math.sin(k * Math.PI) * 300; }
    }
    const d = (ms - (pulo[i] ?? -1e9)) / 450, alto = d < 1 ? Math.sin(d * Math.PI) * 46 : Math.abs(Math.sin(t * 1.5 + i * 1.3)) * 3;
    g.drawImage(b.cv, ox + (b.x + dx) * s, oy + (b.y + dy - alto) * s, b.cv.width / dpr, b.cv.height / dpr);
  });
  // cronômetro dos presentes
  if (q > 13 && trancado()) {
    const tam = Math.max(13, 24 * s), txt = 'presentes abrem em ' + falta(), y = oy + 1350 * s + tam * .9;
    g.globalAlpha = 1; g.font = `700 ${tam}px ${FONTE}`;
    const l = g.measureText(txt).width + tam * 1.4;
    g.fillStyle = '#05070e'; g.fillRect(ox + 540 * s - l / 2, y - tam * .75, l, tam * 1.5);
    g.fillStyle = '#ffd76a'; g.fillText(txt, ox + 540 * s, y);
  }
  if (q > 13 && dono?.presente) {               // a primeira caixa é de quem abriu a carta
    const b = D.caixas[0], tam = Math.max(12, 22 * s), txt = 'Para: ' + dono.nome;
    g.globalAlpha = 1; g.font = `700 ${tam}px ${FONTE}`;
    const l = g.measureText(txt).width + tam, x = Math.max(l / 2 + 4, ox + (b.x + b.linhas[0].length * b.cw / 2) * s), y = oy + (b.y + b.linhas.length * b.ch * .8) * s;
    g.fillStyle = '#ffd76a'; g.fillRect(x - l / 2, y - tam * .75, l, tam * 1.5); g.fillStyle = '#05070e'; g.fillText(txt, x, y);
  }
  // neve caindo
  g.fillStyle = '#fff';
  for (const n of flocos) {
    const y = (n.y + t * .045 * n.z) % 1, x = n.x * W + Math.sin(t * .7 + n.fase) * 14 * n.z;
    g.globalAlpha = .3 + n.z * .55; g.font = `${8 + n.z * 8}px ${FONTE}`;
    g.fillText(n.z > .75 ? '*' : '.', x, y * (H + 20) - 10);
  }
  if (q < 7) { g.fillStyle = '#e8f2ff'; g.globalAlpha = 1 - entre(6.3, 7, q); g.fillRect(0, 0, W, H); }
}

function partir() {                            // começa a chegada do trenó
  clearInterval(falando); $('balao').hidden = true; document.body.classList.remove('espera', 'fala');
  intro = performance.now(); document.body.classList.add('chegada');
  mover(true);
}
function chegou() {
  intro = null; document.body.classList.remove('chegada'); falar();
}
$('pular').addEventListener('click', () => { chegou(); if (!movendo) quadro(performance.now()); });
$('denovo').addEventListener('click', partir);

function andar(ms) { if (!$('envelope').open && !$('brinde').open) quadro(ms); pedido = movendo ? requestAnimationFrame(andar) : 0; }
function iniciar() { cancelAnimationFrame(pedido); medir(); andar(performance.now()); }
function mover(liga) {
  movendo = liga; cancelAnimationFrame(pedido); if (movendo) pedido = requestAnimationFrame(andar);
}

// Envelope em caracteres. Medidas em um quadro de 100 x 100; o corpo vai de y 46 a 96.
const TEMAS = {
  natal: {papel: '#efe2c6', dobra: '#cdb98f', forro: '#a50f24', forro2: '#7d0a1a', carta: '#fbf5e6', tinta: '#a8946c', selo: '#c4122a', brilho: '#ff5a6c', listra: ['#c4122a', '#efe2c6', '#1c7a3c', '#efe2c6'], nome: '#5a1420'},
  grunge: {papel: '#efe6ac', dobra: '#b3a566', forro: '#7a1628', forro2: '#5c0f1e', carta: '#050505', tinta: '#ffe21a', listra: ['#7a1628', '#efe6ac'], nome: '#6b1022', veio: ['#b9ad72', '#d6cc92'], risco: 'rachado'},
  vazio: {papel: '#2a1245', dobra: '#8a4fd0', forro: '#c93bbd', forro2: '#8f2690', carta: '#12061f', tinta: '#f3a0ff', listra: ['#e04bd0', '#2a1245', '#6a35b8', '#2a1245'], nome: '#ffd6ff', veio: ['#7a48b4', '#3d2063'], risco: 'casulo'},
  celeste: {papel: '#f7efd2', dobra: '#c9a13a', forro: '#d99a1c', forro2: '#b0760e', carta: '#fffaf0', tinta: '#7a4a00', listra: ['#d9a520', '#f7efd2'], nome: '#7a4a00', veio: ['#d2b45c', '#f0dfa4'], risco: 'raios'},
  bomba: {papel: '#c8ab74', dobra: '#7c6538', forro: '#3b4a2a', forro2: '#2a3620', carta: '#14180f', tinta: '#a6e85a', listra: ['#e08a1c', '#1c1c1c'], nome: '#2a2010', veio: ['#8f7748', '#ad9058'], risco: 'camuflado'},
  torre: {papel: '#1f3a44', dobra: '#5f97a0', forro: '#b5361c', forro2: '#7d2212', carta: '#2a1a12', tinta: '#ffcf78', listra: ['#d9a441', '#1f3a44'], nome: '#ffe2a8', veio: ['#3f6a75', '#2a4d58'], risco: 'tijolo'},
  besouro: {papel: '#26354f', dobra: '#7f9cc4', forro: '#0d1626', forro2: '#1a2942', carta: '#0a1220', tinta: '#cfe4ff', listra: ['#cfe4ff', '#26354f'], nome: '#eaf4ff', veio: ['#5676a4', '#30446a'], risco: 'chuva'},
  faroeste: {papel: '#3d1a2e', dobra: '#e0975a', forro: '#d9482a', forro2: '#a82c4e', carta: '#1c0d18', tinta: '#ffc98a', listra: ['#ff6f91', '#3d1a2e', '#ff9d3c', '#3d1a2e'], nome: '#ffe6bd', veio: ['#8a3f4a', '#5a2638'], risco: 'madeira'},
  lobo: {papel: '#c99f66', dobra: '#7d5a30', forro: '#2c6b35', forro2: '#1d4a26', carta: '#10160f', tinta: '#b9f5a0', listra: ['#4a5468', '#c99f66', '#2c6b35', '#c99f66'], nome: '#2b1a0a', veio: ['#a07a45', '#b58b54'], risco: 'dunas'},
  relogio: {papel: '#2a1420', dobra: '#e86aa6', forro: '#c2477f', forro2: '#8a2c5a', carta: '#140a10', tinta: '#ffc4dc', listra: ['#ff7ab8', '#140a10', '#d0a040', '#140a10'], nome: '#ffe3ef', veio: ['#7a2f52', '#4c1d35'], risco: 'renda'},
  foguete: {papel: '#151a26', dobra: '#ff7a1c', forro: '#b81418', forro2: '#7d0c10', carta: '#0d0d0f', tinta: '#ffbe82', listra: ['#2f86ff', '#151a26', '#ff7a1c', '#151a26'], nome: '#ffffff', veio: ['#34508a', '#1c2a4a'], risco: 'vento'},
};
// Carinha torta desenhada para a Isa: olhos de X, língua e gorro. u e v vão de -1 a 1; devolve a parte.
function careta(u, v, t, traco) {
  const perto = (ax, ay, bx, by) => {
    const k = Math.max(0, Math.min(1, ((u - ax) * (bx - ax) + (v - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)));
    return Math.hypot(u - ax - k * (bx - ax), v - ay - k * (by - ay)) < traco;
  };
  const mexe = .02 * Math.sin(t * 5);
  if (Math.hypot(u - .66, v + .62 - mexe) < .13) return 'pompom';
  if (v > -.62 && v < -.45 && Math.abs(u + .02) < .58) return 'pelo';
  if (v <= -.62 && v > -1 && u > -.5 + (-.62 - v) * 1.1 && u < .5 + (-.62 - v) * .45) return 'gorro';
  if (u > .5 && u < .72 && v > -.98 && v < -.62) return 'gorro';
  const a = Math.atan2(v - .15, u), r = Math.hypot(u, (v - .15) * 1.12), borda = .78 + .035 * Math.sin(a * 3 + 1) + .02 * Math.sin(a * 7);
  if (Math.abs(r - borda) < traco) return 'traco';
  if (r > borda) return '';
  for (const [x, y, m] of [[-.3, -.1, .13], [.27, -.14, .16]])
    if (perto(x - m, y - m + mexe, x + m, y + m) || perto(x + m, y - m, x - m, y + m + mexe)) return 'traco';
  const boca = .36 + .17 * Math.cos(u * 2.6) + .025 * Math.sin(u * 17 + t * 3);
  if (Math.abs(u) < .5 && Math.abs(v - boca) < traco) return 'traco';
  if (u > .05 && u < .33 && v > boca && v < boca + .24 - (u - .19) ** 2 * 5) return Math.abs(u - .19) < traco * .6 ? 'traco' : 'lingua';
  return 'dentro';
}
const CORES = {traco: '#ffe21a', gorro: '#e02238', pelo: '#ffffff', pompom: '#ffffff', lingua: '#ff6b7d'};
const LETRAS = {traco: '@', gorro: '%', pelo: '*', pompom: 'O', lingua: '=', dentro: ''};
function desenharCareta(cv, t) {
  const c = cv.getContext('2d'), n = 75, m = 34, lw = cv.width / n, lh = cv.height / m;
  c.fillStyle = '#0a0a0a'; c.fillRect(0, 0, cv.width, cv.height);
  c.font = `700 ${lh}px ${FONTE}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  for (let r = 0; r < m; r++) for (let k = 0; k < n; k++) {
    const p = careta(((k + .5) / n * 2 - 1) * 1.45, ((r + .5) / m * 2 - 1) * 1.03, t, .05);
    if (!CORES[p]) continue;
    c.globalAlpha = .45; c.fillStyle = CORES[p]; c.fillRect(k * lw, r * lh, lw + 1, lh + 1);
    c.globalAlpha = 1; c.fillText(LETRAS[p], (k + .5) * lw, (r + .5) * lh);
  }
}
// Desenhos miúdos do envelope, um caractere por ponto da grade (1,1 x 1,95).
const ROSTO = ['..........rrrrrrrr.......', '........rrrrrrrrrrrr.....', '......rrrrrrrrrrrrrrww...', '....wwwwwwwwwwwwwwwwww...', '...yy...............yy...', '..yy..y...y...y...y..yy..', '..y....y.y.....y.y....y..', '..y.....y.......y.....y..', '..y....y.y.....y.y....y..', '..yy..y...y...y...y..yy..', '...y.................y...', '...yy..yyyyyyyyyyy..yy...', '....yy......lyl....yy....', '......yy....lll..yy......', '........yyyyyyyyy........'];
const CORACAO = ['..###...###..', '.#####.#####.', '.###########.', '..#########..', '....#####....', '......#......'];
const ponto = (d, x, y) => d[Math.round(y / 1.95 + (d.length - 1) / 2)]?.[Math.round(x / 1.1) + (d[0].length - 1) / 2];
const TINTA = {r: ['%', '#e02238'], w: ['*', '#ffffff'], y: ['@', '#ffe21a'], l: ['=', '#ff6b7d']};
// Rachaduras do papel: linhas tortas deitadas, com falhas, e umas poucas em pé ligando uma na outra.
function rachado(x, y) {
  for (let i = 0; i < 7; i++) {
    if (Math.sin(x * .085 + i * 1.9) > -.35 && Math.abs(y - 49 - i * 7 - 1.9 * Math.sin(x * .17 + i * 2.3) - .9 * Math.sin(x * .5 + i)) < .98) return true;
    if (Math.abs(y - 53 - i * 7) < 4 && Math.abs(x - 14 - (i * 37 % 74) - 1.6 * Math.sin(y * .5 + i)) < .56) return true;
  }
  return false;
}
// Textura do papel de cada tema: diz se o ponto faz parte do risco.
const RISCOS = {
  rachado,
  casulo: (x, y) => Math.abs(Math.sin(x * .3 + Math.sin(y * .35) * 1.4) * Math.sin(y * .42 + Math.sin(x * .2))) < .1,
  raios: (x, y) => Math.floor((Math.atan2(y - 60, (x - 50) * .8) + Math.PI) / Math.PI * 14) % 2 === 0,
  camuflado: (x, y) => { const a = Math.floor(x / 3.3), b = Math.floor(y / 3.9); return Math.sin(a * .9 + Math.sin(b * 1.3) * 2) + Math.sin(b * .8 + a * .35) > .75; },
  tijolo: (x, y) => { const f = Math.floor((y - 46) / 5.85); return (y - 46) % 5.85 < 1.95 || (x + (f % 2) * 5.5) % 11 < 1.1; },
  chuva: (x, y) => { const a = Math.floor(x / 1.1); return a * 7 % 5 === 0 && (y + a * 13 % 17) % 13 < 7; },
  renda: (x, y) => (x + y * .564 + 200) % 8.8 < 1.1 || (x - y * .564 + 200) % 8.8 < 1.1,
  madeira: (x, y) => { const f = Math.floor((y - 46) / 7.8); return (y - 46) % 7.8 < 1.95 || (Math.sin(x * .12 + f * 2) > .55 && Math.abs((y - 46) % 7.8 - 4.9) < 1); },
  dunas: (x, y) => (y + 3 * Math.sin(x * .11) + 1.2 * Math.sin(x * .27 + 1) + 40) % 7.8 < 1.95,
  vento: (x, y) => { const f = Math.floor(y / 1.95); return f % 3 === 0 && (x + f * 23) % 31 < 17; },
};
// O que aparece em cada ponto do envelope: aba vai de 1 (fechada) a -1 (aberta); sobe, de 0 a 1.
function pontoDoEnvelope(x, y, e) {
  const {T, tema, aba, sobe, solto} = e, dx = Math.abs(x - 50), corpo = y >= 46 && y <= 96 && dx <= 42, vinco = 1 - dx / 42;
  const lado = x < 50 ? -1 : 1, sx = x - 50 - lado * solto * 16, sy = y - 70 - solto * solto * 34, raio = 11;
  if (tema === 'natal' && solto < 1 && (!solto || sx * lado > 0) && Math.hypot(sx, sy) < raio) {
    const d = Math.hypot(sx, sy);                // cera com um coração
    return ponto(CORACAO, sx, sy) === '#' ? ['@', '#ffe9c9'] : [d > raio - 1.6 ? '#' : '%', d > raio - 1.6 ? T.brilho : T.selo];
  }
  const naAba = aba > 0 ? y >= 46 && y <= 46 + 30 * aba * vinco && dx <= 42 : y < 46 && y >= 46 + 30 * aba * vinco && dx <= 42;
  const beiraAba = Math.abs(y - (46 + 30 * aba * vinco)) < 1.7;
  const veio = T.risco && RISCOS[T.risco](x, y);
  if (aba > 0 && naAba) return beiraAba ? [x < 50 ? '\\' : '/', T.dobra] : veio ? ['%', ...T.veio] : ['~', T.papel];
  if (corpo && y >= 46 + 28 * vinco) {
    if (dx > 39 || y > 93) return ['#', T.listra[Math.floor((x + y) / 5) % T.listra.length]];
    if (y < 46 + 28 * vinco + 1.7) return [x < 50 ? '\\' : '/', T.dobra];
    return veio ? ['%', ...T.veio] : [':', T.papel];
  }
  const topo = 52 - 50 * sobe;
  if (dx <= 36 && y >= topo && y <= topo + 44) {
    if (dx > 34.4 || y < topo + 2.4) return ['#', T.tinta];
    if (tema === 'grunge') return TINTA[ponto(ROSTO, x - 50, y - topo - 21)] || ['.', '#2b2700', T.carta];
    if (tema !== 'natal') return [' ', T.carta, T.carta];
    const h = y - topo;
    if (h > 5 && h < 25 && dx < (h < 22 ? (h - 5) * .62 : 1.6)) return h < 8 ? ['*', '#e0a100'] : h < 22 ? [(Math.floor(x) * 7 + Math.floor(y) * 3) % 5 ? '^' : 'o', (Math.floor(x) * 7 + Math.floor(y) * 3) % 5 ? '#1c7a3c' : '#c4122a'] : ['H', '#6b4424'];
    return h > 27 && Math.floor(h / 2.5) % 2 && dx < 28 ? ['-', T.tinta] : [' ', T.carta];
  }
  if (corpo) return ['x', (Math.floor(x / 4) + Math.floor(y / 4)) % 2 ? T.forro : T.forro2];
  if (naAba) return beiraAba ? [x < 50 ? '/' : '\\', T.dobra] : ['x', (Math.floor(x / 4) + Math.floor(y / 4)) % 2 ? T.forro : T.forro2];
  return null;
}
let selo = null, cartaNova = null, aberto = 0, chegada = 0, roda = 0;
function quadroEnvelope(ms) {
  const cv = $('ecv'), c = cv.getContext('2d'), lado = cv.width, T = TEMAS[cartaNova.tema];
  const t = ms / 1000, cai = movendo ? Math.min(1, (ms - chegada) / 900) : 1, q = aberto ? (ms - aberto) / 1000 : 0;
  const quica = cai < .6 ? (cai / .6) ** 2 : 1 - Math.sin((cai - .6) / .4 * Math.PI) * .09;
  const pisca = !aberto && cai === 1 && movendo ? Math.max(0, Math.sin(t * 2.4)) ** 8 : 0;
  const e = {T, tema: cartaNova.tema, aba: Math.cos(suave(entre(.15, .8, q)) * Math.PI), sobe: suave(entre(.7, 1.7, q)), solto: entre(0, .75, q)};
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, lado, lado);
  c.scale(lado / 100, lado / 100);
  // cai pelo CSS, para não ser cortado na borda do desenho
  cv.style.transform = `translateY(${(quica - 1) * 110}dvh) rotate(${(1 - cai) * -.35 + pisca * Math.sin(t * 34) * .022}rad)`;
  const lw = 1.1, lh = 1.95;
  c.font = `700 ${lh * 1.05}px ${FONTE}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  for (let y = 0; y < 97; y += lh) for (let x = 7.5; x < 93; x += lw) {
    const p = pontoDoEnvelope(x + lw / 2, y + lh / 2, e); if (!p) continue;
    const claro = p[1] === T.papel || p[1] === T.carta;   // papel: chapado, com a letra só de textura
    c.fillStyle = p[2] || p[1]; c.globalAlpha = 1;
    if (!claro && !p[2]) { c.fillStyle = '#05070e'; c.fillRect(x, y, lw + .12, lh + .12); c.fillStyle = p[1]; c.globalAlpha = .55; }
    c.fillRect(x, y, lw + .12, lh + .12);
    c.globalAlpha = 1; c.fillStyle = claro ? T.dobra : p[1]; if (claro) c.globalAlpha = .55;
    c.fillText(p[0], x + lw / 2, y + lh / 2);
  }
  if (selo && cartaNova.tema !== 'grunge' && e.sobe > 0 && e.aba < 0) {   // o mesmo desenho na carta, atrás do bolso
    const alt = Math.min(33, 58 * selo.h / selo.w), larg = alt * selo.w / selo.h;
    c.save(); c.beginPath(); c.moveTo(8, -20); c.lineTo(92, -20); c.lineTo(92, 46); c.lineTo(50, 74); c.lineTo(8, 46); c.clip();
    c.drawImage(selo.cv, 50 - larg / 2, 74 - 50 * e.sobe - alt / 2, larg, alt); c.restore();
  }
  if (selo && e.solto < 1) {                               // o selo rasga ao meio e cai
    const a = selo, alt = Math.min(43, 62 * a.h / a.w), larg = alt * a.w / a.h, cai2 = e.solto;
    c.globalAlpha = 1 - cai2 ** 3;
    for (const l of cai2 ? [-1, 1] : [0]) {
      c.save(); c.translate(50 + l * cai2 * 18, 65 + cai2 * cai2 * 36); c.rotate(l * cai2 * .5);
      if (l) { c.beginPath(); c.rect(l < 0 ? -50 : 0, -50, 50, 100); c.clip(); }
      c.drawImage(a.cv, -larg / 2, -alt / 2, larg, alt); c.restore();
    }
  }
  c.globalAlpha = 1; c.fillStyle = T.nome; c.font = `700 ${Math.min(6, 68 / (cartaNova.nome.length + 6) / .6)}px ${FONTE}`;
  c.fillText('Para: ' + cartaNova.nome, 50, 89.5);
  if (q > .1 && q < 1.7) for (let i = 0; i < 26; i++) {   // faíscas quando o selo quebra
    const a = i * 2.4, k = q - .1, v = 26 + i * 7 % 30;
    c.globalAlpha = Math.max(0, 1 - k / 1.5); c.fillStyle = i % 2 ? '#ffffff' : '#ffd76a'; c.font = `700 4px ${FONTE}`;
    c.fillText(i % 3 ? '*' : '+', 50 + Math.cos(a) * v * k * 1.3, 73 + Math.sin(a) * v * k + 16 * k * k);
  }
  c.globalAlpha = 1;
  if (q > 2) { fecharEnvelope(); return; }
  if (movendo) roda = requestAnimationFrame(quadroEnvelope);
}
function fecharEnvelope() {                    // a carta sai e toma a tela
  const c = cartaNova; $('envelope').close(); mostrarCarta(c);
}
function mostrar(c, espera) {
  if (!c.nome) { mostrarCarta(c, espera); return; }
  setTimeout(() => {
    if ($('carta').open) $('carta').close();
    cancelAnimationFrame(roda); cartaNova = c; aberto = 0; chegada = performance.now();
    $('eabre').setAttribute('aria-label', 'Abrir a carta de ' + c.nome); $('edica').textContent = '>> toca para abrir <<';
    if (!$('envelope').open) $('envelope').showModal();
    $('ecv').width = $('ecv').height = Math.round($('ecv').clientWidth * Math.min(devicePixelRatio || 1, 2));
    selo = D.selos[c.tema] ? recorte(D.selos[c.tema], .75, $('ecv').width * .6 / 450) : null;
    quadroEnvelope(chegada);
  }, espera);
}
$('eabre').addEventListener('click', () => {
  if (aberto) return;
  if (!movendo) { fecharEnvelope(); return; }
  aberto = performance.now(); $('edica').textContent = '';
});
$('envelope').addEventListener('click', e => { if (e.target === $('envelope')) $('envelope').close(); });
$('envelope').addEventListener('close', () => cancelAnimationFrame(roda));

// Música própria da carta: a do site espera e volta quando a carta fecha.
const YT = 'https://www.youtube-nocookie.com';
const mandar = (f, func) => f?.contentWindow?.postMessage(JSON.stringify({event: 'command', func, args: []}), YT);
let faixa = null, balanca = 0;
function tocarFaixa(c) {
  $('cmusica').hidden = !c.musica; if (!c.musica) return;
  if (location.protocol === 'file:') { $('cfaixa').textContent = 'Sua música é ' + c.faixa + '. Ela toca aqui quando o site estiver no ar.'; return; }
  $('cfaixa').textContent = 'Tocando pra você: ' + c.faixa;
  mandar($('radio').querySelector('iframe'), 'pauseVideo'); audio?.suspend();
  faixa = document.createElement('iframe'); faixa.title = c.faixa + ' no YouTube';
  faixa.allow = 'autoplay; encrypted-media; picture-in-picture'; faixa.referrerPolicy = 'strict-origin-when-cross-origin';
  faixa.src = `${YT}/embed/${c.musica}?autoplay=1&playsinline=1&enablejsapi=1&origin=${encodeURIComponent(location.origin)}`;
  $('cmusica').append(faixa);
}
$('carta').addEventListener('close', () => {
  clearInterval(balanca);
  if (faixa) { faixa.remove(); faixa = null; mandar($('radio').querySelector('iframe'), 'playVideo'); audio?.resume(); }
});

// Presente de cada amigo: a caixa treme, abre, e o bonequinho sobe no pedestal.
let dono = null, brinde = null, abriu = 0, giro = 0, sorteio = 0;
const vestir = (el, T) => [['--tinta', T.tinta], ['--carta', T.carta], ['--borda', T.listra[0]], ['--titulo', T.titulo || T.tinta]].forEach(([k, v]) => el.style.setProperty(k, v));
const criar = (tag, txt = '', classe = '') => { const e = document.createElement(tag); e.textContent = txt; if (classe) e.className = classe; return e; };
function abrirPresente(c) {
  if (trancado()) { mostrarTranca(); return; }
  if ($('carta').open) $('carta').close();
  const p = c.presente, cv = $('bcv'), T = c.tema === 'natal' ? {...TEMAS.natal, tinta: '#5a1420'} : TEMAS[c.tema];
  vestir($('brinde'), T);
  $('bt').textContent = p.titulo; $('bx').textContent = p.texto; $('bitem').textContent = p.item;
  cv.setAttribute('aria-label', 'Bonequinho: ' + p.item);
  vale(p.vale); $('bjogo').replaceChildren(); clearTimeout(sorteio); JOGOS[p.jogo]?.(p, c);
  $('brinde').classList.remove('surpresa');     // o texto só aparece depois que a caixa abre
  if (!$('brinde').open) $('brinde').showModal();
  $('brinde').offsetHeight; $('brinde').classList.toggle('surpresa', movendo); $('brinde').scrollTop = 0;
  cv.width = cv.height = Math.round(cv.clientWidth * Math.min(devicePixelRatio || 1, 2));
  const b = D.bonecos[p.boneco], alt = b.linhas.length * b.ch, larg = b.linhas[0].length * b.cw;
  const e = cv.width * Math.min(.74 / alt, .86 / larg), i = 0;
  brinde = {T, b: recorte(b, .75, e), cx: recorte(D.caixas[i], .75, cv.width * .5 / (D.caixas[i].linhas[0].length * D.caixas[i].cw))};
  abriu = performance.now(); cancelAnimationFrame(giro); quadroBrinde(abriu);
}
function vale(txt) { $('bvale').hidden = !txt; $('bvale').textContent = txt ? 'VALE ' + txt : ''; }
function quadroBrinde(ms) {
  const cv = $('bcv'), c = cv.getContext('2d'), L = cv.width, {T, b, cx} = brinde, q = movendo ? (ms - abriu) / 1000 : 99;
  c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, L, L);
  // raios atrás do boneco
  const luz = entre(1.1, 1.7, q);
  for (let i = 0; i < 12; i++) {
    const a = i * Math.PI / 6 + (movendo ? q * .15 : 0);
    c.globalAlpha = luz * .16; c.fillStyle = T.listra[0]; c.beginPath(); c.moveTo(L / 2, L * .5);
    c.lineTo(L / 2 + Math.cos(a - .12) * L, L * .5 + Math.sin(a - .12) * L); c.lineTo(L / 2 + Math.cos(a + .12) * L, L * .5 + Math.sin(a + .12) * L); c.fill();
  }
  const sobe = suave(entre(1.05, 1.75, q));
  if (sobe > 0) {
    // pedestal de caracteres
    c.globalAlpha = sobe; const lt = L / 46; c.font = `700 ${lt * 1.7}px ${FONTE}`; c.textAlign = 'center'; c.textBaseline = 'middle';
    [15, 17, 19].forEach((m, r) => { for (let k = -m; k <= m; k++) { c.fillStyle = r ? T.dobra : T.listra[0]; c.fillText(r ? '#' : '=', L / 2 + k * lt, L * (.885 + r * .037)); } });
    // giro completo ao sair, depois um balanço de vitrine
    const vira = q < 2.9 ? Math.cos(entre(1.05, 2.9, q) * Math.PI * 4) : 1 - .1 * (1 - Math.cos((q - 2.9) * 1.6)), pula = q < 90 ? Math.abs(Math.sin((q - 2.9) * 2.2)) * L * .012 * entre(2.9, 3.4, q) : 0;
    const w = b.cv.width * (.25 + .75 * sobe) * (Math.abs(vira) < .06 ? .06 * Math.sign(vira || 1) : vira), h = b.cv.height * (.25 + .75 * sobe);
    c.globalAlpha = 1; c.save(); c.translate(L / 2, L * .875 - pula); c.scale(w / b.cv.width, h / b.cv.height); c.drawImage(b.cv, -b.cv.width / 2, -b.cv.height); c.restore();
  }
  const some = entre(1.05, 1.5, q);
  if (some < 1) {                              // a caixa treme cada vez mais e estoura
    const f = entre(0, 1.05, q), treme = Math.sin(q * 42) * f * .09, cresce = 1 + f * .08 + some * .7;
    c.globalAlpha = 1 - some; c.save(); c.translate(L / 2, L * .9); c.rotate(treme); c.scale(cresce, cresce); c.drawImage(cx.cv, -cx.cv.width / 2, -cx.cv.height); c.restore();
  }
  if (q > 1.05 && q < 3) for (let i = 0; i < 40; i++) {   // confete
    const a = i * 2.4, k = q - 1.05, v = L * (.25 + i * 7 % 30 / 90);
    c.globalAlpha = 1 - k / 1.95; c.fillStyle = ['#ffd76a', '#ee3846', '#ffffff', '#4fd17a'][i % 4]; c.font = `700 ${L * .04}px ${FONTE}`; c.textAlign = 'center';
    c.fillText('*+o#'[i % 4], L / 2 + Math.cos(a) * v * k * 1.2, L * .6 + Math.sin(a) * v * k + L * .16 * k * k);
  }
  c.globalAlpha = 1;
  if (movendo && $('brinde').open) giro = requestAnimationFrame(quadroBrinde);
}
const JOGOS = {
  placar(p) { $('bjogo').append(criar('p', '0 x 7', 'placar')); },
  mapa() {
    $('bjogo').append(criar('pre', '      /\\            /\\\n   __/  \\__ banco __/  \\\n  |  ???   |____|      |\n  |____  __|    |  ???  |\n       | |   ___|__   __|\n   ____| |__|  ???  | |\n  |  VOCÊ      |____| |\n  |  ESTÁ      |  ???  |\n  |  PERDIDO AQUI  ____|\n  |____________|__|'));
  },
  cartaz(p, c) {
    const d = criar('div', '', 'cartaz'), f = D.fotos[c.foto], i = criar('img'); i.alt = 'Foto de ' + c.nome; i.src = f ? f.jpg : '';
    d.append(criar('b', 'PROCURADO')); if (f) d.append(i); d.append(criar('b', c.nome), criar('span', 'Recompensa: 1 petisco')); $('bjogo').append(d);
  },
  roleta(p) {                                  // cada opção é "raridade|peso|nome"; o sorteio respeita o peso
    const itens = p.opcoes.map(o => { const [cor, peso, nome] = o.split('|'); return {cor, peso: +peso, nome}; });
    const soma = itens.reduce((a, i) => a + i.peso, 0), sortear = () => { let r = Math.random() * soma; return itens.find(i => (r -= i.peso) < 0) || itens[0]; };
    const fenda = criar('div', '', 'fenda'), ol = criar('ol'), bt = criar('button', 'abrir a caixa'), saiu = criar('p', '', 'saiu'), linha = criar('div');
    const casa = i => { const li = criar('li', '', i.cor); li.append(criar('span', i.cor === 'ouro' ? 'o=|====>' : "7=='=--"), criar('b', i.nome)); return li; };
    const LARGO = 128, FIM_FITA = 42, encher = premio => ol.replaceChildren(...Array.from({length: FIM_FITA + 6}, (_, k) => casa(k === FIM_FITA ? premio : sortear())));
    const parar = (k, sobra) => `translateX(${fenda.clientWidth / 2 - (k + .5) * LARGO - sobra}px)`;
    vale(''); saiu.setAttribute('role', 'status'); ol.setAttribute('aria-hidden', 'true'); bt.type = 'button';
    fenda.append(ol); linha.append(bt); $('bjogo').append(fenda, saiu, linha); encher(sortear());
    requestAnimationFrame(() => { ol.style.transform = parar(2, 0); });
    bt.addEventListener('click', () => {
      const premio = sortear(), dura = movendo ? 6000 : 0, sobra = (Math.random() - .5) * LARGO * .8;
      bt.disabled = true; saiu.textContent = ''; saiu.className = 'saiu'; encher(premio);
      ol.style.transition = 'none'; ol.style.transform = parar(2, 0); ol.offsetHeight;
      ol.style.transition = `transform ${dura}ms cubic-bezier(.08,.75,.12,1)`; ol.style.transform = parar(FIM_FITA, sobra);
      clearTimeout(sorteio);
      sorteio = setTimeout(() => {
        ol.children[FIM_FITA].classList.add('ganhou'); saiu.classList.add(premio.cor);
        saiu.textContent = premio.cor === 'ouro' ? `OURO! ${premio.nome}. Tira print, ninguém vai acreditar.` : `Veio: ${premio.nome} (${premio.cor}).`;
        bt.textContent = 'abrir outra'; bt.disabled = false; vale(p.vale);
        if (premio.cor === 'ouro' && movendo) abriu = performance.now() - 1050;   // o boneco comemora de novo
      }, dura + 80);
    });
  },
  cartas(p) { mao(p.opcoes.map(o => o.split('|')[0]), k => vale(p.opcoes[k].split('|')[1])); },
  copos(p) { mao(['copo 1', 'copo 2'], () => { const r = Math.random() < .5 ? 0 : 1; $('bvale').hidden = false; $('bvale').textContent = p.opcoes[r]; }); },
};
function mao(nomes, escolher) {                // uma escolha só; "abrir de novo" recomeça
  vale(''); const m = criar('div', '', 'mao');
  nomes.forEach((n, k) => {
    const b = criar('button', n); b.type = 'button';
    b.addEventListener('click', () => { [...m.children].forEach(x => { x.disabled = true; }); b.setAttribute('aria-pressed', 'true'); escolher(k); $('bvale').scrollIntoView({block: 'nearest'}); });
    m.append(b);
  });
  $('bjogo').append(m);
}
$('bfechar').addEventListener('click', () => $('brinde').close());
$('bdenovo').addEventListener('click', () => abrirPresente(dono));
$('brinde').addEventListener('click', e => { if (e.target === $('brinde')) $('brinde').close(); });
$('brinde').addEventListener('close', () => { cancelAnimationFrame(giro); clearTimeout(sorteio); });
$('cpresente').addEventListener('click', () => abrirPresente(dono));

// Cartas
function mostrarCarta(c, espera = 0) {
  const grunge = c.tema === 'grunge';
  $('carta').className = c.nome ? (c.tema === 'natal' ? 'papel' : 'tema ' + c.tema) + (movendo ? ' sai' : '') : '';
  $('cpara').hidden = !c.nome; $('cpara').textContent = 'Para: ' + c.nome;
  const T = TEMAS[c.tema], desenho = D.selos[c.tema];
  if (desenho) vestir($('carta'), T);
  if (c.nome) { dono = c; $('alvos').children[1]?.setAttribute('aria-label', 'Abrir o presente de ' + c.nome); }
  $('cpresente').hidden = !c.presente;
  $('ccara').hidden = !desenho; clearInterval(balanca);
  if (desenho && !grunge) {
    const cv = $('ccara'), k = cv.getContext('2d'), e = Math.min(cv.width / (desenho.linhas[0].length * desenho.cw), cv.height / (desenho.linhas.length * desenho.ch)), a = recorte(desenho, .75, e);
    k.clearRect(0, 0, cv.width, cv.height); k.drawImage(a.cv, (cv.width - a.cv.width) / 2, (cv.height - a.cv.height) / 2);
  }
  if (grunge) { desenharCareta($('ccara'), 0); if (movendo) balanca = setInterval(() => desenharCareta($('ccara'), performance.now() / 1000), 120); }
  leitor = c.nome || '';
  const f = D.fotos[c.foto], cv = $('cascii');
  $('ct').textContent = c.titulo; $('cx').textContent = c.texto;
  $('troca').hidden = cv.hidden = !f; $('cfoto').hidden = true; $('troca').textContent = 'ver a foto';
  if (f) {
    const e = 1200 / (f.linhas[0].length * f.cw);
    cv.width = 1200; cv.height = Math.round(f.linhas.length * f.ch * e);
    const k = cv.getContext('2d'); k.fillStyle = '#05070e'; k.fillRect(0, 0, cv.width, cv.height);
    pintar(k, f, e, 0, 0, .5);
    $('cfoto').src = f.jpg;
  }
  setTimeout(() => { if (!$('carta').open) $('carta').showModal(); $('carta').scrollTop = 0; tocarFaixa(c); }, espera);
}
function abrir(i) {
  const espera = movendo ? 420 : 0;            // deixa o pulinho aparecer
  pulo[i] = performance.now();
  if (i && trancado()) { setTimeout(mostrarTranca, espera); return; }
  if (i === 1 && dono?.presente) { setTimeout(() => abrirPresente(dono), espera); return; }
  if (i || !D.amigos.length) mostrar(D.cartas[i], espera);
  else setTimeout(() => { if (!$('lista').open) $('lista').showModal(); }, espera);
}
D.amigos.forEach(a => {
  const b = document.createElement('button'); b.type = 'button'; b.textContent = a.nome;
  b.addEventListener('click', () => { $('lista').close(); mostrar(a, 0); }); $('nomes').append(b);
});
$('lnoel').addEventListener('click', () => { $('lista').close(); mostrar(D.cartas[0], 0); });
$('lfechar').addEventListener('click', () => $('lista').close());
$('lista').addEventListener('click', e => { if (e.target === $('lista')) $('lista').close(); });
// Os textos valem os de cartas.json, lido na hora. Aberto do PC, ou com erro no arquivo, ficam os de cena.js.
const juntar = (t, entre) => Array.isArray(t) ? t.join(entre) : t;
function trocarTextos(cartas) {
  D.amigos.forEach(a => {
    const c = cartas[a.nome]; if (!c) return;
    if (c.titulo) a.titulo = c.titulo;
    if (c.texto) a.texto = juntar(c.texto, '\n\n');
    if (c.presente && a.presente) Object.assign(a.presente, c.presente, c.presente.texto ? {texto: juntar(c.presente.texto, '\n')} : {});
  });
}
if (location.protocol !== 'file:') fetch('cartas.json', {cache: 'no-cache'}).then(r => r.json()).then(trocarTextos)
  .catch(e => console.warn('cartas.json com erro, usando a cópia:', e.message));
// Link direto: index.html#fulano abre a carta do Fulano.
function peloLink() {
  const a = D.amigos.find(a => a.link === location.hash.slice(1).toLowerCase());
  if (a) { $('lista').close(); mostrar(a, 0); }
  return !!a;
}
addEventListener('hashchange', () => { if (intro === null) peloLink(); });

// Recado: monta o texto e entrega para o WhatsApp ou para a área de transferência.
function recado() {
  const nome = $('rnome').value.trim(), texto = $('rtexto').value.trim();
  if (!texto) { $('raviso').textContent = 'Escreve o recado primeiro.'; $('rtexto').focus(); return ''; }
  $('raviso').textContent = '';
  const site = location.protocol === 'file:' ? '' : '\n\n' + location.origin + location.pathname;
  return `*** FELIZ NATAL ***\n\n${texto}${nome ? '\n\n- ' + nome : ''}${site}`;
}
function abrirRecado(nome) {
  $('carta').close(); if (nome) $('rnome').value = nome;
  $('raviso').textContent = ''; $('recado').showModal();
}
// Banco dos recados (Firebase Realtime Database, só por HTTP). Sem endereço, fica só o WhatsApp.
const limpo = (v, n) => typeof v === 'string' ? v.replace(/\s+/g, ' ').trim().slice(0, n) : '';
// Os recados fixos vêm de recados.json, lido na hora; os do banco, se houver, entram na frente.
let fixos = [], doBanco = [];
const arrumarFixos = l => l.map((v, i) => ({id: 'fixo' + i, nome: limpo(v?.nome, 40), texto: limpo(v?.texto, 200)})).filter(v => v.nome && v.texto);
async function lerRecados() {
  const r = await fetch(`${D.banco}/recados.json?orderBy=${encodeURIComponent('"$key"')}&limitToLast=60`);
  if (!r.ok) throw new Error('banco respondeu ' + r.status);
  const novos = Object.entries(await r.json() || {}).sort(([a], [b]) => a < b ? 1 : -1)
    .map(([id, v]) => ({id, nome: limpo(v?.nome, 40), texto: limpo(v?.texto, 200)})).filter(v => v.nome && v.texto);
  if (novos.map(v => v.id).join() === doBanco.map(v => v.id).join()) return;
  doBanco = novos; soltarRecados();
}
function soltarRecados() {
  recados = [...doBanco, ...fixos]; arrumarPistas();
  $('rgalera').hidden = !recados.length;
  $('rlista').replaceChildren(...recados.map(v => {
    const li = document.createElement('li'), b = document.createElement('b');
    b.textContent = v.nome; li.append(b, v.texto); return li;
  }));
  if (!movendo && !esperando) quadro(performance.now());
}
const atualizar = () => lerRecados().catch(e => console.warn('Recados fora do ar:', e.message));
fixos = arrumarFixos(D.recados); soltarRecados();
if (location.protocol !== 'file:') fetch('recados.json', {cache: 'no-cache'}).then(r => r.json()).then(l => { fixos = arrumarFixos(l); soltarRecados(); })
  .catch(e => console.warn('recados.json com erro, usando a cópia:', e.message));
$('rceu').hidden = !D.banco;
if (D.banco) {
  $('rexplica').textContent = 'Seu recado vai passar no céu do site, com o seu nome, para todo mundo ver.';
  $('rzap').classList.remove('zap'); $('rzap').hidden = true;
  atualizar(); setInterval(() => { if (!document.hidden) atualizar(); }, 20000);
}
$('rceu').addEventListener('click', async () => {
  const nome = limpo($('rnome').value, 40), msg = limpo($('rtexto').value, 200), aviso = $('raviso');
  if (!nome) { aviso.textContent = 'Põe o seu nome.'; $('rnome').focus(); return; }
  if (!msg) { aviso.textContent = 'Escreve o recado primeiro.'; $('rtexto').focus(); return; }
  $('rceu').disabled = true; aviso.textContent = 'Mandando...';
  try {
    const r = await fetch(D.banco + '/recados.json', {method: 'POST', body: JSON.stringify({nome, texto: msg, quando: {'.sv': 'timestamp'}})});
    if (!r.ok) throw new Error('banco respondeu ' + r.status);
    $('rtexto').value = ''; aviso.textContent = 'Foi! Fecha aqui e olha para o céu.';
    atualizar();
  } catch (e) {
    console.warn(e.message); aviso.textContent = 'Não deu para mandar agora. Seu texto continua aqui, tenta de novo.';
  }
  $('rceu').disabled = false;
});
let leitor = '';
$('crecado').addEventListener('click', () => abrirRecado(leitor));
$('brecado').addEventListener('click', () => abrirRecado(''));
$('rfechar').addEventListener('click', () => $('recado').close());
$('rzap').addEventListener('click', e => {
  const r = recado();
  if (r) e.currentTarget.href = 'https://wa.me/?text=' + encodeURIComponent(r); else e.preventDefault();
});
$('rcopia').addEventListener('click', async () => {
  const r = recado(); if (!r) return;
  try { await navigator.clipboard.writeText(r); $('raviso').textContent = 'Copiado. Agora é só colar.'; }
  catch { $('raviso').textContent = 'Não deu para copiar. Seleciona o texto e copia na mão.'; }
});
$('troca').addEventListener('click', () => {
  const foto = $('cfoto').hidden;
  $('cfoto').hidden = !foto; $('cascii').hidden = foto; $('troca').textContent = foto ? 'ver em letras' : 'ver a foto';
});
$('fechar').addEventListener('click', () => $('carta').close());
$('carta').addEventListener('click', e => { if (e.target === $('carta')) $('carta').close(); });
[...D.cartas.map((c, i) => [i ? `Abrir o presente ${i}: ${c.titulo}` : c.titulo, () => abrir(i)]),
 ['Fazer a árvore dançar', () => { danca = performance.now(); mover(true); }]].forEach(([nome, acao]) => {
  const b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', nome);
  b.addEventListener('click', acao); $('alvos').append(b);
});

// Música: começa no toque de "soltar o trenó". É o player oficial do YouTube, que precisa ficar visível.
// Se ele não puder tocar (arquivo aberto do disco, vídeo bloqueado), entra Jingle Bells em 8 bits (domínio público).
let audio = null, tocando = false;
function oitoBits() {
  if (audio) return;
  const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
  audio = new AC();
  const N = {G3: 196, C: 261.6, D: 293.7, E: 329.6, F: 349.2, G: 392};
  const coro = 'E1 E1 E2 E1 E1 E2 E1 G1 C1.5 D.5 E4 F1 F1 F1.5 F.5 F1 E1 E1 E.5 E.5 ';
  const notas = (coro + 'E1 D1 D1 E1 D2 G2 ' + coro + 'G1 G1 F1 D1 C4').split(' ').map(n => [N[n[0]], +n.slice(1)]);
  const baixo = [N.C, N.C, N.C, N.C, N.F, N.C, N.D, N.G3, N.C, N.C, N.C, N.C, N.F, N.C, N.G3, N.C];
  const tempo = .29;
  const nota = (f, quando, dura, tipo, vol) => {
    const o = audio.createOscillator(), v = audio.createGain();
    o.type = tipo; o.frequency.value = f; o.connect(v); v.connect(audio.destination);
    v.gain.setValueAtTime(vol, quando); v.gain.exponentialRampToValueAtTime(.001, quando + dura * .95);
    o.start(quando); o.stop(quando + dura);
  };
  const volta = inicio => {
    let q = inicio;
    for (const [f, d] of notas) { nota(f * 2, q, d * tempo, 'square', .05); q += d * tempo; }
    baixo.forEach((f, i) => [0, 2].forEach(k => nota(f / 2, inicio + (i * 4 + k) * tempo, tempo * 1.6, 'triangle', .12)));
    setTimeout(() => volta(q), Math.max(0, (q - audio.currentTime - 1) * 1000));
  };
  volta(audio.currentTime + .1);
}
document.addEventListener('visibilitychange', () => { if (audio) document.hidden ? audio.suspend() : audio.resume(); });

function musica(pronta) {                      // chama pronta() quando o som começa, ou depois de 5 s
  let foi = false; const ir = () => { if (!foi) { foi = true; pronta(); } };
  if (!D.musica || location.protocol === 'file:') { oitoBits(); return ir(); }
  const r = $('radio'), f = document.createElement('iframe'), site = 'https://www.youtube-nocookie.com';
  f.title = 'Player da música no YouTube'; f.allow = 'autoplay; encrypted-media; picture-in-picture';
  f.referrerPolicy = 'strict-origin-when-cross-origin';
  f.src = `${site}/embed/${D.musica}?autoplay=1&loop=1&playlist=${D.musica}&playsinline=1&enablejsapi=1&origin=${encodeURIComponent(location.origin)}`;
  f.addEventListener('load', () => f.contentWindow.postMessage('{"event":"listening","id":1}', site));
  addEventListener('message', e => {
    if (e.origin !== site || e.source !== f.contentWindow) return;
    let m; try { m = JSON.parse(e.data); } catch { return; }
    if (m.event === 'onError') { r.hidden = true; document.body.classList.remove('comradio'); oitoBits(); iniciar(); ir(); }
    if ((m.info?.playerState ?? m.info) === 1) { tocando = true; $('dicaplay').hidden = true; ir(); }
  });
  r.prepend(f); r.hidden = false; document.body.classList.add('comradio'); iniciar();
  setTimeout(() => { if (!tocando && !r.hidden) $('dicaplay').hidden = false; ir(); }, 5000);
}

// Fala do Noel, letra por letra; depois dela vêm as cartas.
let falando = 0;
function falar() {
  const b = $('balao'), fim = () => {
    clearInterval(falando); falando = 0; b.hidden = true; document.body.classList.remove('fala');
    if (!peloLink() && !$('carta').open && !$('envelope').open && !$('recado').open) abrir(0);
  };
  clearInterval(falando); b.hidden = false; document.body.classList.add('fala');
  $('falado').textContent = ''; $('falaler').textContent = D.fala; $('quemfala').textContent = D.nome;
  let n = movendo ? 0 : D.fala.length;
  const espera = 45;                           // passos parados no fim, para dar tempo de ler
  $('falado').textContent = D.fala.slice(0, n);
  falando = setInterval(() => {
    n++; $('falado').textContent = D.fala.slice(0, n);
    if (movendo && n < D.fala.length && n % 9 === 0) pulo[0] = performance.now();
    if (n > D.fala.length + espera) fim();
  }, 50);
  $('cartas').onclick = fim;
}

// Cronômetro dos presentes
const abre = D.abrem ? Date.parse(D.abrem) : 0;
const trancado = () => Date.now() < abre;
function falta() {
  const x = Math.max(0, Math.ceil((abre - Date.now()) / 1000)), z = v => String(v).padStart(2, '0');
  return `${z(Math.floor(x / 3600))}:${z(Math.floor(x / 60) % 60)}:${z(x % 60)}`;
}
function quando() {
  const d = new Date(abre), hora = d.toLocaleTimeString('pt-BR', {hour: '2-digit', minute: '2-digit'});
  return (d.toDateString() === new Date().toDateString() ? 'hoje' : 'dia ' + d.toLocaleDateString('pt-BR', {day: '2-digit', month: '2-digit'})) + ' às ' + hora;
}
let relogio = 0;
function mostrarTranca() {
  const bater = () => {
    if (!trancado()) { clearInterval(relogio); $('tl').textContent = 'Já pode abrir!'; $('tq').textContent = 'Fecha aqui e abre o presente de novo.'; $('conta').textContent = '00:00:00'; return; }
    $('conta').textContent = falta();
  };
  $('tl').textContent = 'Ainda não!'; $('tq').textContent = `O doberman está de guarda. Volte ${quando()}.`;
  clearInterval(relogio); bater(); relogio = setInterval(bater, 500);
  if (!$('tranca').open) $('tranca').showModal();
}
$('tfechar').addEventListener('click', () => $('tranca').close());
$('tranca').addEventListener('close', () => clearInterval(relogio));

// Tela de início: o navegador só deixa tocar som depois de um toque.
$('soltar').addEventListener('click', () => {
  $('soltar').disabled = true; $('soltar').textContent = 'acordando as renas...';
  musica(() => { $('inicio').hidden = true; esperando = false; partir(); });
});
$('quieto').hidden = !calmo;
$('quieto').addEventListener('click', () => { $('inicio').hidden = true; esperando = false; movendo = false; iniciar(); document.body.classList.remove('espera'); chegou(); });

addEventListener('resize', iniciar);
new ResizeObserver(iniciar).observe($('radio'));   // o vídeo aparece, some ou ganha a dica do play
iniciar();
}
