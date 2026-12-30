"""Étape 1c — Les recoins des données publiques : rues, cascades, cloches, météorites, méridiens, noms, nuits noires, appellations.

Chaque trouvaille est un fait vérifiable, tiré d'un fichier officiel, jamais une appréciation."""
from chemins import BRUT, DONNEES
import json, re, sqlite3, unicodedata, duckdb, numpy as np, pandas as pd, geopandas as gpd
from shapely.geometry import LineString
R = BRUT; Z = R+'insolite/'; O = DONNEES
ref = pd.read_parquet(O+'ref.parquet').set_index('code'); codes = set(ref.index); deleg = {x['code']: x['chefLieu'] for x in json.load(open(R+'deleg.json')) if x.get('chefLieu')}
def un(x):
    x = str(x).replace('.0', '').zfill(5)
    if x in codes: return x
    if x[:3] == '751': return '75056'
    if x[:4] == '6938': return '69123'
    if '13201' <= x <= '13216': return '13055'
    y = deleg.get(x); return y if y in codes else None
norm = lambda s: s.map({x: un(x) for x in s.dropna().unique()})
asc = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', s.lower().replace('œ', 'oe')).encode('ascii', 'ignore').decode())
NUM, TR = {}, {}
def num(k, v): v = pd.Series(v, dtype=float).dropna(); v = v[v.index.isin(codes)]; NUM[k] = v; print(f'{k:14s} n={len(v):6d} médiane={v.median():.3g} max={v.max():.4g}')
def trait(k, idx, v=1.0, t=''): d = pd.DataFrame({'v': v, 'txt': t}, index=pd.Index(idx)); d = d[d.index.isin(codes)]; d = d[~d.index.duplicated()]; TR[k] = d; print(f'{k:14s} trait n={len(d):6d}', d.txt.head(3).tolist())
TX = {}

