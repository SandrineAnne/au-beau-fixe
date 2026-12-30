"""Étape 2 — Le moteur de fiertés.

Pour chaque commune et chaque indicateur : quel est le plus grand territoire à l'échelle duquel elle se distingue ?
Règles, identiques pour toutes :
  5  rayonne dans tout le pays      10 premières de France, 3 premières parmi les communes de même taille, ou distinction portée par 60 communes au plus
  4  rayonne dans sa région         podium régional, 1 % de tête à taille comparable, ou distinction portée par 600 communes au plus
  3  rayonne dans son département   podium départemental, 4 % de tête à taille comparable, ou distinction portée par 2 500 communes au plus
  2  rayonne autour d'elle          1re de l'intercommunalité, 5 % de tête du département, 10 % à taille comparable, ou 8 000 communes au plus
  1  signal discret mais solide     quart de tête à taille comparable, 15 % de tête du département, ou distinction plus répandue
Garde-fou : la borne basse à 95 % de la valeur doit rester dans le quart de tête du groupe (niveaux 3 à 5) ou au-dessus de sa médiane (niveaux 1 et 2).
"""
from chemins import BRUT, DONNEES
import json, re, numpy as np, pandas as pd
from config import I, S, THEMES, DEP_DE, REG_DE, TAILLES, PLAFOND
O = DONNEES
ref = pd.read_parquet(O+'ref.parquet').set_index('code'); num = pd.read_parquet(O+'num.parquet'); tra = pd.read_parquet(O+'traits.parquet')
txt = pd.read_parquet(O+'textes.parquet').set_index(['k', 'code']).t; rar = pd.read_parquet(O+'raretes.parquet'); lib = json.load(open(O+'raretes.json'))
ref['taille'] = ref.taille.astype(int); ref['T'] = ref.dep_code+'|'+ref.taille.astype(str)
grp = {'F': pd.Series('FR', ref.index), 'S': ref.taille.astype(str), 'R': ref.reg_code, 'D': ref.dep_code, 'E': ref.epci_code, 'T': ref['T']}
MIN = {'F': 300, 'S': 80, 'R': 120, 'D': 30, 'E': 8, 'T': 12}
mono = ref.groupby('reg_code').dep_code.nunique(); mono = set(mono[mono == 1].index)   # régions d'un seul département : on dit la région

def niveau_num(sc, r, n):
    f = r/n
    if sc == 'F': return 5 if r <= 10 else 4 if f <= .005 else 3 if f <= .03 else 2 if f <= .08 else 0
    if sc == 'S': return 5 if r <= 3 and n >= 300 else 4 if f <= .01 else 3 if f <= .04 else 2 if f <= .10 else 1 if f <= .25 else 0
    if sc == 'R': return 4 if r <= 3 else 3 if f <= .02 else 2 if f <= .06 else 0
    if sc == 'D': return 3 if r <= 3 else 2 if f <= .05 else 1 if f <= .15 else 0
    if sc == 'E': return 2 if r == 1 else 1 if r <= 2 else 0
    if sc == 'T': return 2 if r == 1 else 1 if r <= 3 else 0
def niveau_trait(n): return 5 if n <= 60 else 4 if n <= 600 else 3 if n <= 2500 else 2 if n <= 8000 else 1

L = []
quart = {}                                                     # quart de tête du département, pour les croisements
for k, d in num.groupby('k'):
    if k not in I: continue
    d = d.set_index('code'); por = I[k][2]; best = {}
    dep = ref.dep_code.reindex(d.index); quart[k] = set(d.index[d.v.groupby(dep).rank(pct=True, ascending=True) >= .75])
    for sc in por:
        g = grp[sc].reindex(d.index); G = d.v.groupby(g)
        n = G.transform('size'); r = G.rank(ascending=False, method='max')      # à égalité, on retient le rang le moins flatteur
        q75, q50 = G.transform(lambda s: s.quantile(.75)), G.transform('median')
        for code, v, b, ni, ri, q7, q5 in zip(d.index, d.v, d.bas, n, r, q75, q50):
            if ni < MIN[sc]: continue
            if sc == 'R' and ref.at[code, 'reg_code'] in mono: continue
            lv = niveau_num(sc, ri, ni)
            if lv >= 3 and b < q7: lv = 2
            if lv in (1, 2) and b < q5: lv = 0
            if lv:
                key = (lv, -ri/ni*(1 if sc != 'E' else 1.5)); 
                if code not in best or key > best[code][0]: best[code] = (key, sc, int(ri), int(ni), lv, v)
    L += [(c, k, sc, r, n, lv, v, '') for c, (_, sc, r, n, lv, v) in best.items()]

