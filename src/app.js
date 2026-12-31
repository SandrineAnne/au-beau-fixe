/* Au beau fixe — moteur de la page. Aucune donnée ne sort du navigateur, aucun service extérieur n'est appelé. */
(async () => {
const $ = s => document.querySelector(s), esc = s => String(s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m]);
/* le confort de lecture : trois réglages, gardés sur l'appareil et nulle part ailleurs */
const garde = (k, v) => { try { if (v === undefined) return localStorage.getItem('beau-fixe-' + k) === '1'; localStorage.setItem('beau-fixe-' + k, v ? '1' : '0'); } catch { } return !!v; };
let calme = matchMedia('(prefers-reduced-motion:reduce)').matches || garde('mouvement'), GT = garde('texte') ? 1.22 : 1; const souffle = () => new Promise(r => setTimeout(r, 0));
/* les couleurs de l'écharpe du maire, déclinées et jamais en bandes : des bleus, des rouges, du blanc, et l'or des franges pour la mer */
const COUL = ['#E2382D', '#2547B8', '#F0705C', '#3D97E6', '#16708F', '#D4552B', '#A3202C', '#1B2A5E', '#F2A900'], SOMBRE = ['#C22A20', '#2547B8', '#B5402E', '#1B69AE', '#125C78', '#A8421D', '#8E1B26', '#1B2A5E', '#855600'];
const jauge = v => { const j = $('#jauge'); if (j) j.value = v; };

/* ───────────── 1. Les données ───────────── */
async function ouvre() {
  const b = atob(window.DONNEES); jauge(25); await souffle(); const u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); window.DONNEES = null;
  const ab = await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); jauge(45);
  const n = new DataView(ab).getUint32(0, true), M = JSON.parse(new TextDecoder().decode(new Uint8Array(ab, 4, n))), o = 4 + n, T = { uint8: Uint8Array, uint16: Uint16Array, int16: Int16Array, uint32: Uint32Array, int32: Int32Array, float32: Float32Array }, D = {};
  for (const k in M.blocs) { const [t, l, p] = M.blocs[k]; D[k] = new T[t](ab, o + p, l); } return [M, D];
}
const [M, D] = await ouvre(); await souffle();
const N = D.pop.length, noms = M.noms.split('\n'), aNom = M.a.split('\n').map((a, i) => /^(La |L['’])/.test(noms[i]) ? 'à ' + noms[i] : a), codes = M.codes.split(','), [sx, sy, tx, ty] = M.tr;
const X = new Float32Array(N), Y = new Float32Array(N); for (let i = 0; i < N; i++) { X[i] = (D.x[i] * sx + tx) / 1000; Y[i] = (D.y[i] * sy + ty) / 1000; }
const deb = new Uint32Array(N + 1); for (let i = 0; i < N; i++) deb[i + 1] = deb[i] + D.nf[i];
const TH = M.themes.map((t, i) => ({ id: t[0], nom: t[1], dit: t[2], i })), thi = Object.fromEntries(TH.map(t => [t.id, t.i]));
const K = M.k.map(k => ({ cle: k[0], th: thi[k[1]], court: k[4], titre: k[5], fait: k[6], dec: k[7], src: M.sources[k[8]], regle: k[9] })), kid = Object.fromEntries(K.map((k, i) => [k.cle, i]));
const trouve = (i, cles) => { for (let q = deb[i]; q < deb[i + 1]; q++) if (cles.includes(K[D.fk[q]].cle)) return q; return deb[i]; }, vue = i => voy && voy.cles ? trouve(i, voy.cles) : deb[i];
const une = i => deb[i], theme = i => K[D.fk[deb[i]]].th, niv = i => D.fl[deb[i]];
const nf = (v, d = 0) => v.toLocaleString('fr-FR', { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/\u202f/g, '\u00a0');
const plie = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/œ/g, 'oe').replace(/[^a-z0-9]+/g, ' ').trim();
const maj = s => s.charAt(0).toUpperCase() + s.slice(1), ins = s => s.replace(/'/g, '’').replace(/ ([%€:;?!»])/g, '\u00a0$1').replace(/« /g, '«\u00a0').replace(/(\d) (?=\d{3})/g, '$1\u00a0').replace(/(\d) (?=(habitant|km|ans|points|mètres|m²|hectare))/g, '$1\u00a0'), de = s => (/^[AEIOUYÉÈÊÂÎÔH]/.test(s) ? 'd’' : 'de ') + s;

/* ───────────── 2. Les mots ───────────── */
const fait = (i, j) => ins(fait_(i, j).replace(/^1 (édifice|projet|monument|lieu|site|festival)/, 'un $1').replace(/^1 entreprise/, 'une entreprise').replace('avec 1 commune', 'avec une commune').replace('100,0 %', '100 %')), rang = (i, j) => ins(rang_(i, j));
function fait_(i, j) {
  const k = K[D.fk[j]], v = D.fv[j], n = Math.round(v), t = M.textes[D.ft[j]], c = k.cle, a = Math.abs(v);
  if (c === 'a_assos') { const s = Math.round(v * D.pop[i] * 5 / 1e4); return `${nf(s)} associations créées en cinq ans pour ${nf(D.pop[i])} habitants`; }
  if (c === 'd_enr') return v >= 200 ? `${nf(v / 100, v < 1000 ? 1 : 0)} fois l’électricité qu’elle consomme, produite sur place en renouvelable` : v >= 100 ? `plus d’électricité renouvelable produite que d’électricité consommée` : `l’équivalent de ${nf(v)} % de l’électricité consommée, produit sur place en renouvelable`;
  if (c === 'e_dense' && a < 1) return 'des habitants en plus en dix ans, et pas un hectare de terre consommé';
  if (c === 'b_salaires' && v >= 0) return 'des salaires de femmes au moins égaux à ceux des hommes';
  if (c === 'a_centenaire') return `une association née en ${n}, toujours déclarée active : ${t}`;
  if (c === 'g_cinquante') return `une entreprise qui fête ses 50 ans en 2027 : ${t}`;
  if (c === 'f_rare') return `${t.charAt(0).toLowerCase() + t.slice(1)} sur place, rare pour une commune de cette taille`;
  if (/^o_/.test(c)) {
    const LIEU = { o_volcan: ['un volcan', 'volcans'], o_cascade: ['une cascade', 'cascades'], o_gorge: ['des gorges', 'gorges'], o_resurg: ['une résurgence', 'résurgences'], o_gouffre: ['un gouffre', 'gouffres'], o_grotte: ['une grotte', 'grottes'], o_dune: ['une dune', 'dunes'], o_plage: ['une plage', 'plages'] }[c];
    if (c === 'o_gorge' && n > 1) return t ? `des gorges, dont ${t}` : 'des gorges';
    if (LIEU) return n === 1 ? LIEU[0] + (t ? ` : ${t}` : '') : `${nf(n)} ${LIEU[1]}${t ? `, dont ${t}` : ''}`;
    if (c === 'o_meteorite') return k.fait.replace('{an}', n); if (c === 'o_cloche') return `une cloche de ${2026 - n}, protégée au titre des monuments historiques`;
    if (c === 'o_ruesf' || c === 'o_ao') return `${nf(n)} ${c === 'o_ao' ? 'appellations d’origine' : 'voies portent le nom d’une femme'}${t ? `, dont ${t}` : ''}`;
    if (c === 'o_mars') { const [riv, mars] = t.split('|'); return `${riv.charAt(0).toLowerCase() + riv.slice(1)} passe ici, et les astronomes ont donné son nom${riv === 'La Loire' ? '' : ' antique'} à une vallée de la planète Mars, ${mars} en latin`; }
    if (c === 'o_peinte') return n === 1 ? `un tableau la représente, signé ${t}` : `au moins ${nf(n)} tableaux la représentent, signés ${t}`;
    if (c === 'o_film') return n < 3 ? `on y a tourné ${t}` : `on y a tourné ${nf(n)} films ou séries, dont ${t}`;
    if (c === 'o_megalithe') return n === 1 ? `${/^allée/.test(t) ? 'une ' + t + ' protégée' : 'un ' + t + ' protégé'} au titre des monuments historiques` : `${nf(n)} mégalithes protégés au titre des monuments historiques`;
    if (c === 'o_mhrare') return `${t} protégé${/^une/.test(t) ? 'e' : ''} au titre des monuments historiques`;
    if (c === 'o_palindrome') return `${noms[i]} se lit dans les deux sens`; if (c === 'o_extreme') return `la commune ${t} de l’Hexagone`;
  }
  let tt = t; if (/^h_(compagnon|juste|nobel|pantheon)$/.test(c)) { const l = t.split(', ').length; if (n > l) tt += n - l > 1 ? ` et ${n - l} autres` : ' et une autre personne'; }
  if (n === 1 && (c === 'h_compagnon' || c === 'h_juste')) return `commune natale ${de(t)}, ${c === 'h_juste' ? 'Juste parmi les nations' : 'Compagnon de la Libération'}`;
  if (c === 'c_scene' && n > 1) return `${n} lieux de création labellisés, dont : ${t}`;
  if (c === 'h_unesco') return `au patrimoine mondial de l’Unesco : ${t}`;
  if (c === 'd_fondsvert' || c === 'c_museefr') { if (!t) return c === 'c_museefr' ? 'un musée de France' : k.fait.replace('{n}', nf(n)).replaceAll('{s}', n > 1 ? 's' : '').replace(' : {t}', ''); }
  if (n === 1 && c === 'h_nobel') return `commune natale ${de(t)}, ${/^(Laurent Schwartz|Cédric Villani|René Thom|Jean-Christophe Yoccoz|Pierre-Louis Lions|Alain Connes|Hugo Duminil-Copin|Laurent Lafforgue|Jean-Pierre Serre)$/.test(t) ? 'médaille Fields' : 'prix Nobel'}`;
  if (n === 1 && c === 'h_pantheon') return `commune natale ${de(t)}, que l’on retrouve au Panthéon`;
  if (c === 'h_nobel' && n > 1) return `commune natale de ${n} prix Nobel ou médailles Fields : ${tt}`; if (c === 'h_pantheon' && n > 1) return `commune natale de ${n} personnes que l’on retrouve au Panthéon : ${tt}`;
  const d = k.dec || (a < 3 ? 1 : 0); let s = k.fait.replace('{v}', nf(a, d)).replace('{n}', nf(n)).replace('{t}', tt).replaceAll('{s}', n > 1 ? 's' : '').replaceAll('{x}', n > 1 ? 'x' : '');
  if (n === 1 || c === 'c_festivals') s = s.replace('1 festival dans l’année, dont ', '1 festival : '); return s;
}
function rang_(i, j) {
  const s = D.fs[j], n = D.fn[j], d = M.deps[D.dep[i]], ta = M.tailles[D.taille[i]], com = /^(moins|plus)/.test(ta) ? 'communes de ' + ta : 'communes de ' + ta, c = K[D.fk[j]].cle;
  if (s === 7) return '';
  if (s === 0) return c === 'f_rare' ? `Elles sont ${nf(n)} de cette taille à pouvoir le dire` : n <= 60 ? `L’une des ${nf(n)} communes de France à porter cette fierté` : `Une fierté partagée par ${nf(n)} communes de France`;
  /* où cela se remarque, jamais devant qui : ni rang, ni podium, ni pourcentage de tête */
  return s === 2 ? `Se remarque parmi les ${com}` : 'Se remarque à l’échelle ' + (s === 1 ? 'du pays' : s === 3 ? M.regs[d[3]][2] : s === 4 ? d[2] : s === 5 ? 'de l’intercommunalité' : `${d[2]}, parmi les ${com}`);
}
const NIV = ['', 'Discrète et solide', 'Rayonne autour d’elle', 'Rayonne dans son département', 'Rayonne dans sa région', 'Rayonne dans tout le pays'];
const ou = i => { const d = M.deps[D.dep[i]]; return d[1] === M.regs[d[3]][1] ? d[1] : `${d[1]}, ${M.regs[d[3]][1]}`; };
/* « de Tigy », « d’Orléans », « du Havre », « des Andelys », « de l’Île-de-Bréhat » : déduit de la forme avec « à » */
const duNom = i => { const a = aNom[i]; return /^aux /i.test(a) ? a.replace(/^aux /i, 'des ') : /^au /i.test(a) ? a.replace(/^au /i, 'du ') : /^à [Ll]['’]/i.test(a) ? a.replace(/^à /i, 'de ') : de(noms[i]); };
const dire = (i, j) => PHRASES.parle(i, j, true);
const interco = i => { const e = M.epcis[D.epci[i]]; return e.replace(/^CC /, 'la communauté de communes ').replace(/^CA /, 'la communauté d’agglomération ').replace(/^CU /, 'la communauté urbaine ').replace(/^Métropole/, 'la métropole'); };

/* ───────────── 3. Neuf montgolfières, une par thème (légende, listes, impression) : mêmes formes que sur la carte ───────────── */
/* l'enveloppe : une sphère de centre (0 ; 0,30) et de rayon 0,68, prolongée d'un cône jusqu'à la bouche. y vers le haut, boîte de -1 à 1 */
const large = y => y > -.124 ? Math.sqrt(Math.max(0, .4624 - (y - .3) ** 2)) : .192 + (y + .55) * .798, sph = (l, y) => [Math.sin(Math.max(-1, Math.min(1, l)) * Math.PI / 2) * large(y), y];
const YS = Array.from({ length: 21 }, (_, i) => .98 - 1.53 * (i / 20) ** 1.25), fuseau = (a, b) => [...YS.map(y => sph(a(y), y)), ...YS.slice().reverse().map(y => sph(b(y), y))], pave = (l0, l1, y0, y1, n = 8) => { const o = []; for (let i = 0; i <= n; i++) o.push(sph(l0 + (l1 - l0) * i / n, y1)); for (let i = 0; i <= n; i++) o.push(sph(l1, y1 + (y0 - y1) * i / n)); for (let i = n; i >= 0; i--) o.push(sph(l0 + (l1 - l0) * i / n, y0)); for (let i = n; i >= 0; i--) o.push(sph(l0, y1 + (y0 - y1) * i / n)); return o; };
const rayonE = a => { let r = .6; while (r < 1.1) { const x = Math.abs(Math.sin(a) * r), y = .3 + Math.cos(a) * r; if (y < -.55 || y > .98 || x > large(y)) break; r += .01; } return [Math.sin(a) * r, .3 + Math.cos(a) * r]; };
const TOILE = fuseau(() => -1, () => 1), MOTIF = [
  [0, 1, 2].map(i => fuseau(() => -1 + (2 * i + 1) / 3, () => -1 + (2 * i + 2) / 3)),
  [pave(-1, 1, .42, .64), pave(-1, 1, .02, .24)],
  [-1.5, -1, -.5, 0, .5, 1, 1.5].flatMap((l, k) => [.7, .3, -.1, -.5].map(y => y + (k % 2 ? .2 : 0)).map(y => { const o = []; for (let i = 0; i < 32; i++) { const s = i / 8, q = Math.floor(s), f = s - q, P = [[0, .2], [.25, 0], [0, -.2], [-.25, 0]], A = P[q], B = P[(q + 1) % 4]; o.push(sph(l / 1 + A[0] * 1 + (B[0] - A[0]) * f, Math.max(-.55, Math.min(.98, y + A[1] + (B[1] - A[1]) * f)))); } return o; })),
  [.36, -.1].map(y => { const o = [], z = l => Math.abs(((l * 1.5 + 100.5) % 1) * 2 - 1) * .3; for (let i = 0; i <= 48; i++) { const l = -1 + i / 24; o.push(sph(l, Math.min(.98, y + .26 + z(l)))); } for (let i = 48; i >= 0; i--) { const l = -1 + i / 24; o.push(sph(l, y + z(l))); } return o; }),
  [-2, -1, 0, 1, 2, 3].map(i => fuseau(y => -1 + 2 * i / 3 + (y + .55) * .62, y => -1 + (2 * i + 1) / 3 + (y + .55) * .62)),
  [pave(-1, 1, .08, .52)],
  [0, 1, 2, 3].flatMap(i => [0, 1, 2, 3].filter(j => (i + j) % 2).map(j => pave(-1 + i / 2, -.5 + i / 2, .98 - (j + 1) * .3825, .98 - j * .3825))),
  Array.from({ length: 7 }, (_, i) => { const o = [[0, .3]]; for (let k = 0; k <= 8; k++) o.push(rayonE((2 * i + k / 8) * Math.PI / 7)); return o; }),
  [Array.from({ length: 10 }, (_, i) => { const q = i % 2 ? .19 : .47; return [Math.sin(i * Math.PI / 5) * q, .32 + Math.cos(i * Math.PI / 5) * q]; })]
];
const FENETRES = [-.62, -.2, .22, .64].map(l => pave(l - .11, l + .09, .19, .41, 3)), OMBRE = fuseau(() => .46, () => 1), JUPE = [[-.205, -.50], [.205, -.50], [.15, -.64], [-.15, -.64]], NACELLE = [[-.17, -.76], [.17, -.76], [.135, -1], [-.135, -1]];
const trace_ = (q, r = 1) => 'M' + q.map(p => (p[0] * r).toFixed(3) + ' ' + (-p[1] * r).toFixed(3)).join('L') + 'Z', tousMotifs = MOTIF.map(m => m.map(q => trace_(q)).join(''));
const clair = (h, k = .38) => '#' + [1, 3, 5].map(i => Math.round(parseInt(h.slice(i, i + 2), 16) * (1 - k) + 255 * k).toString(16).padStart(2, '0')).join('');
const TOI = trace_(TOILE), FEN = FENETRES.map(q => trace_(q)).join(''), OMB = trace_(OMBRE), JUP = trace_(JUPE), NAC = trace_(NACELLE), COR = 'M-.15 .6L-.15 .8M.15 .6L.15 .8';
const cerf = (t, px) => `<svg width="${px}" height="${px}" viewBox="-1.05 -1.05 2.1 2.1" aria-hidden="true"><path d="${COR}" stroke="#17203F" stroke-width=".05"/><path d="${NAC}" fill="#8A4F27"/><path d="${JUP}" fill="#FFD12B"/><path d="${TOI}" fill="${COUL[t]}"/><path d="${tousMotifs[t]}" fill="${clair(COUL[t], .82)}"/>${t === 5 ? `<path d="${FEN}" fill="${COUL[t]}"/>` : ''}<path d="${OMB}" fill="#17203F" opacity=".13"/></svg>`;
/* la même, sur un canvas */
const P2 = o => new Path2D(o), pT = P2(TOI), pM = tousMotifs.map(P2), pF = P2(FEN), pO = P2(OMB), pJ = P2(JUP), pN = P2(NAC), pC = P2(COR);
function vole(g, t, x, y, r, a = 0, temps = 0, l = 3, fil = 0, col = COUL[t]) {
  g.save(); g.translate(x, y); g.rotate(a * .28); g.scale(r, r); g.lineJoin = 'round'; g.strokeStyle = '#fff'; g.lineWidth = .16; g.stroke(pT); g.stroke(pN); g.stroke(pJ); g.strokeStyle = '#17203F'; g.lineWidth = .05; g.stroke(pC);
  for (const [p, c] of [[pN, '#8A4F27'], [pJ, '#FFD12B'], [pT, col], [pM[t], clair(col, .82)], ...(t === 5 ? [[pF, col]] : []), [pO, 'rgba(23,32,63,.13)']]) { g.fillStyle = c; g.fill(p); } g.restore();
}

/* ───────────── 3 bis. La version texte : tout le contenu, sans carte ni mouvement ───────────── */
/* Elle remplace aussi la carte quand le navigateur ne sait pas la dessiner. */
const gent = M.gent.split('\n'), cles = noms.map(plie), HAB = i => D.pop[i] ? `${nf(D.pop[i])} habitant${D.pop[i] > 1 ? 's' : ''}` : 'aucun habitant';
const lecture = $('#texte'), TXN = 25, TITRE = document.title; let txP = 0, txL = null, alpha = null, seule = false;
const titrePage = x => { document.title = x ? `${x}, ${TITRE}` : TITRE; };
function texteListe() {
  if (!alpha) { const co = new Intl.Collator('fr'); alpha = Array.from({ length: N }, (_, i) => i).sort((a, b) => co.compare(noms[a], noms[b])); }
  const m = plie($('#tx-q').value).replace(/\bst\b/g, 'saint').replace(/\bste\b/g, 'sainte'), t = +$('#tx-t').value, d = +$('#tx-d').value; txL = alpha.filter(i => (t < 0 || theme(i) === t) && (d < 0 || D.dep[i] === d) && (!m || cles[i].includes(m) || codes[i].toLowerCase() === m)); if (m) txL.sort((a, b) => (cles[b] === m) - (cles[a] === m) || cles[b].startsWith(m) - cles[a].startsWith(m));
  const np = Math.max(1, Math.ceil(txL.length / TXN)); txP = Math.max(0, Math.min(np - 1, txP)); $('#tx-n').textContent = `${nf(txL.length)} commune${txL.length > 1 ? 's' : ''}, page ${nf(txP + 1)} sur ${nf(np)}`;
  $('#tx-l').innerHTML = txL.slice(txP * TXN, (txP + 1) * TXN).map(i => { const so = new Set(); let l = ''; for (let j = deb[i]; j < deb[i + 1]; j++) { const k = K[D.fk[j]], r = rang(i, j); so.add(k.src[0]); l += `<li><b>${esc(k.titre)}</b> : ${esc(fait(i, j))}.${r ? ' ' + esc(r) + '.' : ''}</li>`; } return `<li><h3>${esc(noms[i])}</h3><p class="ou">${esc(ou(i))}, ${HAB(i)}</p><ul>${l}</ul><p class="regle">Sources : ${[...so].map(esc).join(' ; ')}.</p></li>`; }).join('') || '<li><p>Aucune commune ici. Vérifier l’orthographe, ou choisir un autre département ou un autre thème.</p></li>';
  $('#tx-av').disabled = txP === 0; $('#tx-ap').disabled = txP >= np - 1;
}
function texte(on, i = -1) {
  lecture.hidden = !on; for (const e of document.querySelectorAll('#monde,#pan,#outils,#vol,#evite')) e.inert = on; document.body.classList.toggle('lecture', on);
  if (!on) { titrePage(''); $('#confortbt').focus(); return; }
  if (!txL) { $('#tx-t').innerHTML = '<option value="-1">Tous</option>' + TH.map(t => `<option value="${t.i}">${esc(t.nom)}</option>`).join(''); $('#tx-d').innerHTML = '<option value="-1">Tous</option>' + M.deps.map((d, k) => `<option value="${k}">${esc(d[0])}, ${esc(d[1])}</option>`).join(''); $('#tx-src').innerHTML = [...new Set(K.map(k => k.src[0]))].map(s => `<li>${esc(s)}</li>`).join(''); }
  if (i >= 0) { $('#tx-q').value = noms[i]; $('#tx-d').value = D.dep[i]; $('#tx-t').value = -1; txP = 0; } texteListe(); titrePage('Version texte'); lecture.scrollTop = 0; $('#tx-h').focus();
}
$('#tx-q').oninput = $('#tx-t').onchange = $('#tx-d').onchange = () => { txP = 0; texteListe(); }; for (const [b, p] of [['#tx-av', -1], ['#tx-ap', 1]]) $(b).onclick = () => { txP += p; texteListe(); $('#tx-n').scrollIntoView(); $('#tx-n').focus(); }; $('#tx-x').onclick = () => texte(false); $('#evite').onclick = e => { e.preventDefault(); if (!$('#aide').hidden) finAide(); texte(true, typeof choisie === 'number' ? choisie : -1); };
/* mouvement, taille du texte, contraste */
function confort() {
  const f = garde('contraste') || (matchMedia('(prefers-contrast:more)').matches && !garde('contraste-non')); GT = garde('texte') ? 1.22 : 1; calme = matchMedia('(prefers-reduced-motion:reduce)').matches || garde('mouvement');
  for (const [c, v] of [['contraste', f], ['grandtexte', GT > 1], ['calme', calme]]) document.body.classList.toggle(c, v); $('#cf-m').checked = calme; $('#cf-t').checked = GT > 1; $('#cf-c').checked = f;
}
confort();

/* ───────────── 4. La scène WebGL ───────────── */
const gc = $('#gl'), gl = gc.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'high-performance' });
if (!gl) { seule = true; const h = location.hash.match(/^#c?([0-9AB]{5})$/i); $('#attente').remove(); $('#pan').hidden = $('#outils').hidden = $('#monde').hidden = $('#tx-x').hidden = $('#evite').hidden = true; $('#tx-m').hidden = false; texte(true, h ? codes.indexOf(h[1].toUpperCase()) : -1); return; }
const prog = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, '#version 300 es\nprecision highp float;\n' + s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[n] = gl.getUniformLocation(p, n); } return { p, u }; };
const COMMUN = `uniform vec2 uC;uniform vec4 uCam;uniform vec4 uV;uniform vec2 uO;uniform float uAube;uniform float uT;
vec4 proj(vec3 q){vec2 d=q.xy-uC;float cb=cos(uCam.w),sb=sin(uCam.w),x=cb*d.x+sb*d.y,y=-sb*d.x+cb*d.y,ct=cos(uCam.z),st=sin(uCam.z);float W=uCam.y+st*y-ct*q.z;return vec4(uV.z/uV.w*x+uO.x*W,uV.z*(ct*y+st*q.z)+uO.y*W,0.,W);}
float prof(float W,float e){return (1.-2.*uCam.y*.02/max(W,uCam.y*.02)-e)*W;}
float jour(vec2 p){float f=1.-clamp((p.x+40.)/1300.,0.,1.);return smoothstep(f-.02,f+.1,uAube*1.3-.1);}`;
const PAL = COUL.map(c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16) / 255)).flat();
const pFond = prog(`out vec2 q;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);q=p;gl_Position=vec4(p,.9999,1.);}`, COMMUN + `in vec2 q;out vec4 o;
float bruit(vec2 p){return fract(sin(dot(floor(p),vec2(12.9898,78.233)))*43758.5453);}
void main(){vec2 n=q-uO;float ct=cos(uCam.z),st=sin(uCam.z);float k=ct-st*n.y/uV.z;vec3 mer=vec3(1.,.82,.17),gris=vec3(.785,.805,.84);
 float hor=ct/max(st,1e-3)*uV.z;float ciel=st>.02?smoothstep(-.012,.004,n.y-hor):0.;
 float yr=uCam.y*n.y/uV.z/max(k,1e-3),W=uCam.y+st*yr,x=n.x*W*uV.w/uV.z;float cb=cos(uCam.w),sb=sin(uCam.w);vec2 g=uC+vec2(cb*x-sb*yr,sb*x+cb*yr);
 float j=jour(g);vec3 m=mix(gris,mer,j);float v=sin(length(g-vec2(560.,6560.))*.052-uT*.35);m=mix(m,mix(gris,vec3(1.,.87,.36),j),smoothstep(.55,.9,v)*.55*smoothstep(3200.,500.,W));
 float f=1.-clamp((g.x+40.)/1300.,0.,1.);float bord=exp(-pow((uAube*1.3-.1-f)*9.,2.))*step(.001,uAube)*step(uAube,.999);m=mix(m,vec3(1.,.62,.32),bord*.75);
 float loin=st>.02?smoothstep(uCam.y*2.2,uCam.y*9.,W):0.;m=mix(m,vec3(1.,.93,.70),loin);
 float h=clamp((n.y-hor)*1.1,0.,1.);vec3 c=mix(vec3(1.,.93,.70),vec3(.45,.78,1.),smoothstep(0.,.75,h));vec2 s=vec2((n.x-.10)*uV.w,n.y-hor-.055);float d=length(s),br=smoothstep(-.005,.075,n.y-hor);c=mix(c,vec3(1.,.985,.88),smoothstep(.8,.0,d)*.8);c=mix(c,vec3(1.,.80,.16),smoothstep(.204,.2,d)*br);c=mix(c,vec3(1.,.90,.45),smoothstep(.154,.15,d)*br);c=mix(gris,c,clamp(uAube*1.6,0.,1.));
 o=vec4(mix(m,c,ciel),1.);}`);
const pTerre = prog(COMMUN + `layout(location=0)in vec2 p;layout(location=1)in vec4 a;uniform vec3 uPal[9];uniform float uF[9];uniform float uSel;uniform float uTein;uniform vec2 uOmbre;uniform float uH;layout(location=2)in float id;out vec3 c;out float W;
const vec3 TE[6]=vec3[6](vec3(1.),vec3(.992,.980,.950),vec3(.988,.968,.925),vec3(.945,.961,.988),vec3(.976,.953,.898),vec3(1.,.992,.972));
void main(){bool s=abs(id-uSel)<.5;float j=jour(p);vec3 v=TE[int(mod(a.z,6.))];v=mix(vec3(.93,.94,.955),v,j);if(s)v=vec3(1.,.90,.50);if(uOmbre.x!=0.||uOmbre.y!=0.)v=mix(vec3(.60,.62,.68),vec3(.80,.55,.02),j);
 vec4 q=proj(vec3(p,s?uH:0.));q.xy+=uOmbre*q.w;q.z=prof(q.w,s?-.0005:(uOmbre.y!=0.?-.004:-.002));c=v;W=q.w/uCam.y;gl_Position=q;}`, `in vec3 c;in float W;uniform vec4 uCam;out vec4 o;void main(){float l=uCam.z>.02?smoothstep(2.2,8.5,W):0.;o=vec4(mix(c,vec3(1.,.95,.80),l*.9),1.);}`);
const pLigne = prog(COMMUN + `layout(location=0)in vec2 p;out float W;void main(){vec4 q=proj(vec3(p,0.));q.z=prof(q.w,.0002);W=q.w/uCam.y;gl_Position=q;}`, `in float W;uniform vec4 uL;out vec4 o;void main(){o=vec4(uL.rgb,uL.a*smoothstep(3.6,1.2,W));}`);
const pVol = prog(COMMUN + `layout(location=0)in vec2 p;layout(location=1)in vec4 a;layout(location=2)in float id;uniform float uR[6];uniform float uHaut[6];uniform float uF[9];uniform vec2 uPx;uniform vec2 uS;uniform float uSel;uniform float uTige;uniform float uSurv;uniform float uOmb;out vec2 q;flat out int t;flat out float lv;out float al;flat out float rp;out float W0;
void main(){t=int(a.x);lv=a.y;float rn=a.z/255.;float f=uF[t];bool s=abs(id-uSel)<.5,h=abs(id-uSurv)<.5;float R=uR[int(a.y)]*(s?1.6:h?1.35:1.);
 float fr=1.-clamp((p.x+40.)/1300.,0.,1.);float e=clamp((uAube*1.3-.1-fr-rn*.12)*6.,0.,1.);float el=e<=0.?0.:e>=1.?1.:1.-pow(2.,-9.*e)*cos(e*10.5);
 vec4 b=proj(vec3(p,0.));W0=b.w/uCam.y;float k=uCam.y/max(b.w,uCam.y*.05);R*=mix(1.,k,step(.02,uCam.z))*el*f;R=min(R,uV.y*.12);rp=R;al=smoothstep(.7,1.6,R)*smoothstep(7.5,4.6,W0);
 vec2 c=vec2(float((gl_VertexID&1)*2-1),float((gl_VertexID>>1)*2-1));float mont=uHaut[int(a.y)]*(.8+rn*.5)*clamp(e*1.4-.2,0.,1.),tg=uTige*mont;
 vec2 so=p-uS;float ds=length(so)*uCam.x/70.;vec2 po=so/max(length(so),.001)*exp(-ds*ds)*.6;
 float ve=sin(uT*.7+p.x*.045+p.y*.03+rn*3.);vec2 d=c*1.12;q=d;
 if(uOmb>.5){vec2 o=vec2(d.x,d.y*mix(1.,.30,uTige))*mix(1.,.8,uTige);o+=(1.-uTige)*vec2(.26,-.36)*(.35+lv*.16)+vec2(0.,-uTige*.0);b.xy+=(o+po*(1.-uTige))*R/uPx*2.*b.w;b.z=prof(b.w,.0012);if(R<1.4||lv<2.5)b=vec4(2.,2.,2.,1.);gl_Position=b;return;}
 float rot=ve*.055,cr=cos(rot),sr=sin(rot);vec2 o=vec2(cr*d.x-sr*d.y,sr*d.x+cr*d.y);o+=po*vec2(1.,1.-uTige)+vec2(ve*.12*uTige,sin(uT*.9+rn*20.)*.05*(.4+uTige)+tg);
 b.xy+=o*R/uPx*2.*b.w;b.z=prof(b.w,.004+a.y*.0012+(s?.02:0.)+rn*.0004);if(R<.7||b.w<=0.)b=vec4(2.,2.,2.,1.);gl_Position=b;}`, `in vec2 q;flat in int t;flat in float lv;in float al;flat in float rp;in float W0;uniform vec3 uPal[9];uniform float uOmb;out vec4 o;
float toile(vec2 p){p.x=abs(p.x);p.y+=.55;float a=.7818,b=-.62353,k=dot(p,vec2(-b,a)),d;if(k<0.)d=length(p)-.15;else if(k>a*.85)d=length(p-vec2(0.,.85))-.68;else d=dot(p,vec2(a,b))-.15;return max(d,-p.y);}
float tri(vec2 p,float y0,float y1,float w0,float w1){float h=clamp((p.y-y0)/(y1-y0),0.,1.);return max(max(y0-p.y,p.y-y1),abs(p.x)-mix(w0,w1,h));}
float bande(float y,float a,float b,float w){return smoothstep(a-w,a+w,y)-smoothstep(b-w,b+w,y);}
float raie(float v,float w){float s=sin(v*3.14159);return smoothstep(-w,w,s);}
float motif(vec2 p,float w){float hw=p.y>-.124?sqrt(max(.0001,.4624-(p.y-.3)*(p.y-.3))):.192+(p.y+.55)*.798;float l=asin(clamp(p.x/hw,-1.,1.))/1.5708,y=p.y;
 if(t==0)return 1.-raie((l+1.)*3.,w*6.);if(t==1)return bande(y,.42,.64,w)+bande(y,.02,.24,w);
 if(t==2){float A=l*2.,B=(y-.1)*2.5;return smoothstep(-w*3.,w*3.,cos(3.14159*A)+cos(3.14159*B));}
 if(t==3){float z=abs(fract(l*1.5+.5)*2.-1.)*.3;return bande(y-z,.36,.62,w*1.4)+bande(y-z,-.10,.16,w*1.4);}
 if(t==4)return raie((l+1.-(y+.55)*.62)*3.,w*7.);if(t==5){float f=abs(fract((l+.62)/.42+.5)-.5)*.42;float v=(1.-smoothstep(.10-w,.10+w,f))*bande(y,.19,.41,w);return bande(y,.08,.52,w)*(1.-v);}
 if(t==6)return smoothstep(-w*5.,w*5.,sin((l+1.)*6.28318)*sin((y-.98)*8.2134));
 if(t==8){vec2 z=p-vec2(0.,.32);float m=abs(mod(atan(z.x,z.y)+.628318,1.256637)-.628318);return 1.-smoothstep(-w*1.2,w*1.2,length(z)-.0893*.587785/(.47*sin(m)+.19*sin(.628318-m)));}
 return raie(atan(p.x,p.y-.3)*2.22817,w*2.2/max(.15,length(p-vec2(0.,.3))));}
void main(){float px=1.3/max(rp,.5);float d=toile(q),co=1.-smoothstep(-px*.5,px*.7,d);if(uOmb>.5){float A=co*.20*al;if(A<.01)discard;o=vec4(.09,.125,.247,A);return;}
 vec3 enc=vec3(.09,.125,.247);vec4 c=vec4(enc,0.);
 if(rp>4.){float n=tri(q,-1.,-.76,.135,.17),ju=tri(q,-.64,-.50,.15,.205);float bo=1.-smoothstep(.07,.07+px,min(n,ju));if(rp>7.)c=vec4(1.,1.,1.,bo);
  float r_=max(abs(abs(q.x)-.15)-max(.02,px*.4),max(q.y+.60,-q.y-.80));c=mix(c,vec4(enc,1.),1.-smoothstep(0.,px,r_));c=mix(c,vec4(.541,.310,.153,1.),1.-smoothstep(-px*.5,px*.5,n));c=mix(c,vec4(1.,.82,.17,1.),1.-smoothstep(-px*.5,px*.5,ju));}
 vec3 v=uPal[t];float w=max(px*.8,.006);v=mix(v,mix(v,vec3(1.),.82),clamp(motif(q,w),0.,1.)*smoothstep(3.,7.,rp));
 {float hw=q.y>-.124?sqrt(max(.0001,.4624-(q.y-.3)*(q.y-.3))):.192+(q.y+.55)*.798;v=mix(v,enc,smoothstep(.66-w*2.,.66+w*2.,q.x/hw)*.13*smoothstep(3.,7.,rp));}
 float ex=1.-smoothstep(.075,.075+px,d);if(rp>5.){c=mix(c,vec4(1.),ex*(1.-co)*step(-.62,q.y));}
 c=vec4(mix(c.rgb,v,co),max(c.a,co));c.a*=al;if(c.a<.04)discard;c.rgb=mix(c.rgb,vec3(1.,.95,.80),smoothstep(2.6,7.5,W0)*.75);o=c;}`);
jauge(55); await souffle();

/* géométrie : arcs → anneaux → triangles */
const nArc = D.an.length, dA = new Uint32Array(nArc + 1); for (let i = 0; i < nArc; i++) dA[i + 1] = dA[i] + D.an[i];
const PX = new Float32Array(D.ax.length), PY = new Float32Array(D.ay.length);
for (let i = 0; i < nArc; i++) { let x = 0, y = 0; for (let j = dA[i]; j < dA[i + 1]; j++) { x += D.ax[j]; y += D.ay[j]; PX[j] = (x * sx + tx) / 1000; PY[j] = (y * sy + ty) / 1000; } }
const droite = new Int32Array(nArc).fill(-1), gauche = new Int32Array(nArc).fill(-1), S0 = [], S1 = [], S2 = [], IDX = [], boite = new Float32Array(N * 4);
{ let ip = 0, ir = 0, ia = 0, nv = 0;
  for (let c = 0; c < N; c++) { const t = theme(c), l = niv(c), r = (c * 7919) % 256; let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    for (let p = 0; p < D.com_n[c]; p++) { const f = [], tr = []; for (let k = 0; k < D.poly_n[ip]; k++) { if (k) tr.push(f.length / 2); for (let q = 0; q < D.ring_n[ir]; q++) { let a = D.ring_a[ia++], inv = a < 0; if (inv) a = ~a; if (droite[a] < 0) droite[a] = c; else gauche[a] = c; const s = dA[a], e = dA[a + 1]; if (inv) for (let j = e - 1; j > s; j--) f.push(PX[j], PY[j]); else for (let j = s; j < e - 1; j++) f.push(PX[j], PY[j]); } ir++; } ip++;
      for (const z of earcut(f, tr)) IDX.push(nv + z); for (let j = 0; j < f.length; j += 2) { S0.push(f[j], f[j + 1]); S1.push(t, l, r, 0); S2.push(c); x0 = Math.min(x0, f[j]); x1 = Math.max(x1, f[j]); y0 = Math.min(y0, f[j + 1]); y1 = Math.max(y1, f[j + 1]); } nv += f.length / 2; }
    boite.set([x0, y0, x1, y1], c * 4); if (c % 6000 === 0) { jauge(55 + 35 * c / N); await souffle(); } } }
const tampon = (d, t = gl.ARRAY_BUFFER) => { const b = gl.createBuffer(); gl.bindBuffer(t, b); gl.bufferData(t, d, gl.STATIC_DRAW); return b; };
const vao = f => { const v = gl.createVertexArray(); gl.bindVertexArray(v); f(); gl.bindVertexArray(null); return v; }, att = (l, n, t, dv = 0) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, t, false, 0, 0); gl.vertexAttribDivisor(l, dv); };
const vTerre = vao(() => { tampon(new Float32Array(S0)); att(0, 2, gl.FLOAT); tampon(new Uint8Array(S1)); att(1, 4, gl.UNSIGNED_BYTE); tampon(new Float32Array(S2)); att(2, 1, gl.FLOAT); tampon(new Uint32Array(IDX), gl.ELEMENT_ARRAY_BUFFER); }), nTri = IDX.length; S0.length = S1.length = S2.length = IDX.length = 0;
const lc = [], ld = []; for (let a = 0; a < nArc; a++) { const g = gauche[a], d = droite[a], L = g < 0 || D.dep[g] !== D.dep[d] ? ld : lc; for (let j = dA[a]; j < dA[a + 1] - 1; j++) L.push(j, j + 1); }
const pts = new Float32Array(PX.length * 2); for (let i = 0; i < PX.length; i++) { pts[2 * i] = PX[i]; pts[2 * i + 1] = PY[i]; } const bPts = tampon(pts);
const vL = [lc, ld].map(l => [vao(() => { gl.bindBuffer(gl.ARRAY_BUFFER, bPts); att(0, 2, gl.FLOAT); tampon(new Uint32Array(l), gl.ELEMENT_ARRAY_BUFFER); }), l.length]);
const ordre = Array.from({ length: N }, (_, i) => i).sort((a, b) => niv(a) - niv(b)), fp = new Float32Array(N * 2), fa = new Uint8Array(N * 4), fi = new Float32Array(N); ordre.forEach((i, k) => { fp[2 * k] = X[i]; fp[2 * k + 1] = Y[i]; fa.set([theme(i), niv(i), (i * 7919) % 256, 0], k * 4); fi[k] = i; });
const vVol = vao(() => { tampon(fp); att(0, 2, gl.FLOAT, 1); tampon(fa); att(1, 4, gl.UNSIGNED_BYTE, 1); tampon(fi); att(2, 1, gl.FLOAT, 1); });
const n3 = ordre.findIndex(i => niv(i) >= 3), vOmb = vao(() => { tampon(fp.subarray(n3 * 2)); att(0, 2, gl.FLOAT, 1); tampon(fa.subarray(n3 * 4)); att(1, 4, gl.UNSIGNED_BYTE, 1); tampon(fi.subarray(n3)); att(2, 1, gl.FLOAT, 1); });
const HAUT = [0, 1.3, 1.6, 2.3, 3.6, 5.6]; /* plus la commune rayonne loin, plus sa montgolfière monte */
jauge(95); await souffle();