# ---------------------------------------------------------------- les rues (fichier des voies de la DGFiP)
c = duckdb.connect(); V = c.sql(f"select d0,cc,nat,lib from '{Z}voies.parquet' where tt='14' and tv='1' and an is null").df()
V['code'] = norm(V.d0+V.cc); V = V.dropna(subset=['code']); V['lib'] = V.lib.str.replace("'", ' ').str.replace(r'\s+', ' ', regex=True).str.strip()
g = {k: set(V.code[V.lib.isin(l)]) for k, l in {'l': ['DE LA LIBERTE', 'LIBERTE'], 'e': ['DE L EGALITE', 'EGALITE'], 'f': ['DE LA FRATERNITE', 'FRATERNITE']}.items()}; trait('o_devise', sorted(g['l'] & g['e'] & g['f']))
NAT = {'RUE': 'rue', 'PL': 'place', 'ALL': 'allée', 'CHE': 'chemin', 'CHEM': 'chemin', 'IMP': 'impasse', 'AV': 'avenue', 'SQ': 'square', 'RLE': 'ruelle', 'PAS': 'passage', 'BD': 'boulevard', 'SEN': 'sentier', 'RTE': 'route', 'QUAI': 'quai', 'CRS': 'cours', 'PROM': 'promenade', 'ESP': 'esplanade'}
JOIE = {'DU PETIT BONHEUR': 'du Petit Bonheur', 'DE LA BONNE HUMEUR': 'de la Bonne Humeur', 'DU BONHEUR': 'du Bonheur', 'DE LA JOIE': 'de la Joie', 'DES REVES': 'des Rêves', 'DU REVE': 'du Rêve', 'DES MERVEILLES': 'des Merveilles', 'DE LA GAIETE': 'de la Gaieté', 'DES BISOUS': 'des Bisous', 'DU BISOU': 'du Bisou', 'DU SOURIRE': 'du Sourire', 'DES CALINS': 'des Câlins', 'DE L AMITIE': 'de l’Amitié', 'DES AMOUREUX': 'des Amoureux', 'DES POETES': 'des Poètes', 'DU SOLEIL D OR': 'du Soleil d’Or', 'DE LA BELLE ETOILE': 'de la Belle Étoile', 'DE L ESPERANCE': 'de l’Espérance', 'DU SOLEIL LEVANT': 'du Soleil Levant', 'DU PARADIS': 'du Paradis'}
j = V[V.lib.isin(JOIE) & V.nat.isin(NAT)].copy(); j['r'] = j.lib.map({k: i for i, k in enumerate(JOIE)}); j = j.sort_values(['r', 'nat']).drop_duplicates('code'); trait('o_joie', j.code, 1.0, [f'{NAT[a]} {JOIE[b]}' for a, b in zip(j.nat, j.lib)])
el = pd.read_csv(R+'elus_cm.csv', sep=';', dtype=str, usecols=["Prénom de l'élu", 'Code sexe']).set_axis(['p', 's'], axis=1).dropna(); el['a'] = el.p.map(lambda x: asc(x.split('-')[0].split(' ')[0]).upper()); f_ = el.groupby('a').s.agg(lambda s: (s == 'F').mean()); nb = el.a.value_counts()
FEM = {a for a in f_.index if f_[a] >= .97 and nb[a] >= 8 and len(a) > 2} - {'ROSE', 'BLANCHE', 'VIOLETTE', 'OLIVE', 'MARINE', 'AURORE', 'CLAIRE', 'PRUNE', 'FRANCE', 'VICTOIRE', 'FLORE', 'IRIS', 'MARGUERITE', 'CAPUCINE', 'REINE', 'LUCE', 'ANGE', 'MARIE', 'AIMEE', 'BRUNE', 'PERLE', 'OCEANE', 'JADE', 'EGLANTINE', 'ESPERANCE', 'MAY', 'SAINTE', 'ALBA', 'BELLE', 'SYLVIE', 'FLEUR', 'MELISSE', 'HORTENSE', 'FANNY'} | {'JEANNE', 'SIMONE', 'LOUISE', 'ROSA', 'FLORA'}
STOP = {'DES', 'DU', 'DE', 'ET', 'LE', 'LA', 'LES', 'AUX', 'AU', 'EN', 'SUR', 'D', 'L', 'BASSE', 'HAUTE'}
def femme(l):
    w = l.split(); 
    while w and w[0] in ('DU', 'DE', 'LA', 'DOCTEUR', 'DR', 'MADAME', 'MME', 'MADEMOISELLE', 'MLLE', 'PROFESSEUR', 'REINE', 'SOEUR', 'D', 'COMTESSE', 'DUCHESSE'): w = w[1:]
    if l in ('GEORGE SAND', 'COLETTE', 'CAMILLE CLAUDEL', 'MARIE CURIE', 'MARGUERITE DURAS', 'MARGUERITE YOURCENAR', 'MARIE LAURENCIN', 'MARGUERITE DE NAVARRE', 'MARIE MARVINGT', 'MARIE DE FRANCE', 'MARIE NOEL', 'BLANCHE DE CASTILLE', 'ROSE VALLAND', 'DU DOCTEUR MARIE CURIE'): return True
    if len(w) < 2: return False
    if w[0] == 'JEANNE' and 'ARC' in w: return True
    if w[0] == 'ANNE' and w[1:2] == ['DE']: return True
    return w[0] in FEM and w[1] not in STOP and len(w) <= 5
u = pd.Series(V.lib.unique()); u = set(u[u.map(femme)]); W = V[V.lib.isin(u)].drop_duplicates(['code', 'lib']); print('libellés féminins', len(u), W.lib.value_counts().head(25).to_dict())
CEL = {'SIMONE VEIL': 'Simone Veil', 'ROSA PARKS': 'Rosa Parks', 'OLYMPE DE GOUGES': 'Olympe de Gouges', 'LOUISE MICHEL': 'Louise Michel', 'JOSEPHINE BAKER': 'Joséphine Baker', 'LUCIE AUBRAC': 'Lucie Aubrac', 'GEORGE SAND': 'George Sand', 'MARIE CURIE': 'Marie Curie', 'COLETTE': 'Colette', 'CAMILLE CLAUDEL': 'Camille Claudel', 'GISELE HALIMI': 'Gisèle Halimi', 'SIMONE DE BEAUVOIR': 'Simone de Beauvoir', 'SIMONE SIGNORET': 'Simone Signoret', 'EDITH PIAF': 'Édith Piaf', 'JEANNE D ARC': 'Jeanne d’Arc', 'HELENE BOUCHER': 'Hélène Boucher', 'MARYSE BASTIE': 'Maryse Bastié', 'GERMAINE TILLION': 'Germaine Tillion', 'MARGUERITE DURAS': 'Marguerite Duras', 'MARGUERITE YOURCENAR': 'Marguerite Yourcenar', 'FLORA TRISTAN': 'Flora Tristan', 'BERTHE MORISOT': 'Berthe Morisot', 'FRANCOISE DOLTO': 'Françoise Dolto', 'DANIELLE CASANOVA': 'Danielle Casanova', 'ELSA TRIOLET': 'Elsa Triolet', 'SUZANNE LENGLEN': 'Suzanne Lenglen', 'ADRIENNE BOLLAND': 'Adrienne Bolland', 'JACQUELINE AURIOL': 'Jacqueline Auriol', 'HUBERTINE AUCLERT': 'Hubertine Auclert', 'ANNE FRANK': 'Anne Frank', 'IRENE JOLIOT CURIE': 'Irène Joliot-Curie', 'NIKI DE SAINT PHALLE': 'Niki de Saint Phalle', 'SARAH BERNHARDT': 'Sarah Bernhardt', 'SONIA DELAUNAY': 'Sonia Delaunay', 'JOSEPHINE PENCALET': 'Joséphine Pencalet', 'ROSE VALLAND': 'Rose Valland', 'ROSA BONHEUR': 'Rosa Bonheur', 'ALICE GUY': 'Alice Guy', 'JEANNE BARRET': 'Jeanne Barret', 'WANGARI MAATHAI': 'Wangari Maathai', 'FRIDA KAHLO': 'Frida Kahlo', 'SOPHIE GERMAIN': 'Sophie Germain', 'EMILIE DU CHATELET': 'Émilie du Châtelet', 'MADELEINE BRES': 'Madeleine Brès', 'MARIE MARVINGT': 'Marie Marvingt', 'AGNES VARDA': 'Agnès Varda', 'BARBARA': 'Barbara'}
n = W.groupby('code').size(); num('o_ruesf', n[n >= 3]); rar = W[W.lib.isin(CEL)].copy(); rar['q'] = rar.lib.map(rar.lib.value_counts()); TX['o_ruesf'] = rar.sort_values('q').groupby('code').lib.agg(lambda s: ', '.join(CEL[x] for x in list(s)[:3]))