# ---- filet : aucune commune sans fierté. On prend alors sa meilleure position à taille comparable, dans les 45 % de tête.
def filet(vus):
    R = {}
    for k, d in num[num.k.isin([x for x in I if 'S' in I[x][2]])].groupby('k'):
        d = d.set_index('code').v; g = ref.taille.reindex(d.index); G = d.groupby(g); n = G.transform('size'); r = G.rank(ascending=False, method='max')
        for c in d.index:
            if c in vus or n[c] < 80 or r[c]/n[c] > .45: continue
            x = r[c]/n[c] - .02*I[k][1]
            if c not in R or x < R[c][0]: R[c] = (x, k, int(r[c]), int(n[c]), d[c])
    return [(c, k, 'S', r, n, 1, v, '') for c, (_, k, r, n, v) in R.items()]
# ---- distinctions
def titre(s):
    s = str(s).strip().strip('.'); 
    if s.isupper() or s.upper() == s: s = ' '.join(w.capitalize() if len(w) > 3 or i == 0 else w.lower() for i, w in enumerate(s.split()))
    return s if len(s) <= 90 else s[:88].rsplit(' ', 1)[0]+'…'
def zone(s):
    s = re.sub(r'\s*\[.*?\]|\(.*?\)', '', str(s)).strip(); return re.sub(r"\b(De|Du|Des|La|Le|Les|Et|En|D'|L')\b", lambda m: m.group(0).lower(), s[:1].upper()+s[1:])
T = {k: d.set_index('code') for k, d in tra.groupby('k')}
N = lambda k: set(num[num.k == k].code)
croise = {
    'x_elan': N('f_evol') & N('g_emplois') & N('f_naissup'),
    'x_transition': quart['d_solaire'] & quart['d_irve'] & quart['d_sobre'],
    'x_egalite': quart['b_salaires'] & quart['b_femmes'] & quart['b_sportives'],
    'x_lien': quart['a_assos'] & quart['a_lic'] & quart['a_vote'],
}
cl = num[num.k == 'c_lieux'].set_index('code').v; croise['x_culture'] = {c for c in cl[cl >= 3].index if ref.at[c, 'pop'] < 2000} & N('c_festivals')
for k, s_ in croise.items(): T[k] = pd.DataFrame({'v': 1.0, 'txt': ''}, index=sorted(s_))
zero = ['55039', '55050', '55139', '55189', '55239', '55307']; T['h_village'] = pd.DataFrame({'v': 1.0, 'txt': ''}, index=[c for c in zero if c in ref.index])
for k, d in T.items():
    if k not in I: continue
    n = len(d); lv = min(niveau_trait(n), PLAFOND.get(k, 5))
    for c, v, t in zip(d.index, d.v, d.txt):
        t = str(t or ''); t = t if k.startswith('o_') else zone(t) if k in ('e_pnr', 'e_pn', 'e_geoparc', 'e_biosphere', 'h_unesco') else titre(t) if t and k not in ('h_compagnon', 'h_juste', 'h_nobel', 'h_pantheon') else t
        L.append((c, k, '*', 0, n, lv, float(v), t))
# ---- raretés
tn = pd.Series([lib[j] for j in rar.type]); 
for c, r, j, p in zip(rar.code, rar.rang, rar.type, rar.part):
    if r == 0:
        t = lib[j]; aut = rar[(rar.code == c) & (rar.rang == 1)] if False else None
        L.append((c, 'f_rare', '*', 0, int(round(p*(ref.taille == ref.at[c, 'taille']).sum())), 4 if p <= .005 else 3 if p <= .02 else 2 if p <= .08 else 1, p*100, t[:1].upper()+t[1:]))
