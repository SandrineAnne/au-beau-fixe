"""Étape 1 bis — Quatre indicateurs de plus : classes à taille humaine, écoles qui grandissent, doyennes des associations, entreprises cinquantenaires.

Une association est citée selon le seul domaine qu'elle a déclaré (culture, sport, loisirs, éducation, entraide, environnement, pompiers).
Aucun nom n'est écarté pour un mot qui touche aux personnes. Seules les listes électorales le sont, quelles qu'elles soient."""
from chemins import BRUT, DONNEES
import re, json, unicodedata, duckdb, numpy as np, pandas as pd
from wordfreq import top_n_list, zipf_frequency
R = BRUT; O = DONNEES; con = duckdb.connect()
ref = pd.read_parquet(O+'ref.parquet').set_index('code'); codes = set(ref.index); deleg = {d['code']: d['chefLieu'] for d in json.load(open(R+'deleg.json')) if d.get('chefLieu')}
def norm(s):
    def f(x):
        x = str(x or '').strip().zfill(5)
        if x in codes: return x
        if x[:3] == '751': return '75056'
        if x[:4] == '6938': return '69123'
        if '13201' <= x <= '13216': return '13055'
        return deleg.get(x) if deleg.get(x) in codes else None
    return s.map({x: f(x) for x in s.unique()})
asc = lambda w: unicodedata.normalize('NFKD', w.replace('œ', 'oe')).encode('ascii', 'ignore').decode()
LEX = {}
for w in top_n_list('fr', 200000):
    a = asc(w)
    if a.isalpha() and a not in LEX: LEX[a] = w                    # la forme accentuée la plus fréquente
FIX = {'a': 'à', 'marche': 'marche', 'peche': 'pêche', 'cote': 'côté', 'du': 'du', 'ou': 'ou', 'la': 'la', 'p': "p'", 'tit': 'tit', 'age': 'âge', 'aines': 'aînés', 'ainees': 'aînées', 'agees': 'âgées', 'petanque': 'pétanque', 'volley': 'volley', 'aeromodelisme': 'aéromodélisme'}
FAIBLE = {'de', 'du', 'des', 'la', 'le', 'les', 'et', 'en', 'à', 'au', 'aux', 'pour', 'sur', 'dans', 'par', 'avec', 'sans', 'un', 'une', 'ou'}
F = lambda w: zipf_frequency(w, 'fr')
_e = pd.read_csv(R+'elus_cm.csv', sep=';', dtype=str, usecols=["Prénom de l'élu"]).iloc[:, 0].str.split('-').explode().value_counts(); PRE = {asc(p).lower(): p.capitalize() for p in _e[_e >= 60].index if len(p) > 2} ; [PRE.pop(k, None) for k in ('rose', 'fleur', 'claire', 'aime', 'prune', 'olive', 'marine', 'blanche', 'juste', 'amour', 'violette', 'ange', 'constant', 'parfait', 'victoire', 'jade', 'florent', 'sylvestre')]
VILLE = {asc(n).lower(): n for n, p in zip(ref.nom, ref['pop']) if n.isalpha() and (p >= 12000)}; VILLE |= {asc(n).lower(): n for n in set(ref.dep_nom) | set(ref.reg_nom) if n.isalpha()}; [VILLE.pop(k, None) for k in ('sens', 'tours', 'lens', 'var', 'lot', 'nord', 'ain', 'cher', 'manche', 'landes', 'aube', 'orne', 'loges', 'vire', 'marne') if k in VILLE and k not in ('marne', 'orne', 'aube')]
BOURG = {asc(n).lower(): n for n in ref.nom if n.isalpha() and len(n) > 4}
def joli(t, com=''):
    """Les noms du registre sont en capitales, sans accents ni apostrophes : on les remet en français courant."""
    t = re.sub(r'[^\w\s&+/().-]', ' ', str(t)); t = re.sub(r'\s+', ' ', t).strip(' .-'); mots = t.split(' '); o = []
    chez = {asc(x).lower(): x for x in re.split(r"[\s'’-]", com) if len(x) > 2 and asc(x).lower() not in FAIBLE}
    def propre(a): return chez.get(a) or VILLE.get(a) or PRE.get(a)
    for i, m in enumerate(mots):
        a = asc(m).lower()
        if not a: continue
        if a in ('l', 'd', 'qu', 'n', 's', 'c', 'j', 'm') and i+1 < len(mots) and asc(mots[i+1]).lower()[:1] in 'aeiouyh': o.append(a+"'"); continue
        if a in ('st', 'ste', 'sts'): o.append({'st': 'Saint', 'ste': 'Sainte', 'sts': 'Saints'}[a]); continue
        r = a[1:]; elision = len(a) > 3 and a[0] in 'ld' and r[:1] in 'aeiouyh'
        if '-' in m and len(m) > 4: w = '-'.join(propre(asc(x).lower()) or (x.lower() if asc(x).lower() in FAIBLE else x.capitalize()) for x in m.split('-'))
        elif propre(a): w = propre(a)
        elif a in FIX: w = FIX[a]
        elif a in LEX and F(LEX[a]) >= 2.6: w = LEX[a]
        elif elision and propre(r): w = a[0]+"'"+propre(r)
        elif elision and r in LEX and F(LEX[r]) >= 2.3: w = a[0]+"'"+LEX[r]
        elif elision and r in BOURG and a not in BOURG: w = a[0]+"'"+BOURG[r]
        elif len(a) > 4 and a[:2] == 'qu' and a[2:] in LEX and F(LEX[a[2:]]) >= 4: w = "qu'"+LEX[a[2:]]
        elif len(a) <= 4 and m.isupper(): w = m
        else: w = m.capitalize()
        if i and asc(mots[i-1]).lower() in PRE and a not in FAIBLE and a not in PRE and len(a) > 2: w = w[:1].upper()+w[1:]
        o.append(w)
    s = ' '.join(o).replace("' ", "'"); s = s[:1].upper()+s[1:]
    return s if len(s) <= 72 else s[:70].rsplit(' ', 1)[0]+'…'