# ---------------------------------------------------------------- l'eau, la pierre (BD TOPO de l'IGN)
def ign(f): d = pd.read_csv(Z+f, dtype=str); d['code'] = norm(d.insee_commune); return d.dropna(subset=['code'])
h, o = ign('hydro.csv'), ign('oro.csv')
def beau(s): s = re.sub(r'\s+', ' ', str(s)).strip(); return s[:1].upper()+s[1:]
def nature(k, d, deux=False):
    d = d.assign(nom=d.toponyme.fillna('').map(lambda s: beau(s) if s else '')); n = d.groupby('code').size(); d = d[d.nom.str.len().between(4, 48)]; d['imp'] = pd.to_numeric(d.importance, errors='coerce').fillna(6); t = d.sort_values(['imp', 'nom']).drop_duplicates('code').set_index('code').nom
    trait(k, n.index, n.values.astype(float), t.reindex(n.index).fillna('').values)
n = h[h.nature == 'Lavoir'].groupby('code').size(); num('o_lavoirs', n[n >= 3]); n = h[h.nature == 'Fontaine'].groupby('code').size(); num('o_fontaines', n[n >= 6])
nature('o_cascade', h[h.nature == 'Cascade']); nature('o_resurg', h[h.nature == 'Résurgence']); nature('o_grotte', o[o.nature == 'Grotte']); nature('o_gouffre', o[o.nature == 'Gouffre']); nature('o_volcan', o[o.nature == 'Volcan']); nature('o_gorge', o[o.nature == 'Gorge']); nature('o_dune', o[o.nature == 'Dune']); nature('o_plage', o[o.nature == 'Plage'])

# ---------------------------------------------------------------- les lignes invisibles, et le bout du pays
G = gpd.read_file(R+'communes-100m.geojson'); cg = [x for x in G.columns if x.lower() in ('code', 'codgeo', 'code_insee')][0]; G['code'] = norm(G[cg].astype(str)); G = G.dropna(subset=['code']).to_crs(4326); G['geometry'] = G.geometry.make_valid(); H = G[~G.code.str.startswith('97')]
for k, l in {'o_45': LineString([(x/50, 45.0) for x in range(-300, 520)]), 'o_greenwich': LineString([(0, 41), (0, 52)]), 'o_meridienne': LineString([(2.337229, 41), (2.337229, 52)])}.items(): z = H[H.intersects(l)]; q = z.geometry.intersection(l).length; trait(k, sorted(set(z.code[(q > .002) & (z.bounds.miny < 44.998 if k == 'o_45' else z.bounds.minx < l.coords[0][0]-.002)])))   # la ligne traverse, elle ne fait pas que frôler
b = H[~H.code.str.startswith('2')| ~H.code.str[:2].isin(['2A', '2B'])]; b = b.set_index('code').geometry.bounds; trait('o_extreme', [b.maxy.idxmax(), b.miny.idxmin(), b.maxx.idxmax(), b.minx.idxmin()], 1.0, ['la plus au nord', 'la plus au sud', 'la plus à l’est', 'la plus à l’ouest'])