/* ───────────── 5. La caméra ───────────── */
const oc = $('#dessus'), cx = oc.getContext('2d'); let L = 1, H = 1, dpr = 1, ox = 0, oy = 0, FOC = 2.92; /* l'objectif s'élargit quand la carte se couche : l'horizon entre dans l'image */
const cam = { x: 560, y: 6590, z: .8, t: 0, b: 0 }; let mvt = null;
const mobile = () => innerWidth <= 760, enVol = () => document.body.classList.contains('vol');
function marges() { const vol = enVol(), bas = $('#pan').classList.contains('bas'); return mobile() ? { g: 0, b: vol ? 190 * GT : bas ? 126 * GT : Math.min(innerHeight * .58, 520) } : { g: vol ? 0 : 372 * GT, b: vol ? 120 * GT : 0 }; }
const FIN = [1, .8, .62]; let fin = 0, tps = [], dernier = 0; /* sur un poste modeste, la finesse du dessin baisse d'elle-même pour rester fluide */
function fluide(ms) { const d = ms - dernier; dernier = ms; if (d > 900 || aube < 1) return; tps.push(d); if (tps.length < 24) return; const m = tps.sort((a, b) => a - b)[12]; tps = []; if (m > 42 && fin < 2) { fin++; taille(); } }
let mg = marges(); function taille() { L = innerWidth; H = innerHeight; dpr = Math.min(devicePixelRatio || 1, 2); oc.width = L * dpr; oc.height = H * dpr; gc.width = Math.round(L * dpr * FIN[fin]); gc.height = Math.round(H * dpr * FIN[fin]); }
function cadre() { const m = marges(); mg.g += (m.g - mg.g) * (calme ? 1 : .12); mg.b += (m.b - mg.b) * (calme ? 1 : .12); ox = mg.g / L; oy = mg.b / H; const u = Math.max(0, Math.min(1, cam.t / 1.2)); FOC = 2.92 - 1.17 * u * u * (3 - 2 * u); }
const dist = () => FOC * H / 2 / cam.z;
const zPays = () => Math.min((L - marges().g - 20) / 1290, (H - marges().b - 20) / 1085);
function proj(x, y, h = 0) { const dx = x - cam.x, dy = y - cam.y, cb = Math.cos(cam.b), sb = Math.sin(cam.b), a = cb * dx + sb * dy, b = -sb * dx + cb * dy, ct = Math.cos(cam.t), st = Math.sin(cam.t), d = dist(), W = d + st * b - ct * h; if (W < d * .06) return null; return [((FOC / (L / H) * a / W + ox) + 1) / 2 * L, (1 - (FOC * (ct * b + st * h) / W + oy)) / 2 * H, d / W]; }
function sol(px, py) { const nx = px / L * 2 - 1 - ox, ny = 1 - py / H * 2 - oy, ct = Math.cos(cam.t), st = Math.sin(cam.t), d = dist(), k = ct - st * ny / FOC; if (k < .05) return null; const b = d * ny / FOC / k, W = d + st * b, a = nx * W * (L / H) / FOC, cb = Math.cos(cam.b), sb = Math.sin(cam.b); return [cam.x + cb * a - sb * b, cam.y + sb * a + cb * b]; }
const dbg = (a, b) => ((b - a + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
function va(c, ms, fin, arc = true) { const d = { ...cam }, e = { ...cam, ...c }, km = Math.hypot(e.x - d.x, e.y - d.y); if (calme) { Object.assign(cam, e); mvt = null; fin && fin(); return; }
  const zb = Math.min(d.z, e.z), creux = arc ? Math.min(zb, Math.max(.75, 520 / Math.max(km, 1))) : zb; mvt = { d, e, t0: performance.now(), ms: ms ?? Math.min(3600, 900 + km * 3.2), fin, creux: Math.log(creux / zb), db: dbg(d.b, e.b), km }; }
const eio = u => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, eoB = u => { const c = 1.9; return u <= 0 ? 0 : u >= 1 ? 1 : 1 + (c + 1) * Math.pow(u - 1, 3) + c * Math.pow(u - 1, 2); };
function avance(t) { if (!mvt) return; const m = mvt, u = Math.min(1, (t - m.t0) / m.ms), s = eio(u); cam.x = m.d.x + (m.e.x - m.d.x) * s; cam.y = m.d.y + (m.e.y - m.d.y) * s; cam.t = m.d.t + (m.e.t - m.d.t) * s; cam.b = m.d.b + m.db * Math.min(1, s * 1.4); cam.z = Math.exp(Math.log(m.d.z) + (Math.log(m.e.z) - Math.log(m.d.z)) * s + m.creux * Math.sin(Math.PI * s)); if (u >= 1) { mvt = null; m.fin && m.fin(); } }

/* grille pour retrouver vite la montgolfière la plus proche */
const gr = new Map(), GR = 20; for (let i = 0; i < N; i++) { const k = Math.floor(X[i] / GR) + ',' + Math.floor(Y[i] / GR); (gr.get(k) || gr.set(k, []).get(k)).push(i); }
function* autour(x, y, r) { for (let a = Math.floor((x - r) / GR); a <= Math.floor((x + r) / GR); a++) for (let b = Math.floor((y - r) / GR); b <= Math.floor((y + r) / GR); b++) { const l = gr.get(a + ',' + b); if (l) for (const i of l) if (Math.hypot(X[i] - x, Y[i] - y) <= r) yield i; } }
const rayon = l => { const f = Math.pow(cam.z / .85, .62), o = Math.max(0, Math.min(1, (cam.z - [0, 3.4, 2.4, 1.1, .4, .3][l]) / [1, 2.4, 1.8, 1.3, .3, .2][l])); return [0, 1.15, 1.6, 2.5, 4.3, 8.6][l] * f * (l === 5 ? 1 : l === 4 ? .52 + .48 * Math.max(0, Math.min(1, (cam.z - .9) / 1.6)) : o); };
const actif = new Array(9).fill(1), fTh = new Float32Array(9);
function touche(px, py) { const g = sol(px, py); if (!g) return -1; let b = -1, bs = 1e9; const rk = Math.max(3, 34 / cam.z); for (const i of autour(g[0], g[1], Math.min(rk, 60))) { if (!actif[theme(i)]) continue; const p = proj(X[i], Y[i]); if (!p) continue; const r = rayon(niv(i)) * p[2] + 5, h = tige() ? r * HAUT[niv(i)] * tige() : 0, d = Math.min(Math.hypot(p[0] - px, p[1] - py), Math.hypot(p[0] - px, p[1] - h - py)) / r; if (d < bs) { bs = d; b = i; } } if (bs < 1.5) return b; if (cam.z > 3) for (const i of autour(g[0], g[1], 14)) if (dedans(i, g[0], g[1])) return i; return -1; }
const debC = (() => { const a = new Uint32Array(N + 1), b = new Uint32Array(N + 1), c = new Uint32Array(N + 1); let p = 0, r = 0, k = 0; for (let i = 0; i < N; i++) { a[i] = p; b[i] = r; c[i] = k; for (let q = 0; q < D.com_n[i]; q++) { for (let z = 0; z < D.poly_n[p]; z++) k += D.ring_n[r++]; p++; } } return [a, b, c]; })();
function dedans(i, x, y) { const o = i * 4; if (x < boite[o] || x > boite[o + 2] || y < boite[o + 1] || y > boite[o + 3]) return false; let p = debC[0][i], r = debC[1][i], k = debC[2][i], ok = false; for (let q = 0; q < D.com_n[i]; q++) { for (let z = 0; z < D.poly_n[p]; z++) { for (let m = 0; m < D.ring_n[r]; m++) { let a = D.ring_a[k++]; if (a < 0) a = ~a; for (let j = dA[a]; j < dA[a + 1] - 1; j++) if ((PY[j] > y) !== (PY[j + 1] > y) && x < (PX[j + 1] - PX[j]) * (y - PY[j]) / (PY[j + 1] - PY[j]) + PX[j]) ok = !ok; } r++; } p++; } return ok; }
const tige = () => Math.max(0, Math.min(1, (cam.t - .25) / .6));

/* ───────────── 6. Le lever du jour ───────────── */
let aube = calme ? 1 : 0, aubeT = null; const leve = () => { aube = 0; aubeT = performance.now() + 500; };

/* ───────────── 7. Les surgissements ───────────── */
let semblables = []; const surg = []; /* {i, t0, duree, taille, etiq} */
function surgit(i, duree = 4200, taille = 78, etiq = true, delai = 0) { const e = surg.find(s => s.i === i); if (e) { if (performance.now() - e.t0 > 900) e.t0 = performance.now() - 900; e.duree = duree; return; } surg.push({ i, t0: performance.now() + delai, duree, taille, etiq }); if (surg.length > 16) surg.shift(); }
let prochain = 0, survol = -1, choisie = -1, graines = [], souris = [-9999, -9999];
const visibles = (min, n) => { const l = []; for (let e = 0; e < 260 && l.length < n; e++) { const i = Math.floor(Math.random() * N); if (niv(i) < min || !actif[theme(i)]) continue; const p = proj(X[i], Y[i]); if (p && p[0] > mg.g + 60 && p[0] < L - 80 && p[1] > 130 && p[1] < H - mg.b - 30 && p[2] > .45) l.push(i); } return l; };
const oiseaux = Array.from({ length: 9 }, (_, i) => ({ d: [(i % 2 ? 1 : -1) * Math.ceil(i / 2) * 13, Math.ceil(i / 2) * 8], f: i * .5 })); let volOis = { t0: 9000, y: .3, s: 1 };
function etiquette(x, y, i, a, long) { const n = noms[i], j = vue(i), t = K[D.fk[j]].titre; cx.globalAlpha = a; cx.font = `700 ${17 * GT}px Gabarito,sans-serif`; const w1 = cx.measureText(n).width; cx.font = `400 ${14 * GT}px Gabarito,sans-serif`; const w2 = long ? cx.measureText(t).width : 0, w = Math.max(w1, w2) + 22, h = (long ? 47 : 29) * GT, X0 = Math.max(mg.g + 8, Math.min(L - w - 8, x - w / 2)); cx.fillStyle = 'rgba(23,32,63,.22)'; cx.beginPath(); cx.roundRect(X0, y + 3, w, h, 10); cx.fill(); cx.fillStyle = '#fff'; cx.beginPath(); cx.roundRect(X0, y, w, h, 10); cx.fill(); cx.textAlign = 'left'; cx.fillStyle = '#17203F'; cx.font = `700 ${17 * GT}px Gabarito,sans-serif`; cx.fillText(n, X0 + 11, y + 20 * GT); if (long) { cx.font = `400 ${14 * GT}px Gabarito,sans-serif`; cx.fillStyle = SOMBRE[K[D.fk[j]].th]; cx.fillText(t, X0 + 11, y + 38 * GT); } cx.globalAlpha = 1; return [X0, y, w, h]; }
let zones = [];
const graine = (x, y, s, a, t, k = 1) => vole(cx, k, x, y, 24 * s, a, calme ? 0 : t, 4);
function nuage(x, y, s) { cx.fillStyle = 'rgba(255,255,255,.94)'; cx.beginPath(); cx.arc(x, y, 17 * s, Math.PI, 0); cx.arc(x + 23 * s, y - 9 * s, 21 * s, Math.PI, 0); cx.arc(x + 52 * s, y, 16 * s, Math.PI, 0); cx.closePath(); cx.fill(); }

/* ───────────── 8. L'image ───────────── */
let der = 0, vues = 0;
function image(ms) {
  const t = ms / 1000; vues++; avance(ms); cadre(); if (aubeT) { aube = Math.max(0, Math.min(1, (ms - aubeT) / 5200)); if (aube >= 1) { aubeT = null; finAube(); } }
  gl.viewport(0, 0, gc.width, gc.height); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.disable(gl.BLEND); gl.clearColor(.785, .805, .84, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
  const pose = p => { gl.useProgram(p.p); const u = p.u; gl.uniform2f(u.uC, cam.x, cam.y); gl.uniform4f(u.uCam, cam.z, dist(), cam.t, cam.b); gl.uniform4f(u.uV, L, H, FOC, L / H); gl.uniform2f(u.uO, ox, oy); u.uAube && gl.uniform1f(u.uAube, aube); u.uT && gl.uniform1f(u.uT, calme ? 0 : t); u.uPal && gl.uniform3fv(u.uPal, PAL); for (let i = 0; i < 9; i++) fTh[i] += (actif[i] - fTh[i]) * (calme ? 1 : .03); u.uF && gl.uniform1fv(u.uF, fTh); u.uSel && gl.uniform1f(u.uSel, choisie); return u; };
  gl.depthMask(false); pose(pFond); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthMask(true);
  let u = pose(pTerre); gl.bindVertexArray(vTerre); gl.uniform1f(u.uTein, .20 + .05 * Math.min(1, Math.max(0, (cam.z - .8) / 6))); gl.uniform1f(u.uH, 0); gl.uniform2f(u.uOmbre, 0, -9 / H * (1 - .5 * tige())); gl.drawElements(gl.TRIANGLES, nTri, gl.UNSIGNED_INT, 0); gl.uniform2f(u.uOmbre, 0, 0); gl.drawElements(gl.TRIANGLES, nTri, gl.UNSIGNED_INT, 0);
  gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); u = pose(pLigne); const zc = Math.min(1, Math.max(0, (cam.z - 2) / 5)); if (zc > 0) { gl.uniform4f(u.uL, .09, .125, .247, .16 * zc); gl.bindVertexArray(vL[0][0]); gl.drawElements(gl.LINES, vL[0][1], gl.UNSIGNED_INT, 0); } gl.uniform4f(u.uL, .09, .125, .247, .20 + .30 * zc); gl.bindVertexArray(vL[1][0]); gl.drawElements(gl.LINES, vL[1][1], gl.UNSIGNED_INT, 0);
  const gs = souris[0] > 0 ? sol(...souris) : null, poseVol = om => { u = pose(pVol); gl.uniform1fv(u.uR, [0, 1, 2, 3, 4, 5].map(l => rayon(l) * gc.width / L)); gl.uniform1fv(u.uHaut, HAUT); gl.uniform2f(u.uPx, gc.width, gc.height); gl.uniform4f(u.uV, gc.width, gc.height, FOC, L / H); gl.uniform2f(u.uS, gs && !calme ? gs[0] : -9999, gs ? gs[1] : -9999); gl.uniform1f(u.uTige, tige()); gl.uniform1f(u.uSurv, survol); gl.uniform1f(u.uOmb, om); };
  gl.depthMask(false); poseVol(1); gl.bindVertexArray(vOmb); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, N - n3); gl.depthMask(true);
  poseVol(0); gl.bindVertexArray(vVol); gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, N); gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE); gl.bindVertexArray(null); dessus(ms, t);
}
function dessus(ms, t) {
  cx.setTransform(dpr, 0, 0, dpr, 0, 0); cx.clearRect(0, 0, L, H); zones = []; if (aube < 1 && !aubeT) return; const ti = tige();
  if (ti > .05 && !calme) { const hy = (1 - (Math.cos(cam.t) / Math.sin(cam.t) * FOC + oy)) / 2 * H; cx.globalAlpha = ti; for (let i = 0; i < 5; i++) nuage(((i * 377 + t * (6 + i * 2) - cam.b * L * .9) % (L + 260) + L + 260) % (L + 260) - 130, hy - 34 - (i * 53) % 90, .7 + (i % 3) * .35); cx.globalAlpha = 1; }
  if (!calme && aube >= 1) { /* un vol d'oiseaux : de temps en temps, sans prévenir */
    const vo = (ms - volOis.t0) / 17000; if (vo > 1) volOis = { t0: ms + 14000 + Math.random() * 22000, y: .12 + Math.random() * .45, s: Math.random() > .5 ? 1 : -1 }; else if (vo > 0) { cx.strokeStyle = '#17203F'; cx.lineWidth = 2; cx.lineCap = 'round'; const bx = volOis.s > 0 ? mg.g - 60 + vo * (L - mg.g + 200) : L + 60 - vo * (L - mg.g + 200), by = H * volOis.y + Math.sin(vo * 7) * 26; for (const o of oiseaux) { const x = bx - volOis.s * o.d[1] * 1.7, y = by + o.d[0], w = Math.sin(t * 7 + o.f) * 4; cx.beginPath(); cx.moveTo(x - 7, y - w); cx.quadraticCurveTo(x - 2, y - 1, x, y); cx.quadraticCurveTo(x + 2, y - 1, x + 7, y - w); cx.stroke(); } }
  }
  /* noms posés près des plus grandes montgolfières */
  if (cam.z > 2.6 && !mvt && ti < .5) { const occ = [], g = sol((mg.g + L) / 2, (H - mg.b) / 2); if (g) { const c = [...autour(g[0], g[1], Math.min(90, Math.max(L, H) / cam.z / 1.6))].filter(i => actif[theme(i)]).sort((a, b) => niv(b) - niv(a) || D.pop[b] - D.pop[a]).slice(0, 260); cx.textAlign = 'center'; let n = 0; for (const i of c) { const p = proj(X[i], Y[i]); if (!p || p[0] < mg.g + 20 || p[0] > L - 20 || p[1] < 10 || p[1] > H - mg.b) continue; const gr_ = (niv(i) > 3 ? 15 : 13) * GT; cx.font = `${niv(i) > 3 ? 700 : 500} ${gr_}px Gabarito,sans-serif`; const w = cx.measureText(noms[i]).width / 2 + 5, y = p[1] + rayon(niv(i)) + gr_ + 1; if (occ.some(o => Math.abs(o[0] - p[0]) < o[2] + w && Math.abs(o[1] - y) < 17 * GT) || p[0] - w < mg.g + 4 || p[0] + w > L - 4) continue; occ.push([p[0], y, w]); cx.lineWidth = 4; cx.lineJoin = 'round'; cx.strokeStyle = 'rgba(255,255,255,.92)'; cx.strokeText(noms[i], p[0], y); cx.fillStyle = '#17203F'; cx.fillText(noms[i], p[0], y); if (++n > 70) break; } } }
  /* scènes */
  for (let k = surg.length - 1; k >= 0; k--) { const s = surg[k], a = ms - s.t0; if (a < 0) continue; if (a > s.duree && s.i !== choisie) { surg.splice(k, 1); continue; } const p = proj(X[s.i], Y[s.i]); if (!p || p[0] < -80 || p[0] > L + 80) continue; const ap = calme ? 1 : eoB(Math.min(1, a / 620)), so = s.i === choisie ? 1 : Math.min(1, (s.duree - a) / 260), e = s.taille * (ti > .3 ? Math.min(1.5, Math.max(.45, p[2])) : 1); const y = p[1] - (ti > .3 ? 2 : rayon(niv(s.i)) * .4);
    SCENES.dessine(cx, K[D.fk[vue(s.i)]].cle, p[0], y, e, Math.max(0, ap * so), calme ? 1 : t, COUL[K[D.fk[vue(s.i)]].th]); if (s.etiq && ap > .6) zones.push([s.i, ...etiquette(p[0], y + 7, s.i, Math.max(0, Math.min(1, so)), s.etiq !== 'nom')]); zones.push([s.i, p[0] - e * .55, y - e, e * 1.1, e]); }
  if (survol >= 0 && !surg.some(s => s.i === survol)) { const p = proj(X[survol], Y[survol]); if (p) etiquette(p[0], p[1] + rayon(niv(survol)) * p[2] + 9, survol, 1, true); }
  /* graines */
  for (let k = graines.length - 1; k >= 0; k--) { const g = graines[k], u = (ms - g.t0) / g.ms; if (u < 0) continue; if (u >= 1) { graines.splice(k, 1); surgit(g.i, 11000, 84); note(theme(g.i), niv(g.i)); continue; } const p = proj(X[g.i], Y[g.i]); if (!p) continue; const s = eio(u), x = g.x + (p[0] - g.x) * s + Math.sin(u * 9 + k) * 22 * (1 - u), y = g.y + (p[1] - g.y) * s - Math.sin(u * Math.PI) * 130; graine(x, y - 30, .8, .4 * Math.cos(u * 6 + k), t + k, theme(g.i)); }
  if (enVol() && mvt && !calme) graine((mg.g + L) / 2 + Math.sin(t * .9) * 26, (H - mg.b) * .52 + Math.sin(t * 1.7) * 13, 1.9, Math.sin(t * .8) * .2, t, theme(voy.i));
  /* surgissement spontané quand la carte est au repos */
  if (aube >= 1 && !enVol() && ms > prochain && !document.hidden && choisie < 0 && !graines.length) { prochain = ms + (calme ? 9000 : 2600); const v = visibles(cam.z < 2 ? 4 : 3, 14).find(i => { const p = proj(X[i], Y[i]); return !surg.some(o => { const q = proj(X[o.i], Y[o.i]); return q && Math.abs(q[0] - p[0]) < 225 && Math.abs(q[1] - p[1]) < 135; }); }); if (v !== undefined && surg.length < 4) surgit(v, 7200, cam.z < 2 ? 70 : 84); }
  if (enVol() && mvt && ms - der > 380) { der = ms; const v = visibles(cam.z > 4 ? 2 : 4, 1)[0]; if (v !== undefined && surg.length < 7) surgit(v, 2300, 62, false); }
}

