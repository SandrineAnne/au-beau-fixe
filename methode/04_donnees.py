"""Étape 4 — Emballage : tout tient dans un seul bloc binaire compressé, lu par la page."""
from chemins import BRUT, DONNEES
import json, gzip, struct, numpy as np, pandas as pd
from config import *
O = DONNEES
ref = pd.read_parquet(O+'ref.parquet').set_index('code').sort_index(); f = pd.read_parquet(O+'fiertes.parquet'); ctr = pd.read_parquet(O+'centres.parquet').reindex(ref.index)
idx = {c: i for i, c in enumerate(ref.index)}; K = list(I); ki = {k: i for i, k in enumerate(K)}; SC = {'*': 0, 'F': 1, 'S': 2, 'R': 3, 'D': 4, 'E': 5, 'T': 6, '-': 7}
# 18 fiertés au plus par commune, trois par thème (cinq trésors), la une en premier
f['i'] = f.code.map(idx); f = f.sort_values(['i', 'une', 'score'], ascending=[True, False, False]); f['rt'] = f.groupby(['i', 'th']).cumcount(); f = f[(f.rt < 3) | ((f.th == 'tresors') & (f.rt < 5)) | f.une]; f = f[f.groupby('i').cumcount() < 18]
assert f.groupby('i').une.first().all() and f.i.nunique() == len(ref)
print('fiertés gardées', len(f), 'par commune', round(len(f)/len(ref), 1))
f['t'] = f.t.str.replace(r'\s+', ' ', regex=True).str.replace(r'\bN ?deg\s*', 'n° ', regex=True).str.strip()   # ESPACES superflus des fichiers sources
textes = [''] + sorted(set(f.t) - {''}); ti = {t: i for i, t in enumerate(textes)}
deps = sorted(ref.dep_code.unique()); regs = sorted(ref.reg_code.unique()); epcis = sorted(ref.epci_code.fillna('').unique()); en = ref.drop_duplicates('epci_code').set_index('epci_code').epci_nom
blocs, entete, pos = [], {}, 0
def bloc(nom, a, t):
    global pos
    a = np.asarray(a); b = a.astype(t).tobytes(); assert np.array_equal(a.astype(t), a) or t == np.float32, nom
    entete[nom] = [np.dtype(t).name, len(a), pos]; b += b'\0'*(-len(b) % 4); blocs.append(b); pos += len(b)
u8, u16, i16, u32, i32, f32 = np.uint8, np.uint16, np.int16, np.uint32, np.int32, np.float32
T = json.load(open(O+'communes.topo.json')); sx, sy = T['transform']['scale']; tx, ty = T['transform']['translate']
bloc('x', np.round((ctr.x-tx)/sx).values.astype(int), u16); bloc('y', np.round((ctr.y-ty)/sy).values.astype(int), u16)
bloc('pop', ref['pop'].values.astype(int), u32); bloc('dep', ref.dep_code.map(deps.index).values, u8); bloc('epci', ref.epci_code.fillna('').map({e: i for i, e in enumerate(epcis)}).values, u16); bloc('taille', ref.taille.values, u8)
bloc('nf', f.groupby('i').size().reindex(range(len(ref))).values, u8)
bloc('fk', f.k.map(ki).values, u8); bloc('fs', f.sc.map(SC).values, u8); bloc('fl', f.lv.values, u8); bloc('fr', f.r.values, u16); bloc('fn', f.n.values, u16); bloc('ft', f.t.map(ti).values, u16 if len(textes) < 65535 else u32)
bloc('fv', np.array([float(f'{v:.4g}') if k not in ('f_max',) else v for v, k in zip(f.v, f.k)]), f32)
gent = pd.read_parquet(O+'gentiles.parquet').set_index('code').gent.reindex(ref.index)
nm = pd.concat([pd.read_parquet(O+'num.parquet')[['k']], pd.read_parquet(O+'traits.parquet')[['k']]]).k.value_counts()
ob = T['objects'][list(T['objects'])[0]]['geometries']; arcs = T['arcs']; pts = np.array([p for a in arcs for p in a])
bloc('an', [len(a) for a in arcs], u16); bloc('ax', pts[:, 0], i16); bloc('ay', pts[:, 1], i16)
par = {g['id']: g for g in ob}; ring_n, ring_a, poly_n, com_n = [], [], [], []
for c in ref.index:
    g = par[c]; P = [g['arcs']] if g['type'] == 'Polygon' else g['arcs']; com_n.append(len(P))
    for p in P:
        poly_n.append(len(p))
        for r in p: ring_n.append(len(r)); ring_a += r
bloc('com_n', com_n, u16); bloc('poly_n', poly_n, u16); bloc('ring_n', ring_n, u16); bloc('ring_a', ring_a, i32)
meta = dict(date='2026-12-30', themes=THEMES, k=[[k, *I[k]] for k in K], sources=S, deps=[[d, ref[ref.dep_code == d].dep_nom.iloc[0], DEP_DE[d], regs.index(ref[ref.dep_code == d].reg_code.iloc[0])] for d in deps],
            regs=[[r, ref[ref.reg_code == r].reg_nom.iloc[0], REG_DE[r]] for r in regs], epcis=[str(en.get(e) or '') for e in epcis], tailles=TAILLES, noms='\n'.join(ref.nom), a='\n'.join('à l’'+n if n.startswith('Île-') else a_ for n, a_ in zip(ref.nom, ref.nom_a)), codes=','.join(ref.index), textes=textes, gent='\n'.join(gent.fillna('').str.replace('\n', ' ')), 
            mesures={k: int(nm.get(k, 0)) for k in K}, tr=[sx, sy, tx, ty], blocs=entete)
j = json.dumps(meta, ensure_ascii=False, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
raw = struct.pack('<I', len(j)) + j + b''.join(blocs); gz = gzip.compress(raw, 9, mtime=0); open(O+'outil.bin', 'wb').write(gz)
print('brut %.1f Mo, compressé %.2f Mo' % (len(raw)/1e6, len(gz)/1e6), 'textes', len(textes), 'arcs', len(arcs), 'points', len(pts))