# ---------------------------------------------------------------- pierres du ciel (Meteoritical Society, via la Nasa)
r = pd.read_parquet(R+'communes2026.parquet').set_index('code_insee'); r['n'] = r.nom_standard.map(asc); art = lambda s: re.sub(r'^(le|la|les|l)(?=[a-z]{4})', '', s); r['m'] = r.n.map(art); M = []
for f in json.load(open(Z+'meteorites.json'))['features']:
    p, g_ = f['properties'], f['geometry']
    if not g_ or p['fall'] != 'Fell' or not p['year']: continue
    x, y = g_['coordinates']; k = asc(re.sub(r'\bSte\b\.?', 'Sainte', re.sub(r'\bSt\b\.?', 'Saint', re.sub(r'\(.*?\)', '', p['name']))).replace('Alais', 'Alès')); q = r[r.m == art(k)]; q = q.assign(km=np.hypot((q.longitude_centre-x)*75, (q.latitude_centre-y)*111)).sort_values('km')
    if len(q) and q.km.iloc[0] < 12: M.append((q.index[0], int(p['year'][:4])))
M += [('76642', 2023), ('45329', 1857), ('31555', 1812), ('86294', 1831)]; M = pd.DataFrame(M).drop_duplicates(0); print('météorites', [(ref.nom.get(a), b_) for a, b_ in M.values]); trait('o_meteorite', M[0], M[1].values.astype(float))

# ---------------------------------------------------------------- la nuit retrouvée (Cerema, images satellite)
s = sqlite3.connect(Z+'nuit.gpkg'); mois = lambda a: [f'{y}-{m:02d}' for y in a for m in range(1, 13)]; A, B = mois((2014, 2015, 2016)), mois((2023, 2024, 2025)); q = pd.read_sql('select code_insee,d_extinct,d_abandon,'+','.join(f'"{x}"' for x in A+B)+' from vecteur_extinction_communes', s); q['code'] = norm(q.code_insee); q = q.dropna(subset=['code']).drop_duplicates('code').set_index('code')
a, b_ = q[A].median(axis=1), q[B].median(axis=1); v = (1-b_/a)*100; num('o_nuit', v[(a >= 2) & (v >= 15) & (v <= 97) & q.d_extinct.notna() & q.d_abandon.isna()])

# ---------------------------------------------------------------- à table : appellations d'origine (Inao)
q = pd.read_csv(Z+'ao.csv', sep=';', encoding='latin1', dtype=str); q['code'] = norm(q.CI); q['p'] = q['Aire géographique'].str.split(r' ou |, ', regex=True).str[0].str.strip(); q = q.dropna(subset=['code', 'p']); q = q[~q.p.str.contains(r'^(?:Eau-de-vie|Marc|Fine|Crème|Lait)\b')].drop_duplicates(['code', 'p']); q['f'] = q.p.map(q.p.value_counts()); n = q.groupby('code').size(); num('o_ao', n[n >= 3]); TX['o_ao'] = q[q.p.str.len() < 30].sort_values('f').groupby('code').p.agg(lambda s: ', '.join(list(s)[:3]))