/* ───────────── 9. Le son, si on le veut ───────────── */
let ac = null, vent = null; const GAMME = [261.6, 293.7, 329.6, 392, 440, 523.3, 587.3, 659.3];
function note(t, l = 3) { if (!ac) return; const o = ac.createOscillator(), o2 = ac.createOscillator(), g = ac.createGain(), n = ac.currentTime; o.type = 'triangle'; o2.type = 'sine'; o.frequency.value = GAMME[t] * (l > 4 ? 2 : 1); o2.frequency.value = o.frequency.value * 2.005; g.gain.setValueAtTime(0, n); g.gain.linearRampToValueAtTime(.11, n + .012); g.gain.exponentialRampToValueAtTime(.0008, n + 1.9); o.connect(g); o2.connect(g); g.connect(ac.destination); o.start(); o2.start(); o.stop(n + 2); o2.stop(n + 2); }
function son(on) { if (on && !ac) { ac = new (window.AudioContext || window.webkitAudioContext)(); const b = ac.createBuffer(1, ac.sampleRate * 4, ac.sampleRate), d = b.getChannelData(0); let v = 0; for (let i = 0; i < d.length; i++) { v += (Math.random() * 2 - 1 - v) * .03; d[i] = v; } const s = ac.createBufferSource(); s.buffer = b; s.loop = true; vent = ac.createGain(); vent.gain.value = 0; s.connect(vent); vent.connect(ac.destination); s.start(); } else if (!on && ac) { ac.close(); ac = null; vent = null; } $('#son').setAttribute('aria-pressed', on); $('#son').setAttribute('aria-label', on ? 'Couper le son' : 'Activer le son'); if (on) [0, 2, 4, 7].forEach((n, i) => setTimeout(() => note(n), i * 130)); }
const souffleSon = v => { if (vent) vent.gain.linearRampToValueAtTime(v, ac.currentTime + 1); };