W = f"'{R}waldec.parquet'"
OK = "substr(objet_social1,1,3) in ('006','007','009','011','014','015','020','024','036')"          # culture, loisirs, sport, éducation, entraide, environnement, pompiers
LISTE = re.compile(r'\bLISTE\b|ELECTION|ELECTOR|\bCAMPAGNE DE\b')          # neutralité : aucune association née d'une élection
def assoc(q):
    d = con.execute(q).df(); d['code'] = norm(d.code); d = d.dropna(subset=['code']); d = d[~d.titre.fillna('').str.upper().str.contains(LISTE)]; d = d[d.titre.str.len().between(4, 95)]; return d
et = con.execute(f"""select e.codeCommuneEtablissement code,coalesce(u.denominationUsuelle1UniteLegale,u.denominationUniteLegale) titre,year(u.dateCreationUniteLegale) y,try_cast(u.trancheEffectifsUniteLegale as int) t from '{R}ul.parquet' u join '{R}etab.parquet' e on e.siren=u.siren and e.nic=u.nicSiegeUniteLegale
  where u.etatAdministratifUniteLegale='A' and e.etatAdministratifEtablissement='A' and try_cast(u.categorieJuridiqueUniteLegale as int) between 5000 and 5999 and try_cast(u.trancheEffectifsUniteLegale as int)>=3 and year(u.dateCreationUniteLegale) = 1977
  and substr(u.activitePrincipaleUniteLegale,1,2) not in ('64','65','66','68','70','92') and u.statutDiffusionUniteLegale='O'""").df()
et['code'] = norm(et.code); et = et.dropna(subset=['code', 'titre']); et = et[et.titre.str.len().between(3, 60)]; et['age'] = 2027-et.y
et['titre'] = [joli(t, ref.nom[c]) if len(t) > 5 else t for t, c in zip(et.titre, et.code)]
nk = lambda z: z.str.normalize('NFKD').str.encode('ascii', 'ignore').str.decode('ascii').str.upper().str.replace(r'[^A-Z0-9]+', ' ', regex=True).str.strip().str.replace(r'\bST\b', 'SAINT', regex=True).str.replace(r'\bSTE\b', 'SAINTE', regex=True).str.replace(r' \d+E?(R|ER|EME)?( ARRONDISSEMENT)?$', '', regex=True).str.replace(r' CEDEX.*', '', regex=True).str.replace(r'^(L|LE|LA|LES) ', '', regex=True)
inv = {b: a for a, b in (ref.dep_code+'|'+nk(ref.nom)).items()}
def ecoles(f):
    e = pd.read_csv(R+f, sep=';', encoding='utf-8-sig', dtype=str); e['el'] = pd.to_numeric(e["Nombre total d'élèves"], errors='coerce'); e['cl'] = pd.to_numeric(e['Nombre total de classes'], errors='coerce'); dep = e['Code département'].str.lstrip('0').str.zfill(2).replace({'02A': '2A', '02B': '2B', '720': '2A', '620': '2B'})
    e['code'] = (dep+'|'+nk(e['Libellé commune'].fillna(''))).map(inv); print(f, 'écoles rattachées', round(e.code.notna().mean(), 3)); return e.dropna(subset=['code']).groupby('code')[['el', 'cl']].sum()
e25, e20 = ecoles('ecoles.csv'), ecoles('ecoles20.csv')
# ---- quatre indicateurs de plus
num = pd.read_parquet(O+'num.parquet'); num = num[~num.k.isin(['c_classes', 'c_eleves'])]; tr = pd.read_parquet(O+'traits.parquet'); tr = tr[~tr.k.isin(['a_centenaire', 'g_cinquante'])]
v = (e25.el/e25.cl)[(e25.cl >= 2)]; v = v[v <= 21]; N1 = pd.DataFrame({'code': v.index, 'v': -v.values, 'bas': -v.values, 'k': 'c_classes'})
j = e25.join(e20, lsuffix='5', rsuffix='0'); j = j[(j.el0 >= 40) & (j.el5 > j.el0*1.05)]; v = ((j.el5/j.el0-1)*100); v = v[v <= 150]; N2 = pd.DataFrame({'code': v.index, 'v': v.values, 'bas': v.values, 'k': 'c_eleves'})
pd.concat([num, N1, N2]).to_parquet(O+'num.parquet')
ce = assoc(f"select adrs_codeinsee code,titre,year(try_cast(date_creat as date)) y from {W} where position='A' and date_creat between '1901-07-01' and '1926-12-31' and strftime(try_cast(date_creat as date),'%m-%d') not in ('01-01','07-01','07-02') and date_decla>='2019-01-01' and {OK}").sort_values('y'); q = ce.drop_duplicates('code'); T1 = pd.DataFrame({'code': q.code, 'v': q.y.astype(float), 'txt': [joli(t, ref.nom[c]) for t, c in zip(q.titre, q.code)], 'k': 'a_centenaire'})
q = et[et.age == 50].sort_values('t', ascending=False).drop_duplicates('code'); T2 = pd.DataFrame({'code': q.code, 'v': 50.0, 'txt': q.titre, 'k': 'g_cinquante'})
pd.concat([tr, T1, T2]).to_parquet(O+'traits.parquet'); print('classes', len(N1), 'élèves en hausse', len(N2), 'centenaires', len(T1), 'cinquantenaires', len(T2)); print(T1.sample(12, random_state=2).txt.tolist())