# ---------------------------------------------------------------- cloches, orgues, machines (base Palissy) et monuments rares (base Mérimée)
P = c.sql(f"select lower(Denomination) d,Annee_de_creation an,Siecle_de_creation sc,COG_Insee cog,Reference ref_ from read_csv('{Z}palissy.csv',delim='|',all_varchar=true,ignore_errors=true) where lower(Date_et_typologie_de_la_protection) like '%class%' or lower(Date_et_typologie_de_la_protection) like '%inscrit%'").df(); P['code'] = norm(P.cog.fillna('')); P = P.dropna(subset=['code']); P['y'] = pd.to_numeric(P.an.fillna('').str.extract(r'\b(1[0-9]{3})\b')[0], errors='coerce')
q = P[P.d == 'cloche'].dropna(subset=['y']).sort_values('y').drop_duplicates('code'); q = q[q.y.between(1100, 1650)]; num('o_cloche', (2026-q.set_index('code').y))
ROM = {12: 'XII', 13: 'XIII', 14: 'XIV', 15: 'XV', 16: 'XVI', 17: 'XVII', 18: 'XVIII', 19: 'XIX', 20: 'XX'}
q = P[P.d.str.contains('orgue')].copy(); q['s'] = pd.to_numeric(q.sc.fillna('').str.extract(r'(1[2-9]|20)e siècle')[0], errors='coerce'); q['k_'] = q.y.fillna(q.s*100-1); q = q.sort_values('k_').drop_duplicates('code'); q = q[q.k_.notna() & (q.k_ < 1900)]; trait('o_orgue', q.code, 1.0, ['de %d' % y if y == y else 'du %se siècle' % ROM[int(s_)] for y, s_ in zip(q.y, q.s)])
MA = [(r'horloge astronomique', 'une horloge astronomique'), (r'^locomotive à vapeur', 'une locomotive à vapeur'), (r'^locomotive', 'une locomotive'), (r'^manège|carrousel', 'un manège'), (r'^bateau de pêche', 'un bateau de pêche'), (r'^bateau', 'un bateau'), (r'^carillon', 'un carillon'), (r'^automobile', 'une automobile'), (r'^avion|^planeur|^hélicoptère', 'un avion'), (r'^autorail|^tramway', 'un autorail')]
L = [(c_, i, t) for i, (m, t) in enumerate(MA) for c_ in P.code[P.d.fillna('').str.contains(m)].unique()]; q = pd.DataFrame(L).sort_values(1).drop_duplicates(0); trait('o_machine', q[0], 1.0, q[2].values)
m = pd.read_csv(R+'merimee.csv', sep='|', dtype=str, on_bad_lines='skip'); m['code'] = norm(m.COG_Insee_lors_de_la_protection.fillna('').str[:5]); m = m.dropna(subset=['code']); m['d'] = m.Denomination_de_l_edifice.fillna('').str.lower(); q = m[m.d.str.contains(r'dolmen|menhir|allée couverte|cromlech')]; n = q.groupby('code').size(); t = q.assign(t=q.d.str.extract(r'(dolmen|menhir|allée couverte|cromlech)')[0]).groupby('code').t.agg(lambda s: s.mode()[0]); trait('o_megalithe', n.index, n.values.astype(float), t.reindex(n.index).values)
MR = [('téléphérique', 'un téléphérique'), ('manège', 'un manège'), ('glacière', 'une glacière'), ('kiosque', 'un kiosque'), ('piscine', 'une piscine'), ('observatoire', 'un observatoire'), ('cinéma', 'un cinéma'), ('phare', 'un phare'), ('gare', 'une gare'), ('lavoir', 'un lavoir'), ('pigeonnier', 'un pigeonnier'), ('théâtre', 'un théâtre'), ('halle', 'une halle'), ('moulin', 'un moulin'), ('four', 'un four')]
L = [(c_, i, t) for i, (w, t) in enumerate(MR) for c_ in m.code[m.d.str.contains(r'(?:^|;|\s)'+w+r'(?:$|;| à (?:vent|eau|pain|céréales)| banal)')].unique()]; q = pd.DataFrame(L).sort_values(1).drop_duplicates(0); trait('o_mhrare', q[0], 1.0, q[2].values)

# ---------------------------------------------------------------- les noms
nm = ref.nom; k = nm.map(asc); trait('o_palindrome', k.index[[len(x) > 2 and x == x[::-1] for x in k]]); trait('o_voyelles', k.index[[set('aeiouy') <= set(x) and len(x) <= 16 for x in k]]); q = k.str.len(); trait('o_court', q.index[q <= 3], q[q <= 3].values.astype(float)); n = nm.map(nm.value_counts())-1; trait('o_cousines', n.index[n >= 3], n[n >= 3].values.astype(float))

# ---------------------------------------------------------------- un nom qui voyage : Mars, astéroïdes, époques de la Terre, préhistoire, minéraux, étoffes, fromages, animaux
ast = lambda s: re.sub(r'^\(\d+\) ', '', s)
NV = {}
def nom(k, code, t): NV.setdefault(code, []).append((k, t))
def ville(n_, dep=None):
    x = ref.index[ref.nom == n_]; x = [y for y in x if dep is None or y.startswith(dep)]; assert len(x) == 1, (n_, x); return x[0]