/* ───────────── 10. Le voyage ───────────── */
let voy = null; const vus = new Set();
const plat = () => cam.t < .3, km = (a, b) => Math.hypot(X[a] - X[b], Y[a] - Y[b]), kmT = (a, b) => { const o = i => D.dep[i] >= M.deps.findIndex(d => d[0] === '971'); return o(a) || o(b) ? '' : ` ${nf(km(a, b))} km`; };
/* jumelles : même indicateur à la une, de préférence loin et de taille voisine */
function jumelles(i, k, n = 6) { const l = []; for (let c = 0; c < N; c++) { if (c === i) continue; const j = deb[c]; let ok = D.fk[j] === k, b = ok ? 2 : 0; if (!ok) for (let q = j + 1; q < deb[c + 1]; q++) if (D.fk[q] === k && D.fl[q] >= 3) { ok = true; b = D.fl[q] / 4; break; } if (ok) l.push([c, b + Math.min(1.4, km(i, c) / 320) - .35 * Math.abs(D.taille[c] - D.taille[i]) + ((c * 7919) % 97) / 260 + niv(c) * .1]); } l.sort((a, b) => b[1] - a[1]); const s = [], dep = new Set([D.dep[i]]); for (const ecart of [170, 60]) for (const [c] of l) { if (s.length >= n) break; if (dep.has(D.dep[c]) || km(i, c) < ecart || s.some(z => km(z, c) < ecart)) continue; dep.add(D.dep[c]); s.push(c); } return { l: s, n: l.length }; }
function ensuite() { const v = voy, a = v.i; if (v.route) { const i = v.route[++v.p]; return i === undefined ? null : [i, `Étape ${v.p + 1} sur ${v.route.length}`]; }
  v.pas++; if (v.pas % 3 === 0) { const j = jumelles(a, D.fk[une(a)], 12).l.filter(c => !vus.has(c) && km(a, c) > 160); if (j.length) { const c = j[Math.floor(Math.random() * Math.min(5, j.length))]; return [c, `La même fierté${kmT(a, c) ? ',' + kmT(a, c) + ' plus loin' : ', par-delà les mers'}`]; } }
  const th = v.th.slice(-3), c = []; for (const r of [70, 130, 260]) { for (const i of autour(X[a], Y[a], r)) if (i !== a && !vus.has(i) && km(a, i) > 18 && niv(i) >= 3 && !th.includes(theme(i))) c.push([i, Math.random() * 3 + niv(i) * 1.1]); if (c.length > 6) break; } if (!c.length) { const i = Math.floor(Math.random() * N); return [i, 'Une rafale, et tout change']; } c.sort((x, y) => y[1] - x[1]); const i = c[0][0]; return [i, `Le vent a porté${kmT(a, i)}`]; }