fx = filet({x[0] for x in L}); print('filet', len(fx)); L += fx
num_el = num[num.k == 'a_elus'].set_index('code').v; vus = {x[0] for x in L}; reste = [c for c in ref.index if c not in vus]
L += [(c, 'a_elus', '-', 0, 0, 1, float(num_el[c]), '') for c in reste if c in num_el]          # un fait vrai et beau, sans position revendiquée
vus = {x[0] for x in L}; reste = [c for c in ref.index if c not in vus]; print('reste', [(c, ref.nom[c]) for c in reste])
L += [(c, 'e_espace', '-', 0, 0, 1, float(ref.superficie_hectare[c]/ref['pop'][c]), '') for c in reste]
df = pd.DataFrame(L, columns=['code', 'k', 'sc', 'r', 'n', 'lv', 'v', 't'])
for k in ('c_festivals', 'b_college', 'd_fondsvert', 'o_ruesf', 'o_ao'):
    m = df.k == k; df.loc[m, 't'] = [txt.get((k, c), '') if k.startswith('o_') else titre(txt.get((k, c), '')) for c in df.code[m]]
df.loc[df.k == 'b_college', 't'] = df.t[df.k == 'b_college'].str.replace(r'^(college|collège)\s*', '', regex=True, case=False).map(lambda s: 'collège '+' '.join(w[:1].upper()+w[1:] for w in s.split()))
df['w'] = df.k.map(lambda k: I[k][1]); df['th'] = df.k.map(lambda k: I[k][0])
f = np.where(df.n == 0, 1, np.where(df.sc == '*', df.n/len(ref), np.maximum(df.r, 1)/df.n)); df['force'] = -np.log10(np.clip(f, 1e-5, 1))
df['score'] = df.lv*10 + df.w*7 + df.force*2.2
from proprete import propre
df['t'] = [propre(k, t) for k, t in zip(df.k, df.t.fillna(''))]
print('fiertés', len(df), '| communes couvertes', df.code.nunique(), '/', len(ref)); print(df.groupby('code').lv.max().value_counts(normalize=True).sort_index().round(3).to_dict())
print('par commune', df.groupby('code').size().describe().round(1).to_dict())
manque = sorted(set(ref.index)-set(df.code)); print('sans fierté :', len(manque), [(ref.nom[c], int(ref['pop'][c])) for c in manque[:25]])

# ---- la fierté mise en avant : la plus haute, en variant les talents au sein d'une même intercommunalité
pen = {k: 0.0 for k in I}
par = {c: d for c, d in df.sort_values('score', ascending=False).groupby('code', sort=False)}
ordre = sorted(par, key=lambda c: -par[c].score.iloc[0])
for tour in range(6):
    deja, choix = {}, {}
    for c in ordre:
        d = par[c]; e = ref.epci_code[c]; best, bk = -1e9, None
        for k, s in zip(d.k.values, d.score.values):
            x = s - pen[k] - 5.0*deja.get((e, k), 0)
            if x > best: best, bk = x, k
        choix[c] = bk; deja[(e, bk)] = deja.get((e, bk), 0)+1
    nb = pd.Series(choix).value_counts(); cible = len(choix)/60
    for k in pen:
        pen[k] = min(9, pen[k]+1.6*np.log(nb.get(k, 0)/cible)) if nb.get(k, 0) > cible else max(-1.5, pen[k]-.4)
    for k in ('d_fibre', 'd_adresses', 'e_eaupot', 'e_agri', 'e_espace', 'f_habite'): pen[k] = max(pen[k], 6)   # jamais à la une s'il y a mieux
df['une'] = [choix[c] == k for c, k in zip(df.code, df.k)]
u = df[df.une]; print('à la une :', u.k.value_counts().head(75).to_dict()); print('thèmes :', u.th.value_counts().to_dict()); print('niveaux à la une :', u.lv.value_counts(normalize=True).sort_index().round(3).to_dict())
df.to_parquet(O+'fiertes.parquet')