for n_, dp in (('Pau', '64'), ('Bazas', '33'), ('Bordeaux', '33'), ('Albi', '81'), ('Apt', '84'), ('Blois', '41'), ('Charlieu', '42'), ('Cluny', '71'), ('Ham', '80'), ('Cilaos', '974')): nom(0, ville(n_, dp), 'un cratère de la planète Mars')
EP = {'Apt': 'l’Aptien', 'Autun': 'l’Autunien', 'Barrême': 'le Barrémien', 'Bayeux': 'le Bajocien', 'Berrias-et-Casteljau': 'le Berriasien', 'Bordeaux': 'le Burdigalien', 'Cognac': 'le Coniacien', 'Givet': 'le Givétien', 'Hettange-Grande': 'l’Hettangien', 'Le Mans': 'le Cénomanien', 'Ludes': 'le Ludien', 'Saint-Étienne|42': 'le Stéphanien', 'Saintes': 'le Santonien', 'Semur-en-Auxois': 'le Sinémurien', 'Thouars': 'le Toarcien', 'Tours|37': 'le Turonien', 'Étampes': 'le Stampien', 'Sannois': 'le Sannoisien', 'Cuise-la-Motte': 'le Cuisien', 'Épernay': 'le Sparnacien', 'Auvers-sur-Oise': 'l’Auversien', 'Marines': 'le Marinésien', 'Roquefort-la-Bédoule': 'le Bédoulien', 'Gargas|84': 'le Gargasien', 'Clansayes': 'le Clansayésien', 'Paris': 'le Lutétien'}
for n_, t in EP.items(): nom(1, ville(*n_.split('|')), f'une époque de l’histoire de la Terre ({t})')
PR = {'Aurignac': 'l’Aurignacien', 'Sauveterre-la-Lémance': 'le Sauveterrien', 'Châteauneuf-les-Martigues': 'le Castelnovien', 'Châtelperron': 'le Châtelperronien', 'Véraza': 'la culture de Véraza', 'Montbolo': 'la culture de Montbolo', 'Tursac': 'le Magdalénien, d’après l’abri de la Madeleine', 'Solutré-Pouilly': 'le Solutréen', 'Amiens': 'l’Acheuléen, d’après son quartier de Saint-Acheul', 'Bayac': 'le Gravettien, d’après le site de la Gravette', 'Le Mas-d’Azil': 'l’Azilien', 'Abbeville': 'l’Abbevillien', 'Chassey-le-Camp': 'le Chasséen', 'Fère-en-Tardenois': 'le Tardenoisien', 'Peyzac-le-Moustier': 'le Moustérien, d’après le site du Moustier', 'Belloy-sur-Somme': 'le Belloisien'}
for n_, t in PR.items(): 
    x = ref.index[ref.nom.str.replace("'", '’') == n_]
    if len(x) == 1: nom(1, x[0], f'une époque de la Préhistoire ({t.split(",")[0]})')
    else: print('??', n_, list(x))
nom(1, ville('Tautavel'), 'un de nos très lointains cousins (l’homme de Tautavel)'); x = ref.index[ref.nom.str.startswith('Les Eyzies')]; nom(1, x[0], 'notre ancêtre le plus célèbre (l’homme de Cro-Magnon)') if len(x) else None
E_ = json.load(open(Z+'w_eponymes.json'))
for a_, t in sorted({(x['c'], ast(x['oLabel'])) for x in E_ if x['tLabel'] == 'astéroïde'}): 
    a_ = un(a_)
    if a_: nom(2, a_, f'un astéroïde ({t})')