function part(route, titre, cles) { $('#res').hidden = true; vus.clear(); surg.length = 0; const d = route ? route[0] : choisie >= 0 ? choisie : (() => { const v = visibles(4, 8); return v[Math.floor(Math.random() * v.length)] ?? 0; })(); voy = { i: d, pas: 0, th: [], route, cles, p: 0, titre, pause: false, reste: 0, car: [] }; choisie = -1; document.body.classList.add('vol'); $('#incline').setAttribute('aria-pressed', true); arrive(d, titre || 'Point de départ', 2600); souffleSon(.5); }
function arrive(i, lien, ms) { const a = voy.i; voy.i = i; voy.lien = lien; voy.th.push(theme(i)); vus.add(i); choisie = -1; $('#vol').hidden = true; const b = a === i ? cam.b : Math.atan2(-(X[i] - X[a]), Y[i] - Y[a]); souffleSon(.9); va({ x: X[i], y: Y[i], z: mobile() ? 7.5 : 10.5, t: 1.2, b }, ms ?? Math.min(5200, 2300 + km(a, i) * 6), () => pose_(i)); voy.vol = true; }
function pose_(i) { if (!voy) return; voy.vol = false; choisie = i; surg.length = 0; surgit(i, 1e9, mobile() ? 116 : 150, false); note(theme(i), niv(i)); souffleSon(.25); voy.car.push(i); voy.fin = performance.now() + 9000; carte(); }
function carte() { const i = voy.i, j = vue(i), k = K[D.fk[j]], v = $('#vol'); v.hidden = false; v.innerHTML = `<div id="temps"><i></i></div><p class="lien">${esc(voy.lien)}</p><h2>${esc(noms[i])} <span>${esc(ou(i))}</span></h2><p class="t" style="color:${SOMBRE[k.th]}">${esc(k.titre)}</p><p class="f">${esc(maj(fait(i, j)))}</p><p class="r">${esc(rang(i, j))}</p><div class="actions"><span class="chemins"><button class="puce" id="v-ici" type="button">S’arrêter ici</button><button class="puce" id="v-fil" type="button">Même fierté, ailleurs</button></span><span class="chemins"><button class="puce" id="v-pause" type="button">${voy.pause ? 'Reprendre' : 'Pause'}</button><button class="puce" id="v-suite" type="button" style="background:var(--encre);color:#fff">Repartir</button><button class="puce" id="v-fin" type="button">Quitter</button></span></div><div id="carnet" aria-label="Carnet de voyage">${voy.car.map(c => `<button type="button" data-i="${c}" title="${esc(noms[c])}" aria-label="Revoir ${esc(noms[c])}">${cerf(theme(c), 34, niv(c))}</button>`).join('')}</div>`;
  $('#annonce').textContent = `${noms[i]}, ${ou(i)}. ${k.titre}. ${fait(i, j)}. ${rang(i, j)}`; $('#v-ici').onclick = () => { const q = voy.i; quitte(false); fiche(q); }; $('#v-suite').onclick = suite; $('#v-fin').onclick = () => quitte(true); $('#v-pause').onclick = () => { voy.pause = !voy.pause; if (!voy.pause) voy.fin = performance.now() + 5000; $('#v-pause').textContent = voy.pause ? 'Reprendre' : 'Pause'; };
  $('#v-fil').onclick = () => { const jm = jumelles(i, D.fk[j], 10).l.filter(c => !vus.has(c)); if (!jm.length) return toast('Aucune autre commune ne partage celle-ci'); const c = jm[Math.floor(Math.random() * Math.min(4, jm.length))]; arrive(c, `La même fierté${kmT(i, c) ? ',' + kmT(i, c) + ' plus loin' : ', par-delà les mers'}`); }; $('#carnet').scrollLeft = 1e5; v.querySelectorAll('[data-i]').forEach(b => b.onclick = () => { voy.car = voy.car.filter(c => c !== +b.dataset.i); arrive(+b.dataset.i, 'Retour sur une étape'); }); }
