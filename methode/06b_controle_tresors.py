"""Contrôle des trésors, par un second calcul indépendant (lignes brutes, autre méthode), sur les communes dont le code n'a jamais changé."""
from chemins import BRUT, DONNEES
import csv, gzip, json, random, re, unicodedata, collections, duckdb, pandas as pd, geopandas as gpd
R=BRUT; Z=R+'insolite/'; f=pd.read_parquet(DONNEES + 'fiertes.parquet'); f=f[f.k.str.startswith('o_')]; ref=pd.read_parquet(DONNEES + 'ref.parquet').set_index('code')
anc={x['chefLieu'] for x in json.load(open(R+'deleg.json')) if x.get('chefLieu')}|{'75056','69123','13055'}; random.seed(7); ok=ko=0
def verifie(k, calcule, n=60, tol=0):
    global ok, ko
    d=f[(f.k==k)&~f.code.isin(anc)&~f.code.str.startswith('97')]; d=d.sample(min(n,len(d)),random_state=3); e=[(c,v,calcule(c)) for c,v in zip(d.code,d.v)]; b=[x for x in e if x[2] is None or abs(x[1]-x[2])>tol]; ok+=len(e)-len(b); ko+=len(b); print(f'{k:14s}{len(e)-len(b):4d}/{len(e)}', b[:4])
plat=lambda s: ''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('œ','oe')) if 'a'<=c<='z')
c=duckdb.connect()
rues=collections.defaultdict(set)
for l in c.sql(f"select d0||cc,replace(lib,'''',' ') from '{Z}voies.parquet' where tt='14' and tv='1' and an is null").fetchall(): rues[l[0]].add(re.sub(' +',' ',l[1]).strip())
verifie('o_devise', lambda k: 1 if all(any(m==v or m.endswith(' '+v) for m in rues[k]) for v in ('LIBERTE','EGALITE','FRATERNITE')) else None)
sous=lambda t: plat(t.split(' ',1)[1]); verifie('o_joie', lambda k: 1 if any(plat(m)==sous(f[(f.k=='o_joie')&(f.code==k)].t.iloc[0]) for m in rues[k]) else None)
ao=collections.defaultdict(set)
for l in csv.reader(open(Z+'ao.csv',encoding='latin1'),delimiter=';'):
    p=re.split(r' ou |, ',l[4])[0].strip()
    if not re.match(r'(Eau-de-vie|Marc|Fine|Crème|Lait)\b',p): ao[l[0].zfill(5)].add(p)
verifie('o_ao', lambda k: len(ao[k]))
for nom,k_,fich in (('Lavoir','o_lavoirs','hydro'),('Fontaine','o_fontaines','hydro'),('Cascade','o_cascade','hydro'),('Grotte','o_grotte','oro'),('Gouffre','o_gouffre','oro'),('Plage','o_plage','oro')):
    n=collections.Counter(l['insee_commune'] for l in csv.DictReader(open(Z+fich+'.csv')) if l['nature']==nom); verifie(k_, lambda k: n[k])
G=gpd.read_file(R+'communes-100m.geojson'); g=G.set_index([x for x in G.columns if x.lower() in ('code','codgeo','code_insee')][0]).to_crs(4326).geometry.bounds
verifie('o_45', lambda k: 1 if g.miny[k]<45<g.maxy[k] else None); verifie('o_greenwich', lambda k: 1 if g.minx[k]<0<g.maxx[k] else None); verifie('o_meridienne', lambda k: 1 if g.minx[k]<2.3372<g.maxx[k] else None)
verifie('o_palindrome', lambda k: 1 if plat(ref.nom[k])==plat(ref.nom[k])[::-1] else None); verifie('o_voyelles', lambda k: 1 if all(v in plat(ref.nom[k]) for v in 'aeiouy') else None); verifie('o_court', lambda k: len(plat(ref.nom[k])))
hom=collections.Counter(ref.nom); verifie('o_cousines', lambda k: hom[ref.nom[k]]-1)
clo=collections.defaultdict(lambda:9999)
for l in csv.DictReader(open(Z+'palissy.csv',encoding='utf8'),delimiter='|'):
    m=re.search(r'\b(1[0-9]{3})\b',l.get('Annee_de_creation') or '')
    if (l.get('Denomination') or '').lower()=='cloche' and m and re.search('class|inscrit',(l.get('Date_et_typologie_de_la_protection') or '').lower()): clo[(l['COG_Insee'] or '')[:5]]=min(clo[(l['COG_Insee'] or '')[:5]],int(m.group(1)))
verifie('o_cloche', lambda k: 2026-clo[k])
q=c.execute("install sqlite" ) if False else None; import sqlite3; s=sqlite3.connect(Z+'nuit.gpkg'); cu=s.cursor(); col=lambda A: ','.join(f'"{y}-{m:02d}"' for y in A for m in range(1,13))
def nuit(k):
    med=lambda l: sorted(l)[len(l)//2-1]/2+sorted(l)[len(l)//2]/2; a=[x for x in cu.execute(f'select {col((2014,2015,2016))} from vecteur_extinction_communes where code_insee=?',(k,)).fetchone() if x is not None]; b=[x for x in cu.execute(f'select {col((2023,2024,2025))} from vecteur_extinction_communes where code_insee=?',(k,)).fetchone() if x is not None]; return (1-med(b)/med(a))*100 if len(a)%2==0 and len(b)%2==0 else (1-sorted(b)[len(b)//2]/sorted(a)[len(a)//2])*100
verifie('o_nuit', nuit, tol=4)
print(f'TRÉSORS : {ok} justes, {ko} à revoir')