for n_, t in {'Autun': 'l’autunite', 'Compreignac': 'la compreignacite', 'Duranus': 'la duranusite', 'Gavarnie-Gèdre': 'la gédrite', 'Le Pradet': 'la pradetite', 'Meymac': 'la meymacite', 'Montmorillon': 'la montmorillonite', 'Oms': 'l’omsite', 'Plombières-les-Bains': 'la plombiérite', 'Romanèche-Thorins': 'la romanéchite', 'Trébeurden': 'la trébeurdenite'}.items(): nom(3, ville(n_), f'un minéral ({t})')
nom(3, ville('Les Baux-de-Provence'), 'une roche connue du monde entier (la bauxite)'); nom(3, ville('Tulle'), 'une étoffe de fête (le tulle)'); nom(3, ville('Nîmes'), 'l’étoffe des jeans (le denim, « de Nîmes »)')
for n_, t in {'Calais': 'une ville des États-Unis (Calais, dans le Maine)', 'Montpellier': 'une capitale d’État américaine (Montpelier, dans le Vermont)', 'Saint-Cloud': 'une ville des États-Unis (Saint Cloud, dans le Minnesota)', 'Fère-Champenoise': 'un village de Russie (Ferchampenouaz)', 'Arcis-sur-Aube': 'une ville d’Ukraine (Artsyz)', 'Fleurbaix': 'un quartier de Perth, en Australie', 'Menton': 'un quartier de Melbourne, en Australie (Mentone)'}.items(): nom(4, ville(n_), t)
for n_, t in {'Ambert': 'la fourme d’Ambert', 'Banon': 'le banon', 'Beaufort|73': 'le beaufort', 'Chaource': 'le chaource', 'Laguiole': 'le laguiole', 'Le Rove': 'la brousse du Rove', 'Maroilles': 'le maroilles', 'Montbrison|42': 'la fourme de Montbrison', 'Morbier': 'le morbier', 'Munster|68': 'le munster', 'Pouligny-Saint-Pierre': 'le pouligny-saint-pierre', 'Roquefort-sur-Soulzon': 'le roquefort', 'Sainte-Maure-de-Touraine': 'le sainte-maure-de-touraine', 'Sassenage': 'le bleu du Vercors-Sassenage', 'Selles-sur-Cher': 'le selles-sur-cher', 'Valençay': 'le valençay', 'Camembert': 'le camembert', 'Livarot-Pays-d\'Auge': 'le livarot', 'Pont-l\'Évêque|14': 'le pont-l’évêque', 'Époisses': 'l’époisses', 'Langres': 'le langres', 'Meaux': 'le brie de Meaux', 'Melun': 'le brie de Melun', 'Neufchâtel-en-Bray': 'le neufchâtel', 'Saint-Nectaire': 'le saint-nectaire', 'Salers': 'le salers', 'Abondance': 'l’abondance', 'Rocamadour': 'le rocamadour', 'Saint-Marcellin|38': 'le saint-marcellin'}.items():
    x = n_.split('|'); y = [z_ for z_ in ref.index[ref.nom == x[0]] if len(x) == 1 or z_.startswith(x[1])]
    if len(y) == 1: nom(5, y[0], f'un fromage que tout le monde connaît ({t})')
    else: print('??', n_, y)
for n_, t in {'Marans': 'la poule de Marans', 'Challans': 'la poule de Challans', 'La Flèche': 'la poule de La Flèche', 'Pavilly': 'la poule de Pavilly', 'Bourbourg': 'le canard de Bourbourg', 'Barbezieux-Saint-Hilaire': 'la poule de Barbezieux', 'Rambouillet': 'le mérinos de Rambouillet', 'Toulouse': 'l’oie de Toulouse', 'Bordeaux': 'le dogue de Bordeaux', 'Craon|53': 'le porc craonnais', 'Carhaix-Plouguer': 'la vache pie rouge de Carhaix', 'Tarascon-sur-Ariège': 'la brebis tarasconnaise'}.items(): nom(6, ville(*n_.split('|')), f'une race de la ferme ({t})')
L = [(k_, min(p_[0] for p_ in v_), ' et à '.join(x[1] for x in sorted(v_)[:2]) if len(v_) < 3 else ', à '.join(x[1] for x in sorted(v_)[:2])+' et à '+sorted(v_)[2][1]) for k_, v_ in NV.items()]; q = pd.DataFrame(L, columns=['c', 'r', 't']); print(q[q.c.isin(['84003', '33063', '45155', '45234'])].values.tolist()); trait('o_nom', q.c, 1.0, q.t.values)

# ---------------------------------------------------------------- les rivières qui coulent aussi sur Mars (nomenclature de l'Union astronomique internationale)
rv = gpd.read_file(Z+'rivieres.geojson').to_crs(2154); rv['geometry'] = rv.geometry.buffer(120); j = gpd.sjoin(H[['code', 'geometry']].to_crs(2154), rv[['riv', 'mars', 'geometry']], predicate='intersects'); PR_ = ['La Loire', 'La Meuse', 'La Marne', 'L’Oise', 'L’Allier', 'Le Lot', 'Le Doubs', 'La Somme', 'Le Var', 'La Sambre']; j['r'] = j.riv.map(PR_.index); j = j.sort_values('r').drop_duplicates('code'); print(j.riv.value_counts().to_dict()); trait('o_mars', j.code, 1.0, (j.riv+'|'+j.mars).values)