function suite() { const n = ensuite(); if (!n) { quitte(true); toast('Fin du chemin. Le vent peut souffler ailleurs.'); return; } arrive(...n); }
function quitte(retour) { voy = null; document.body.classList.remove('vol'); $('#vol').hidden = true; choisie = -1; surg.length = 0; souffleSon(0); $('#incline').setAttribute('aria-pressed', false); if (retour) { trace = []; accueil(); va({ x: 600, y: 6578, z: zPays(), t: 0, b: 0 }, 2200); } else trace = []; }
function souffler() { if (cam.z > 2.500 || cam.t > .2) { va({ x: 600, y: 6578, z: zPays(), t: 0, b: 0 }, 1500, souffler); return; } surg.length = 0; graines = []; const l = [], t = performance.now(); for (let e = 0; e < 4000 && l.length < 7; e++) { const i = Math.floor(Math.random() * N); if (niv(i) < 3 || !actif[theme(i)]) continue; const p = proj(X[i], Y[i]); if (!p || p[1] < 120 || p[0] < mg.g + 70 || p[0] > L - 130 || l.some(c => { const q = proj(X[c], Y[c]); return Math.abs(q[0] - p[0]) < 165 && Math.abs(q[1] - p[1]) < 130; })) continue; l.push(i); } const x = (mg.g + L) / 2, y = H - mg.b - 40; l.forEach((i, k) => graines.push({ i, x, y, t0: t + k * 170, ms: 2300 + k * 120 })); if (calme) { graines = []; l.forEach(i => surgit(i, 11000, 84)); } prochain = t + 14000; souffleSon(.8); setTimeout(() => souffleSon(0), 3000); $('#annonce').textContent = 'Sept montgolfières se posent : ' + l.map(i => noms[i]).join(', '); if (mobile()) replie(true); }

/* chemins à thème : on relie de proche en proche */
const enfile = (l, dep) => { const r = [dep ?? l[0]], s = new Set(l); s.delete(r[0]); while (s.size && r.length < 14) { let b, bd = 1e9; for (const c of s) { const d = km(r[r.length - 1], c); if (d < bd) { bd = d; b = c; } } r.push(b); s.delete(b); } return r; }, tire = (l, n) => { const a = [...l], r = []; while (a.length && r.length < n) r.push(a.splice(Math.floor(Math.random() * a.length), 1)[0]); return r; };
const avec = (cles, min = 1) => { const s = new Set(cles.map(c => kid[c])), l = []; for (let i = 0; i < N; i++) if (s.has(D.fk[une(i)]) && niv(i) >= min) l.push(i); return l; };
const contient = cles => { const s = new Set(cles.map(c => kid[c])), l = []; for (let i = 0; i < N; i++) for (let q = deb[i]; q < deb[i + 1]; q++) if (s.has(D.fk[q])) { l.push(i); break; } return l; }, tresor = (nom, ...cles) => [nom, () => enfile(tire(contient(cles), 12)), cles];
const CHEMINS = [
  tresor('Décrocher les étoiles', 'o_meteorite', 'o_nuit', 'o_nom'),
  tresor('Sur les pas des peintres', 'o_peinte'),
  tresor('Silence, on tourne', 'o_film'),
  tresor('Rue du Bonheur', 'o_joie', 'o_devise'),
  tresor('Volcans, cascades et grottes', 'o_volcan', 'o_cascade', 'o_gouffre', 'o_gorge'),
  ['Suivre le soleil', () => { const r = []; for (let x = 1050; x > 120; x -= 78) { const c = []; for (let i = 0; i < N; i++) if (Math.abs(X[i] - x) < 24 && Math.abs(Y[i] - (6840 + Math.sin(x / 130) * 90)) < 70 && niv(i) >= 4) c.push(i); if (c.length) r.push(tire(c, 1)[0]); } return r; }],
  ['La route du courage', () => enfile(tire(avec(['h_juste', 'h_compagnon', 'h_comliberation', 'h_village']), 12))],
  ['La route des berceaux', () => enfile(tire(avec(['f_naissup', 'f_naistous', 'f_nais', 'x_elan'], 3), 12))],
  ['La route de l’égalité', () => enfile(tire(avec(['b_salaires', 'b_sportives', 'x_egalite', 'b_femmes', 'b_college'], 3), 12))],
  ['La route de l’énergie', () => enfile(tire(avec(['d_enr', 'd_solaire', 'x_transition'], 3), 12))],
  ['Les minuscules', () => { const l = []; for (let i = 0; i < N; i++) if (D.pop[i] > 0 && D.pop[i] < 100 && niv(i) >= 3) l.push(i); return enfile(tire(l, 12)); }],
  ['La fête', () => enfile(tire(avec(['c_festivals', 'x_culture', 'c_scene', 'c_microfolie'], 3), 12))],
  ['Les noms qui font sourire', () => { const s = new Set(['joyeuse', 'joyeux', 'plaisance', 'le paradou', 'beaurepaire', 'bonrepos', 'belleserre', 'saint amour', 'y', 'corps nuds', 'simple', 'vatan', 'bidon', 'graces', 'bonnes', 'bellevue la montagne', 'fleurie', 'rians', 'bonnefamille', 'mirabel', 'beausoleil', 'soleilhas', 'charmes', 'bon encontre', 'vinsobres', 'bienville', 'clairefontaine en yvelines', 'bons en chablais', 'montcuq en quercy blanc', 'chantemerle les bles', 'poil', 'saligos', 'contes', 'la foret sainte croix', 'moncontour', 'la charite sur loire', 'coussey', 'l isle jourdain', 'hautecoeur']), l = []; for (let i = 0; i < N; i++) if (s.has(plie(noms[i])) || D.fk[une(i)] === kid.o_palindrome) l.push(i); return enfile(tire(l, 13)); }],
  ['Par-delà les mers', () => { const l = []; for (const d of ['971', '972', '973', '974', '976', '2A', '2B']) { const k = M.deps.findIndex(z => z[0] === d), c = []; for (let i = 0; i < N; i++) if (D.dep[i] === k && niv(i) >= 3) c.push(i); l.push(...tire(c, 2)); } return enfile(l, l[0]); }]
];

/* ───────────── 10 bis. Écouter : seulement avec une voix française installée sur l'appareil, pour que rien ne sorte ───────────── */
let voix = null; const chercheVoix = () => { try { voix = speechSynthesis.getVoices().find(v => v.localService && /^fr/i.test(v.lang)) || null; } catch { } }, tais = () => { if (window.speechSynthesis) speechSynthesis.cancel(); }; if (window.speechSynthesis) { chercheVoix(); speechSynthesis.onvoiceschanged = chercheVoix; }
const lit = s => { if (!voix) return; if (speechSynthesis.speaking) return tais(); const u = new SpeechSynthesisUtterance(s); u.voice = voix; u.lang = voix.lang; u.rate = .95; speechSynthesis.speak(u); };