# ---------------------------------------------------------------- peinte par les maîtres, filmée par le cinéma (Wikidata)
PE = 'Claude Monet|Alfred Sisley|Camille Pissarro|Eugène Boudin|Camille Corot|Maurice Utrillo|Vincent van Gogh|Albert Marquet|Paul Gauguin|Paul Signac|Félix Vallotton|Auguste Renoir|Paul Cézanne|Georges Seurat|Gustave Caillebotte|Gustave Courbet|Henri Matisse|Pierre Bonnard|Joseph Vernet|Johan Barthold Jongkind|Robert Delaunay|Odilon Redon|Hubert Robert|Théodore Rousseau|André Derain|Armand Guillaumin|Frédéric Bazille|Édouard Manet|Maximilien Luce|Albert Lebourg|Édouard Vuillard|Henri-Edmond Cross|Raoul Dufy|Maurice de Vlaminck|Berthe Morisot|William Turner|Richard Parkes Bonington|Charles-François Daubigny|Jean-François Millet|Maurice Denis|Paul Sérusier|Chaïm Soutine|Suzanne Valadon|Georges Braque|Émile Bernard|Albert Gleizes|Jules Dupré|Théo Van Rysselberghe|Félix Ziem|Henri Martin|Maxime Maufra|Henry Moret|Ferdinand du Puigaudeau|Charles Cottet|Stanislas Lépine|Pablo Picasso|James Abbott McNeill Whistler|John Singer Sargent|Edvard Munch|Eugène Isabey|Eugène Delacroix|Edgar Degas|Juan Gris|Joan Miró|Marc Chagall|Oskar Kokoschka|Gustave Doré'.split('|')
q = pd.DataFrame(json.load(open(Z+'w_tableaux.json'))).drop_duplicates(['c', 'o']); q = q[q.aLabel.isin(PE) & ~q.oLabel.str.contains(r'bataille|battle|siège|siege|guerre|ruin|prise de|incendi|bombard|mort|death|tomb', case=False)]; q['code'] = q.c.map(un); q = q.dropna(subset=['code']); q['r'] = q.aLabel.map(PE.index); a = q.groupby(['code', 'aLabel']).agg(n=('o', 'size'), r=('r', 'min')).reset_index().sort_values(['code', 'n', 'r'], ascending=[True, False, True])
def et(l): l = list(l); return l[0] if len(l) == 1 else ', '.join(l[:-1])+' et '+l[-1]
trait('o_peinte', (g_ := a.groupby('code')).size().index, g_.n.sum().values.astype(float), g_.aLabel.agg(lambda s: et(list(s)[:3]) if len(s) < 4 else ', '.join(list(s)[:3])+' et d’autres').values)
q = pd.DataFrame(json.load(open(Z+'w_films.json'))).drop_duplicates(['c', 'o']); q['n'] = q.n.astype(int); q = q[(q.n >= 6) & ~q.oLabel.str.match(r'^Q\d+$') & ~q.oLabel.str.contains('meurtre|sexe|porno|mort', case=False)]; q['code'] = q.c.map(un); q = q.dropna(subset=['code']).sort_values('n', ascending=False); g_ = q.groupby('code'); trait('o_film', g_.size().index, g_.size().values.astype(float), g_.oLabel.agg(lambda s: et([f'« {x} »' for x in list(s)[:2]])).values)

# ---------------------------------------------------------------- comment s'appellent les habitants (Habitants.fr)
q = pd.read_csv(Z+'gentiles_hab.csv', dtype=str); q['code'] = q.code_insee.map(lambda x: x if x in codes else None); q = q.dropna(subset=['code', 'gentile']).drop_duplicates('code').set_index('code').gentile.str.strip(); ok = q[q.str.match(r"^[A-ZÀ-Ý][\w’'\- ]+(?:, [A-ZÀ-Ý][\w’'\- ]+)?$")]; ok.rename('gent').rename_axis('code').reset_index().to_parquet(O+'gentiles.parquet'); print('gentilés', ok.size, ok.reindex(['45324', '45193', '45234', '45034', '76351']).to_dict())

N0 = pd.read_parquet(O+'num.parquet'); N0 = N0[~N0.k.str.startswith('o_')]; pd.concat([N0]+[pd.DataFrame({'code': v.index, 'v': v.values, 'bas': v.values, 'k': k_}) for k_, v in NUM.items()]).to_parquet(O+'num.parquet')
T0 = pd.read_parquet(O+'traits.parquet'); T0 = T0[~T0.k.str.startswith('o_')]; pd.concat([T0]+[pd.DataFrame({'code': d.index, 'v': d.v.values, 'txt': d.txt.values, 'k': k_}) for k_, d in TR.items()]).to_parquet(O+'traits.parquet')
X0 = pd.read_parquet(O+'textes.parquet'); X0 = X0[~X0.k.str.startswith('o_')]; pd.concat([X0]+[pd.DataFrame({'code': t.index, 't': t.values, 'k': k_}) for k_, t in TX.items()]).to_parquet(O+'textes.parquet')
print('communes avec au moins une trouvaille', len(set().union(*[set(v.index) for v in NUM.values()], *[set(d.index) for d in TR.values()])))