/* ───────────── 11. Les pages du panneau ───────────── */
const corps = $('#corps');
const nTh = new Array(9).fill(0); for (let i = 0; i < N; i++) nTh[theme(i)]++;
function lumiere(i) { const lat = 46.6, j = Math.floor((new Date() - new Date(new Date().getFullYear(), 0, 0)) / 864e5), dur = n => { const d = .4093 * Math.sin(6.28318 * (n - 81) / 365.24), p = lat * Math.PI / 180, c = (Math.sin(-.0145) - Math.sin(p) * Math.sin(d)) / (Math.cos(p) * Math.cos(d)); return 1440 / Math.PI * Math.acos(Math.max(-1, Math.min(1, c))); }, m = dur(j), g = (m - dur(j - 1)) * 60; const d = new Date().toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' }); return `Le ${d}, environ ${Math.floor(m / 60)} h ${String(Math.round(m % 60)).padStart(2, '0')} de jour au centre du pays${g > 1 ? `. C’est ${g >= 60 ? `${Math.round(g / 60)} min` : `${Math.round(g)} secondes`} de lumière de plus qu’hier.` : '.'}`; }
const adresse = h => { try { if (location.hash !== h) history.replaceState(null, '', h || location.pathname + location.search); } catch { } };
$('#logo').innerHTML = cerf(0, 74);
function accueil() {
  choisie = -1; adresse(''); titrePage(''); tais();
  document.body.classList.remove('fiche');
  corps.innerHTML = `<button class="grand" id="porter" type="button"><svg width="34" height="34" viewBox="0 0 34 34" aria-hidden="true"><path d="M17 2a11 11 0 0111 11c0 5-5 8-7.500 11h-7C11 21 6 18 6 13A11 11 0 0117 2z" fill="#FFD12B"/><path d="M17 2c4 3 5 7 5 11 0 5-2 8-3 11h-4c-1-3-3-6-3-11 0-4 1-8 5-11z" fill="#fff"/><path d="M13.500 27h7l-.8 5h-5.400z" fill="#fff"/></svg><span>Se laisser porter<small>Survoler le pays, au gré du vent</small></span></button>
  <div class="tuiles"><button class="tuile" id="timbrer" type="button"><svg width="28" height="28" viewBox="0 0 34 34" fill="none" stroke="#17203F" stroke-width="2.6" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h28v19H3zM17 12v11M22 19h6M22 23h6"/><path d="M24 11.5h4v4h-4z" fill="#E2382D" stroke="none"/></svg>Carte postale<small>Une pour chaque commune, à imprimer</small></button><button class="tuile" id="souffler" type="button"><svg width="28" height="28" viewBox="0 0 34 34" fill="none" stroke="#17203F" stroke-width="2.600" stroke-linecap="round"><path d="M3 12h17a5 5 0 10-5-5M3 18h24a5 5 0 11-5 5M3 24h10a4 4 0 11-4 4"/></svg>Souffler<small>Sept communes, au hasard du vent</small></button></div>
  <h3>Partir sur un chemin</h3><div class="chemins">${CHEMINS.slice(0, 5).map((c, i) => `<button class="puce" type="button" data-ch="${i}">${c[0]}</button>`).join('')}</div><details class="plus"><summary>${CHEMINS.length - 5} autres chemins</summary><div class="chemins">${CHEMINS.slice(5).map((c, i) => `<button class="puce" type="button" data-ch="${i + 5}">${c[0]}</button>`).join('')}</div></details>
  <h3>Neuf façons de briller</h3><p class="regle">Le motif de la toile dit ce qui distingue la commune.</p><ul class="themes">${TH.map(t => `<li><button type="button" aria-pressed="${!!actif[t.i]}" data-th="${t.i}">${cerf(t.i, 34, 4)}<span><b>${t.nom}</b><small>${t.dit}, ${nf(nTh[t.i])} communes</small></span></button></li>`).join('')}</ul><div class="chemins" id="tout" ${actif.every(Boolean) ? 'hidden' : ''}><button class="puce" type="button" data-tout>Tout réafficher</button></div>
  <h3>Plus elle rayonne loin, plus sa montgolfière prend de la hauteur</h3><div class="taille">${[1, 2, 3, 4, 5].map(l => `<div>${cerf(1, [14, 18, 25, 33, 44][l - 1], l)}<i style="height:${[10, 24, 44, 70, 104][l - 1]}px"></i>${['Discrète et solide', 'Autour d’elle', 'Dans son départe&shy;ment', 'Dans sa région', 'Dans tout le pays'][l - 1]}</div>`).join('')}</div>
  <p class="lumiere">${lumiere()}</p>
  <details><summary>Comment c’est choisi</summary><p>${nf(K.length)} indicateurs publics sont calculés pour les ${nf(N)} communes. Pour chacun, la carte cherche le plus grand territoire à l’échelle duquel la commune se distingue : pays, région, département, communes de même taille, intercommunalité.</p><ul><li>Un minimum d’observations est exigé : cinq naissances ne font pas une tendance.</li><li>Une marge de prudence de 95 % est appliquée aux taux calculés sur de petits effectifs.</li><li>Le calcul compare les communes pour trouver où chacune se distingue. En cas d’égalité, il retient la position la plus prudente. Ces positions ne sont jamais affichées.</li><li>La fierté mise en avant est la plus haute, en variant les talents au sein d’une même intercommunalité.</li><li>Certains résultats croisent plusieurs sources : grandir sans consommer de terres, ou voir monter ensemble habitants, emplois et naissances.</li></ul></details>
  <details><summary>Ce que la carte ne fait jamais</summary><ul><li>Aucun classement, aucun podium. La carte dit où une fierté se remarque, jamais qui passe devant qui.</li><li>Les données de délinquance, de revenu et de pauvreté sont écartées : elles se prêtent aux comparaisons blessantes.</li><li>Aucun nom d’élu, aucune donnée personnelle. Les seules personnes citées sont des figures publiques de l’histoire et des sciences.</li></ul></details>
  <details><summary>Limites à connaître</summary><ul><li>Avec ${nf(K.length)} indicateurs, chaque commune brille quelque part : c’est le but. Ce n’est donc pas un palmarès.</li><li>Les lieux de naissance et les jumelages viennent de Wikidata, base collaborative : à confirmer avant de les citer.</li><li>Le recensement repose sur cinq années d’enquête. Il décrit une période, pas la semaine dernière.</li><li>Les trésors sont des trouvailles, pas des mérites : films et tableaux viennent de Wikidata, lavoirs, fontaines et cascades de la carte de l’IGN, qui n’a pas tout vu. Les noms de rues viennent du fichier des impôts.</li><li>Les noms des habitants viennent d’Habitants.fr. À vérifier avant de les citer.</li><li>Les effectifs des écoles sont ceux de la rentrée 2025.</li><li>Certaines listes sont incomplètes : petites cités de caractère (2023), jumelages, festivals.</li><li>Les territoires d’outre-mer sont rapprochés de l’Hexagone, à des échelles différentes.</li></ul></details>
  <details><summary>Les ${nf(new Set(K.map(k => k.src[0])).size)} sources</summary><ul>${[...new Map(K.map(k => [k.src[0], k.src])).values()].map(s => `<li>${/^https:/.test(s[1]) ? `<a href="${esc(s[1])}" target="_blank" rel="noopener">${esc(s[0])}</a>` : esc(s[0])}</li>`).join('')}<li><a href="https://www.data.gouv.fr/datasets/6a9899255369f45f95bdd226" target="_blank" rel="noopener">Habitants.fr, référentiel des gentilés</a></li><li>IGN et Etalab, contours administratifs, millésime le plus récent. Projection Lambert-93, outre-mer en projection locale.</li></ul><p>Données assemblées le 30 décembre 2026. Producteurs cités sous leurs licences ouvertes respectives.</p></details><p class="pied">Accessibilité : non conforme. Aucun audit RGAA n’a encore été mené. Une <button class="lien" type="button" data-texte>version texte</button> donne tout le contenu.${window.SITE ? ` Version ${esc(window.SITE)}. <a href="https://sandrineanne.github.io/au-beau-fixe/presentation.html" target="_blank" rel="noopener">Découvrir l’outil</a>, <a href="https://github.com/SandrineAnne/au-beau-fixe" target="_blank" rel="noopener">méthode, données et code</a>.` : ''}</p>`;
  corps.scrollTop = 0;
}
function fiche(i, vole = true) {
  if (mobile()) replie(false); choisie = i; survol = -1; surg.length = 0; const j = une(i), k = K[D.fk[j]], t = theme(i), jm = jumelles(i, D.fk[j]), l = [], tr = []; for (let q = deb[i] + 1; q < deb[i + 1]; q++) (K[D.fk[q]].th === 8 ? tr : l).push(q); l.sort((a, b) => D.fl[b] - D.fl[a]); tr.sort((a, b) => D.fl[b] - D.fl[a]);
  const elan = [j, ...l].filter(q => ['x_elan', 'f_evol', 'f_max', 'f_rebond', 'f_gagne', 'f_naissup', 'f_nais', 'd_crea', 'g_emplois', 'a_assos', 'a_clubs', 'd_invest', 'c_festivals', 'f_accueil', 'a_conseil'].includes(K[D.fk[q]].cle)).slice(0, 3);
  const vois = []; for (let c = 0; c < N; c++) if (c !== i && D.epci[c] === D.epci[i] && M.epcis[D.epci[i]]) vois.push(c); vois.sort((a, b) => niv(b) - niv(a));
  adresse('#c' + codes[i]);
  document.body.classList.add('fiche'); corps.innerHTML = `<button class="retour" type="button" data-accueil>Retour à la carte</button><h2 tabindex="-1" id="titre">${esc(noms[i])}</h2><p class="ou">${esc(ou(i))}, ${HAB(i)}${gent[i] && D.pop[i] > 1 ? `, les ${esc(gent[i].split(', ')[0])}` : ''}</p>
  <div class="deux seul"><button class="mini" type="button" data-postale><svg width="26" height="26" viewBox="0 0 34 34" fill="none" stroke="#17203F" stroke-width="2.6" stroke-linejoin="round" aria-hidden="true"><path d="M3 8h28v19H3zM17 12v11M22 19h6M22 23h6"/><path d="M24 11.5h4v4h-4z" fill="#E2382D" stroke="none"/></svg><span>Carte postale</span></button></div>
  <div class="une" style="background:${SOMBRE[t]}"><canvas class="scene" id="sc" aria-hidden="true"></canvas><span class="t">${esc(k.titre)}</span><span class="f">${esc(maj(fait(i, j)))}</span><span class="r">${esc(rang(i, j))}</span></div>
  <p class="preuve">Preuve : ${lien(k)}. Règle : ${esc(k.regle)}.</p>
  <div class="micro"><p id="dire">${esc(dire(i, j))}</p><div class="actions"><button class="puce" type="button" data-copie="dire">Copier la phrase</button>${voix ? '<button class="puce" type="button" data-lit>Écouter</button>' : ''}</div></div>
  ${tr.length ? `<h3>${tr.length > 1 ? 'Les trésors dénichés ici' : 'Le trésor déniché ici'}</h3><ul class="tresors">${tr.map(q => { const z = K[D.fk[q]]; return `<li><canvas data-cle="${z.cle}" aria-hidden="true"></canvas><div><b>${esc(z.titre)}</b><p>${esc(maj(fait(i, q)))}.</p><details><summary>D’où ça vient</summary><p>${rang(i, q) ? esc(rang(i, q)) + '. ' : ''}${lien(z)}. Règle : ${esc(z.regle)}.</p></details><button class="puce" type="button" data-phrase="${q}">Copier la phrase</button></div></li>`; }).join('')}</ul>` : ''}
  ${elan.length > 1 ? `<h3>L’élan, preuves à l’appui</h3><div class="micro"><p id="dyn">${esc(maj(aNom[i]))}, l’élan se mesure : ${elan.map(q => esc(fait(i, q))).join(' ; ')}.</p><div class="actions"><button class="puce" type="button" data-copie="dyn">Copier la phrase</button></div></div>` : ''}
  ${jm.l.length ? `<h3>La même fierté, ailleurs</h3><p class="preuve">${jm.n > 1 ? `${nf(jm.n)} communes la partagent.` : 'Une autre commune la partage.'} ${jm.l.length > 1 ? `En voici ${jm.l.length}.` : ''}</p><div class="actions"><button class="puce" type="button" data-semblables>Les voir sur la carte</button></div><ul class="autres">${jm.l.map(c => `<li><button type="button" data-va="${c}">${cerf(t, 30, niv(c))}<span><b>${esc(noms[c])}</b><small>${esc(M.deps[D.dep[c]][1])}${kmT(i, c) ? ', à' + kmT(i, c) : ''}</small></span></button></li>`).join('')}</ul>` : ''}
  ${l.length ? `<h3>${l.length > 1 ? `Et ${l.length} autres raisons d’être fiers` : 'Et une autre raison d’être fiers'}</h3><div class="liste">${l.map(q => { const z = K[D.fk[q]]; return `<details><summary>${cerf(z.th, 30, D.fl[q])}<span><b>${esc(z.titre)}</b><small>${esc(maj(fait(i, q)))}</small></span></summary><div>${rang(i, q) ? `<p>${esc(rang(i, q))}. ${NIV[D.fl[q]]}.</p>` : ''}<p>${lien(z)}. Règle : ${esc(z.regle)}.</p><div class="actions"><button class="puce" type="button" data-phrase="${q}">Copier la phrase</button></div></div></details>`; }).join('')}</div>` : ''}
  ${vois.length ? `<h3>Ensemble, dans ${esc(interco(i))}</h3><p class="preuve">${vois.length + 1} communes, autant de talents qui se complètent.</p><ul class="autres">${vois.slice(0, 60).map(c => `<li><button type="button" data-va="${c}">${cerf(theme(c), 26, niv(c))}<span><b>${esc(noms[c])}</b><small>${esc(K[D.fk[une(c)]].titre)}</small></span></button></li>`).join('')}</ul>` : ''}`;
  corps.scrollTop = 0; semblables = jm.l; note(t, niv(i)); titrePage(noms[i]); if (!$('#aide').hidden || aube < 1) return void (vole && va({ x: X[i], y: Y[i], z: 9, t: 0, b: 0 })); $('#titre').focus({ preventScroll: true });
  if (vole) va({ x: X[i], y: Y[i], z: Math.max(9, Math.min(26, 60 / Math.sqrt(Math.max(boite[i * 4 + 2] - boite[i * 4], 2)))), t: 0, b: 0 }, undefined);
}
const lien = k => /^https:/.test(k.src[1]) ? `<a href="${esc(k.src[1])}" target="_blank" rel="noopener">${esc(k.src[0])}</a>` : esc(k.src[0]);
const replie = v => { $('#pan').classList.toggle('bas', v); $('#repli').textContent = v ? 'Ouvrir' : 'Réduire'; $('#repli').setAttribute('aria-expanded', !v); };
let tt; function toast(s) { const e = $('#toast'); e.textContent = s; const dl = document.querySelector('dialog[open]'); (dl || document.body).append(e); void e.offsetWidth; e.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => e.classList.remove('on'), 2600); }
async function copie(s) { try { await navigator.clipboard.writeText(s); toast('Texte copié'); } catch { const a = document.createElement('textarea'); a.value = s; document.body.append(a); a.select(); const ok = document.execCommand('copy'); a.remove(); toast(ok ? 'Texte copié' : 'Copie refusée par le navigateur : sélectionner le texte à la main'); } }
$('#repli').onclick = () => replie(!$('#pan').classList.contains('bas'));
corps.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const d = b.dataset;
  if (b.id === 'porter') part(); else if (b.id === 'souffler') souffler(); else if (d.ch) { const r = CHEMINS[d.ch][1](); r.length ? part(r, CHEMINS[d.ch][0], CHEMINS[d.ch][2]) : toast('Aucune étape avec ces couleurs'); }
  else if (d.th) { const i = +d.th; if (actif.every(Boolean)) actif.fill(0), actif[i] = 1; else { actif[i] = 1 - actif[i]; if (!actif.some(Boolean)) actif.fill(1); } surg.length = 0; corps.querySelectorAll('[data-th]').forEach(x => x.setAttribute('aria-pressed', !!actif[x.dataset.th])); $('#tout').hidden = actif.every(Boolean); note(i); }
  else if ('texte' in d) texte(true);
  else if ('tout' in d) { actif.fill(1); corps.querySelectorAll('[data-th]').forEach(x => x.setAttribute('aria-pressed', true)); $('#tout').hidden = true; }
  else if ('accueil' in d) { surg.length = 0; accueil(); va({ x: 600, y: 6578, z: zPays(), t: 0, b: 0 }, 1500); } else if (d.va) fiche(+d.va); else if (d.copie) copie($('#' + d.copie).textContent); else if (d.phrase) copie(dire(choisie, +d.phrase)); else if ('semblables' in d) montreSemblables(); else if ('lit' in d) lit($('#dire').textContent); else if ('postale' in d) PAPIER.ouvre(choisie); else if (b.id === 'timbrer') { attenteCarte = true; q.placeholder = 'Quelle commune ?'; q.focus(); toast('Choisir la commune de la carte postale'); } });
let attenteCarte = false;
function montreSemblables() { const l = [choisie, ...semblables]; surg.length = 0; if (mobile()) replie(true); va({ x: 600, y: 6578, z: zPays(), t: 0, b: 0 }, 1500, () => l.forEach((i, k) => surgit(i, 1e9, mobile() ? 36 : 62, 'nom', k * 150))); $('#annonce').textContent = 'La même fierté : ' + l.map(i => noms[i]).join(', '); }
corps.addEventListener('toggle', e => { if (e.target.closest('.liste') && e.target.open) note(5); }, true);

/* scène animée dans la fiche */
function petits(t) { for (const c of corps.querySelectorAll('.tresors canvas')) { const b = c.getBoundingClientRect(); if (b.bottom < 0 || b.top > innerHeight || !b.width) continue; const w = Math.round(b.width * dpr), h = Math.round(b.height * dpr); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } const g = c.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, b.width, b.height); SCENES.dessine(g, c.dataset.cle, b.width / 2, b.height - 8, 82, 1, calme ? 1 : t, COUL[8]); } }
function petite(t) { petits(t); const c = $('#sc'); if (!c || enVol()) return; const w = c.clientWidth, h = c.clientHeight; if (!w) return; if (c.width !== Math.round(w * dpr)) { c.width = w * dpr; c.height = h * dpr; } const g = c.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h); SCENES.dessine(g, K[D.fk[une(choisie)]].cle, w / 2, h - 10, 134, 1, calme ? 1 : t, COUL[theme(choisie)]); }

/* enregistrer un fichier : par le navigateur, ou par la page hôte quand la carte est ouverte dans Claude */
async function enregistre(nom, blob) { let ok = false; try { const d = window.claude && await Promise.race([window.claude.use('downloads'), new Promise(r => setTimeout(() => r(null), 4000))]); if (d) { await d.save({ filename: nom, data: blob }); ok = true; } } catch { } if (!ok && !window.claude) { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nom; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 8000); ok = true; } toast(ok ? 'Fichier enregistré' : 'Enregistrement non disponible ici : ouvrir le fichier de la carte dans un navigateur'); return ok; }
/* contour d'une commune, en kilomètres : une liste d'anneaux */
function contour(i) { let p = debC[0][i], r = debC[1][i], k = debC[2][i]; const l = []; for (let q = 0; q < D.com_n[i]; q++) { for (let z = 0; z < D.poly_n[p]; z++) { const f = []; for (let m = 0; m < D.ring_n[r]; m++) { let a = D.ring_a[k++]; const inv = a < 0; if (inv) a = ~a; const e = []; for (let j = dA[a]; j < dA[a + 1]; j++) e.push([PX[j], PY[j]]); if (inv) e.reverse(); f.push(...e.slice(0, -1)); } l.push(f); r++; } p++; } return l; }

/* ───────────── 12. Recherche ───────────── */
let trv = [], sel = -1; const q = $('#q'), res = $('#res');
q.addEventListener('input', () => { const s = plie(q.value).replace(/\bst\b/g, 'saint').replace(/\bste\b/g, 'sainte'); trv = []; if (s.length > 0) { const a = [], b = []; for (let i = 0; i < N; i++) { const c = cles[i]; if (c === s || codes[i].toLowerCase() === s) a.unshift(i); else if (c.startsWith(s)) a.push(i); else if (s.length > 2 && c.includes(' ' + s)) b.push(i); } const ex = a.filter(i => cles[i] === s), re = a.filter(i => cles[i] !== s).sort((x, y) => D.pop[y] - D.pop[x]); b.sort((x, y) => D.pop[y] - D.pop[x]); trv = [...ex.sort((x, y) => D.pop[y] - D.pop[x]), ...re, ...b].slice(0, 12); } sel = trv.length ? 0 : -1; liste(s); });
function liste(s) { res.hidden = !s; q.setAttribute('aria-expanded', !!s); res.innerHTML = trv.length ? trv.map((i, k) => `<li role="option" id="r${k}" aria-selected="${k === sel}" data-k="${k}">${esc(noms[i])}<span>${esc(M.deps[D.dep[i]][1])}</span></li>`).join('') : '<li>Aucune commune à ce nom. Vérifier l’orthographe ou taper le code Insee.</li>'; q.setAttribute('aria-activedescendant', sel >= 0 ? 'r' + sel : ''); }
const prend = k => { const i = trv[k]; if (i === undefined) return; q.value = ''; res.hidden = true; q.setAttribute('aria-expanded', false); q.blur(); q.placeholder = 'Chercher une commune'; fiche(i); if (attenteCarte) { attenteCarte = false; PAPIER.ouvre(i); } };
q.addEventListener('keydown', e => { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(0, Math.min(trv.length - 1, sel + (e.key === 'ArrowDown' ? 1 : -1))); liste(q.value); } else if (e.key === 'Enter') prend(sel); else if (e.key === 'Escape') { res.hidden = true; } }); res.addEventListener('pointerdown', e => { const l = e.target.closest('[data-k]'); if (l) { e.preventDefault(); prend(+l.dataset.k); } }); q.addEventListener('blur', () => setTimeout(() => res.hidden = true, 150)); q.addEventListener('focus', () => { if (mobile()) replie(false); });

/* ───────────── 13. Gestes ───────────── */
const mo = $('#monde'), doigts = new Map(); let dep = null, pince = null;
const zoome = (f, px, py) => { const a = sol(px, py); cam.z = Math.max(Math.min(.55, zPays() * .8), Math.min(60, cam.z * f)); const b = sol(px, py); if (a && b) { cam.x += a[0] - b[0]; cam.y += a[1] - b[1]; } borne(); }, borne = () => { cam.x = Math.max(-60, Math.min(1270, cam.x)); cam.y = Math.max(6020, Math.min(7130, cam.y)); };
mo.addEventListener('pointerdown', e => { mo.setPointerCapture(e.pointerId); doigts.set(e.pointerId, [e.clientX, e.clientY]); if (aubeT && aube < 1) { aubeT = performance.now() - 5200; } if (doigts.size === 1) dep = { x: e.clientX, y: e.clientY, g: sol(e.clientX, e.clientY), b: false }; if (doigts.size === 2) { const [a, b] = [...doigts.values()]; pince = Math.hypot(a[0] - b[0], a[1] - b[1]); if (dep) dep.b = true; } });
mo.addEventListener('pointermove', e => { souris = [e.clientX, e.clientY]; if (!doigts.has(e.pointerId)) { if (!enVol()) { const z = zones.find(z => e.clientX > z[1] && e.clientX < z[1] + z[3] && e.clientY > z[2] && e.clientY < z[2] + z[4]); survol = z ? z[0] : aube >= 1 ? touche(e.clientX, e.clientY) : -1; mo.classList.toggle('vise', survol >= 0); } return; } doigts.set(e.pointerId, [e.clientX, e.clientY]);
  if (doigts.size === 2) { const [a, b] = [...doigts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); zoome(d / pince, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); pince = d; return; } if (!dep) return; if (!dep.b && Math.hypot(e.clientX - dep.x, e.clientY - dep.y) > 5) { dep.b = true; mvt = null; mo.classList.add('tire'); if (voy) { voy.pause = true; const p = $('#v-pause'); if (p) p.textContent = 'Reprendre'; } dep.g = sol(e.clientX, e.clientY); } if (dep.b && dep.g) { const g = sol(e.clientX, e.clientY); if (g && Math.hypot(g[0] - dep.g[0], g[1] - dep.g[1]) < 700) { cam.x += dep.g[0] - g[0]; cam.y += dep.g[1] - g[1]; borne(); } } });
const lache = e => { doigts.delete(e.pointerId); mo.classList.remove('tire'); if (dep && !dep.b && e.type === 'pointerup') { const z = zones.find(z => e.clientX > z[1] && e.clientX < z[1] + z[3] && e.clientY > z[2] && e.clientY < z[2] + z[4]), i = z ? z[0] : touche(e.clientX, e.clientY); if (i >= 0) { if (voy) { arrive(i, 'Un détour'); } else fiche(i); } } if (!doigts.size) dep = null; pince = null; };
mo.addEventListener('pointerup', lache); mo.addEventListener('pointercancel', lache); mo.addEventListener('pointerleave', () => { survol = -1; souris = [-9999, -9999]; });
mo.addEventListener('wheel', e => { e.preventDefault(); mvt = null; if (voy) voy.pause = true; zoome(Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0016)), e.clientX, e.clientY); }, { passive: false });
const cen = () => [(mg.g + L) / 2, (H - mg.b) / 2], dz = f => { const z0 = cam.z; va({ z: Math.max(.55, Math.min(60, z0 * f)) }, 420, null, false); }; $('#plus').onclick = () => dz(1.9); $('#moins').onclick = () => dz(1 / 1.9); $('#pays').onclick = () => { if (voy) quitte(true); else { va({ x: 600, y: 6578, z: zPays(), t: 0, b: 0 }, 1500); } };
$('#incline').onclick = () => { if (voy) return quitte(true); const p = cam.t < .3; $('#incline').setAttribute('aria-pressed', p); va({ t: p ? 1.18 : 0, b: 0, z: p ? Math.max(cam.z, 8) : cam.z }, 1500, null, false); }; $('#aube').onclick = () => { if (calme) return toast('Les mouvements sont arrêtés : voir « Confort de lecture »'); surg.length = 0; if (voy) quitte(true); else va({ x: 600, y: 6578, z: zPays(), t: 0, b: 0 }, 900); leve(); }; $('#son').onclick = () => son(!ac);
addEventListener('keydown', e => { if (e.target.matches('input,textarea') || document.querySelector('dialog[open]')) return; if (!$('#aide').hidden) { if (e.key === 'Escape') finAide(); return; } const p = 90 / cam.z, f = { ArrowLeft: [-p, 0], ArrowRight: [p, 0], ArrowUp: [0, p], ArrowDown: [0, -p] }[e.key]; if (f && !e.target.closest('#pan')) { e.preventDefault(); const cb = Math.cos(cam.b), sb = Math.sin(cam.b); va({ x: cam.x + cb * f[0] - sb * f[1], y: cam.y + sb * f[0] + cb * f[1] }, 260, null, false); } else if (e.key === '+' || e.key === '=') dz(1.5); else if (e.key === '-') dz(1 / 1.5); else if (e.key === 'Escape' && voy) quitte(true); else if (e.key === ' ' && voy && !e.target.closest('button')) { e.preventDefault(); suite(); } });

/* ───────────── 14. Prise en main (seule à la première visite) ───────────── */
$('#aide-l').innerHTML = [[cerf(3, 42, 5), '<b>Toucher une montgolfière</b> ou chercher une commune : sa fierté, la preuve, la phrase prête à dire.'], [cerf(0, 42, 5), '<b>Se laisser porter</b> : la carte se couche, le vent emmène d’une commune à l’autre. On s’arrête où l’on veut.'], [cerf(4, 42, 5), '<b>Voir qui partage la même fierté</b> : depuis la fiche d’une commune, les autres apparaissent sur la carte.']].map(a => `<li>${a[0]}<span>${a[1]}</span></li>`).join('');
let avant = null; const derriere = v => { for (const e of document.querySelectorAll('#monde,#pan,#outils,#vol')) e.inert = v; }; function ouvreAide() { avant = document.activeElement; derriere(true); $('#aide').hidden = false; $('#aide-ok').focus(); } function finAide() { $('#aide').hidden = true; derriere(false); try { localStorage.setItem('fiertes-aide', '1'); } catch { } avant && avant.focus && avant.focus(); } $('#aide-ok').onclick = finAide; $('#aidebt').onclick = ouvreAide; $('#aide').onclick = e => { if (e.target.id === 'aide') finAide(); }; $('#aide').addEventListener('keydown', e => { if (e.key === 'Tab') { e.preventDefault(); $('#aide-ok').focus(); } });
function finAube() { prochain = performance.now() + 700; let vu = 1; try { vu = localStorage.getItem('fiertes-aide'); } catch { } if (!vu && !location.hash) setTimeout(() => { if (!voy && choisie < 0 && lecture.hidden && !document.querySelector('dialog[open]')) ouvreAide(); }, 5200); }

/* ───────────── 14 bis. Confort de lecture ───────────── */
$('#confortbt').onclick = () => $('#confort').showModal(); $('#cf-x').onclick = () => $('#confort').close(); $('#cf-l').onclick = () => { $('#confort').close(); if (voy) quitte(false); texte(true, choisie); };
$('#cf-m').onchange = e => { garde('mouvement', e.target.checked); confort(); if (calme) { aube = 1; aubeT = null; if (mvt) { Object.assign(cam, mvt.e); const f = mvt.fin; mvt = null; f && f(); } if (voy) voy.pause = true; } }; $('#cf-t').onchange = e => { garde('texte', e.target.checked); confort(); mg = marges(); dispatchEvent(new Event('resize')); }; $('#cf-c').onchange = e => { garde('contraste', e.target.checked); garde('contraste-non', !e.target.checked); confort(); };

/* ───────────── 15. En route ───────────── */
const API = window.CARTE = { enregistre, contour, vole, cerf, COUL, SOMBRE, clair, ou, maj, ins, esc, nf, toast, copie, duNom, interco, aNom, get calme() { return calme; }, get GT() { return GT; }, texte, confort, garde, TH, lignesDe: i => { const l = []; for (let q = deb[i]; q < deb[i + 1]; q++) l.push(q); return l; }, cam, va, fiche, part, souffler, surgit, N, noms, codes, fait, rang, dire, une, theme, niv, deb, D, K, M, CHEMINS, jumelles, gent, trouve, get voy() { return voy; }, get aube() { return aube; }, set aube(v) { aube = v; aubeT = null; }, touche, proj, X, Y };
addEventListener('resize', () => { taille(); if (cam.z < 1.3 && !voy) cam.z = zPays(); }); taille(); mg = marges(); cam.x = 600; cam.y = 6578; cam.z = zPays(); const lienDirect = location.hash; accueil();
const parHash = h => { let w = ''; try { w = decodeURIComponent(typeof h === 'string' ? h : location.hash); } catch { } const nq = w.match(/^#q=(.{1,80})$/i); if (nq) { const p = plie(nq[1]), l = []; cles.forEach((c, i) => { if (c === p) l.push(i); }); if (l.length === 1) { fiche(l[0], aube >= 1); return true; } q.value = nq[1]; q.dispatchEvent(new Event('input', { bubbles: true })); return false; } const m = (typeof h === 'string' ? h : location.hash).match(/^#c?([0-9AB]{5})$/i); if (!m) return false; const i = codes.indexOf(m[1].toUpperCase()); if (i < 0) return false; if (i !== choisie) fiche(i, aube >= 1); return true; }; addEventListener('hashchange', () => parHash());
let dms = 0; const boucle = ms => { requestAnimationFrame(boucle); if (document.hidden) return; fluide(ms); image(ms); if (vues % 2 === 0) petite(ms / 1000); if (voy && !voy.vol && !voy.pause && $('#aide').hidden) { const r = 1 - (voy.fin - ms) / 9000, b = $('#temps i'); if (b) b.style.width = Math.min(100, r * 100) + '%'; if (ms > voy.fin) suite(); } dms = ms; };
await document.fonts.ready; jauge(100); if (lienDirect && parHash(lienDirect)) { aube = 1; prochain = 0; const i = choisie; cam.x = X[i]; cam.y = Y[i]; cam.z = 9; } else if (!calme) leve(); else finAube();
requestAnimationFrame(boucle); $('#attente').style.opacity = 0; setTimeout(() => $('#attente').remove(), 650);
})().catch(e => { console.error(e); const t = document.querySelector('#attente-txt'); if (t) t.textContent = 'La carte n’a pas pu s’ouvrir : ' + e.message; });
