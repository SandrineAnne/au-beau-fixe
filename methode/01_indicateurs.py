import re
"""Étape 1 — Construit la table des indicateurs communaux (une ligne par commune, COG 2026).

Chaque indicateur est une valeur brute, relisible dans la source d'origine.
Trois sorties :
  num.parquet    valeurs numériques  (code, indicateur, v, bas)   bas = borne basse prudente à 95 %
  traits.parquet distinctions        (code, indicateur, v, texte)
  ref.parquet    référentiel des communes
"""
from chemins import BRUT, DONNEES
import json, warnings
import duckdb, numpy as np, pandas as pd, geopandas as gpd
from scipy.stats import chi2
warnings.filterwarnings('ignore')
R = BRUT; O = DONNEES
c = duckdb.connect()

# ------------------------------------------------------------------ référentiel
ref = pd.read_parquet(R + 'communes2026.parquet')
ref = ref[['code_insee', 'nom_standard', 'nom_a', 'nom_de', 'reg_code', 'reg_nom', 'dep_code', 'dep_nom',
           'epci_code', 'epci_nom', 'superficie_hectare', 'population', 'latitude_centre', 'longitude_centre', 'grille_densite_texte']].copy()
ref = ref.rename(columns={'code_insee': 'code', 'nom_standard': 'nom'}).set_index('code')
codes = set(ref.index)

deleg = {d['code']: d['chefLieu'] for d in json.load(open(R + 'deleg.json')) if d.get('chefLieu')}
def norm(s):
    """Ramène un code Insee ancien (commune déléguée, arrondissement) au code de la commune actuelle."""
    s = s.astype(object).fillna('').astype(str).str.strip().str.replace(r'\.0$', '', regex=True).str.zfill(5)
    def f(x):
        if x in codes: return x
        if x[:3] == '751' and x != '75056': return '75056'
        if x[:4] == '6938': return '69123'
        if x[:3] == '132' and '13201' <= x <= '13216': return '13055'
        y = deleg.get(x)
        return y if y in codes else None
    m = {x: f(str(x)) for x in s.unique()}
    return s.map(m)

NUM, TRAIT = {}, {}
PLAFOND = {'a_lic': 65, 'f_accueil': 30, 'f_vacance': 85, 'd_crea': 45, 'g_emplois': 300, 'g_pole': 1500, 'c_etudes': 92, 'd_marche': 60, 'f_commerces': 90, 'a_assos': 90, 'e_sobre': 99, 'd_solaire': 80, 'd_covoit': 400, 'd_invest': 5000, 'a_subv': 500, 'b_medecins': 10, 'a_terrains': 60, 'd_irve': 60, 'a_conseil': 60, 'b_soins': 45}
def num(k, v, bas=None):   # au-delà du plafond : effet de siège, de domiciliation ou de base trop petite, on écarte
    v = pd.Series(v).reindex(ref.index).astype(float).replace([np.inf, -np.inf], np.nan)
    if k in PLAFOND: v = v[v <= PLAFOND[k]].reindex(ref.index)
    b = v if bas is None else pd.Series(bas).reindex(ref.index).astype(float)
    NUM[k] = pd.DataFrame({'v': v, 'bas': b}).dropna(subset=['v'])
    print(f'{k:14s} n={len(NUM[k]):6d}  médiane={v.median():.3g}  p90={v.quantile(.9):.3g}  max={v.max():.4g}')
def trait(k, idx, v=None, txt=None):
    d = pd.DataFrame({'v': 1.0 if v is None else v, 'txt': '' if txt is None else txt}, index=pd.Index(idx))
    d = d[d.index.isin(codes)]; d = d[~d.index.duplicated()]
    TRAIT[k] = d; print(f'{k:14s} trait n={len(d)}')

def poisson_bas(k):            # borne basse d'un comptage (Poisson, unilatérale 95 %)
    k = np.asarray(k, float); return np.where(k > 0, chi2.ppf(.05, 2 * np.maximum(k, 1e-9)) / 2, 0)
def wilson_bas(p, n, z=1.645):  # borne basse d'une proportion (Wilson, unilatérale 95 %)
    return (p + z*z/(2*n) - z*np.sqrt(p*(1-p)/n + z*z/(4*n*n))) / (1 + z*z/n)
def taux(k, num_, den, mult, min_num=5, min_den=1):
    """num_/den*mult, seulement si les effectifs sont suffisants."""
    x = pd.DataFrame({'n': num_, 'd': den}).reindex(ref.index)
    x = x[(x.n >= min_num) & (x.d >= min_den)]
    num(k, x.n/x.d*mult, pd.Series(poisson_bas(x.n), x.index)/x.d*mult)
def part(k, num_, den, min_num=5, min_den=20):
    x = pd.DataFrame({'n': num_, 'd': den}).reindex(ref.index)
    x = x[(x.n >= min_num) & (x.d >= min_den)]; p = (x.n/x.d).clip(0, 1)
    num(k, p*100, wilson_bas(p, x.d)*100)

# ------------------------------------------------------------------ populations 1968-2025
ph = c.sql(f"select GEO code, TIME_PERIOD::int an, OBS_VALUE::double v from read_csv('{R}z/DS_POPULATIONS_HISTORIQUES_data.csv',delim=';') where GEO_OBJECT='COM'").df()
ph['code'] = norm(ph.code); ph = ph.dropna().groupby(['code', 'an']).v.sum().unstack().reindex(ref.index)
pop = ph[2025].fillna(ph[2023]).fillna(ref.population.astype(float))
ref['pop'] = pop
B = [0, 100, 200, 500, 1000, 2000, 5000, 10000, 20000, 50000, 100000, 1e9]
ref['taille'] = pd.cut(ref['pop'], B, right=False, labels=False)
print('population totale', int(pop.sum()), 'communes sans population', int(pop.isna().sum()))

anc = ph[[a for a in ph.columns if a < 2025]]
rec = pop[(pop > anc.max(axis=1)) & (pop >= 30)]
trait('f_max', rec.index, rec.values)
e = ph[(ph[2015] >= 200)]; tx = ((e[2025]/e[2015])**(1/10) - 1)*100
num('f_evol', tx[tx > 0.3])
reb = ph[(ph[1999] < ph[1968]*.9) & (ph[2025] > ph[1999]*1.10) & (ph[2025] > ph[2015]) & (ph[1999] >= 50)]
num('f_rebond', (reb[2025]/reb[1999]-1)*100)

gg = ph[(pop < 200) & (pop >= 20) & (ph[2025] >= ph[2015]*1.05) & (ph[2025] >= ph[2015]+3)]; trait('f_gagne', gg.index, (gg[2025]-gg[2015]).values)
al = pd.read_parquet(R + 'communes2026.parquet').set_index('code_insee').altitude_maximale; num('e_altitude', al[al >= 250])
num('e_espace', (ref.superficie_hectare/pop)[(pop >= 10) & (ref.superficie_hectare/pop >= 5)])
# ------------------------------------------------------------------ Insee, dossier complet
def tab(idt, mesures, an):
    q = ','.join("'%s'" % m for m in mesures)
    d = c.sql(f"select GEO code, TAB_MEASURE m, OBS_VALUE v from '{R}dossier.parquet' where GEO_OBJECT='COM' and GEO_REF='2026' and ID_TAB='{idt}' and TIME_PERIOD='{an}' and TAB_MEASURE in ({q})").df()
    d['code'] = norm(d.code); return d.dropna(subset=['code']).groupby(['code', 'm']).v.sum(min_count=1).unstack().reindex(ref.index)

n = c.sql(f"select GEO code, TIME_PERIOD::int an, OBS_VALUE v from '{R}dossier.parquet' where GEO_OBJECT='COM' and GEO_REF='2026' and ID_TAB='RFD_G1' and TAB_MEASURE='LVB'").df()
n['code'] = norm(n.code); nais = n.dropna().groupby(['code', 'an']).v.sum().unstack().reindex(ref.index)
n1, n2 = nais[[2021, 2022, 2023, 2024, 2025]].sum(axis=1), nais[[2016, 2017, 2018, 2019, 2020]].sum(axis=1)
taux('f_nais', n1, pop*5, 1000, 25, 1000)
x = (n1/n2-1)*100; ok = (n1 >= 30) & (n2 >= 30) & (n1 >= n2*1.05)
num('f_naissup', x[ok], ((poisson_bas(n1[ok]))/n2[ok]-1)*100)
an_ok = (nais[list(range(2016, 2026))] >= 1).all(axis=1) & (pop < 200)
trait('f_naistous', pop[an_ok].index, nais.sum(axis=1)[an_ok].values)

p = tab('POP_T1', ['POP', 'POP_AGE_Y_LT15', 'POP_AGE_Y15T24', 'POP_AGE_Y25T39', 'POP_AGE_Y40T54', 'POP_AGE_Y55T64', 'POP_AGE_Y65T79', 'POP_AGE_Y_GE80'], 2023)
ages = p.drop(columns='POP'); part('f_jeunes', ages.POP_AGE_Y_LT15, p.POP, 40, 200); part('f_2539', ages.POP_AGE_Y25T39, p.POP, 40, 200)
sh = ages.div(ages.sum(axis=1), axis=0); ref_fr = (ages.sum()/ages.sum().sum())
ecart = (sh.sub(ref_fr)).abs().sum(axis=1)/2*100             # points à déplacer pour retrouver la pyramide nationale
num('f_gener', (100-ecart)[p.POP >= 200])

m = tab('POP_T6', ['POP_AGE_Y_GE1'] + ['POP_AGE_Y_GE1_PREV_RES_AREA_%s' % a for a in ('21', '22', '23', '24', '25T32')], 2023)
part('f_accueil', m.drop(columns='POP_AGE_Y_GE1').sum(axis=1), m.POP_AGE_Y_GE1, 20, 200)

st = tab('LOG_G2', ['DWELLINGS_OCS_DW_MAIN'] + ['DWELLINGS_OCS_DW_MAIN_L_STAY_%s' % a for a in ('Y20T29', 'Y_GE30')], 2023)
part('f_fidele', st.drop(columns='DWELLINGS_OCS_DW_MAIN').sum(axis=1), st.DWELLINGS_OCS_DW_MAIN, 30, 80)

l12, l23 = (tab('LOG_T2', ['DWELLINGS', 'DWELLINGS_OCS_DW_VAC', 'DWELLINGS_OCS_DW_MAIN'], a) for a in (2017, 2023))
v0, v1 = l12.DWELLINGS_OCS_DW_VAC, l23.DWELLINGS_OCS_DW_VAC
ok = (v0 >= 25) & (v1 < v0*.85) & (l23.DWELLINGS_OCS_DW_MAIN >= l12.DWELLINGS_OCS_DW_MAIN)
num('f_vacance', (1-v1/v0)[ok]*100)
part('f_habite', l23.DWELLINGS_OCS_DW_MAIN, l23.DWELLINGS, 15, 20)
hlm = tab('LOG_T10', ['DWELLINGS_OCS_DW_MAIN', 'DWELLINGS_OCS_DW_MAIN_TSH_221'], 2023) if False else None
t10 = tab('LOG_T10', ['DWELLINGS_OCS_DW_MAIN_TSH_221'], 2023)
part('b_social', t10.iloc[:, 0], l23.DWELLINGS_OCS_DW_MAIN, 20, 100)

T = ['POP_TRANS_%d' % i for i in range(1, 7)]; t = tab('ACT_G2', T, 2023); tt = t.sum(axis=1)
part('d_velo', t.POP_TRANS_3, tt, 15, 100); part('d_marche', t.POP_TRANS_2, tt, 25, 100); part('d_tc', t.POP_TRANS_6, tt, 25, 100)
a = tab('ACT_T4', ['POP_AGE_Y_GE15_EMPSTA_ENQ_1', 'POP_WORK_AREA_10'], 2023)
part('g_surplace', a.POP_WORK_AREA_10, a.POP_AGE_Y_GE15_EMPSTA_ENQ_1, 40, 100)
f = tab('EMP_T2', ['POP_SEX_F_AGE_Y25T54', 'POP_SEX_F_EMPSTA_ENQ_1_AGE_Y25T54'], 2023)
part('b_femmes', f.POP_SEX_F_EMPSTA_ENQ_1_AGE_Y25T54, f.POP_SEX_F_AGE_Y25T54, 60, 100)
e0, e1 = (tab('EMP_T5', ['NBEMP_AGE_Y_GE15', 'POP_EMPSTA_ENQ_1_AGE_Y_GE15'], a) for a in (2012, 2023))
ok = (e0.NBEMP_AGE_Y_GE15 >= 100) & (e1.NBEMP_AGE_Y_GE15 > e0.NBEMP_AGE_Y_GE15*1.05)
num('g_emplois', (e1.NBEMP_AGE_Y_GE15/e0.NBEMP_AGE_Y_GE15-1)[ok]*100)
ok = (e1.NBEMP_AGE_Y_GE15 >= 200) & (e1.POP_EMPSTA_ENQ_1_AGE_Y_GE15 >= 100)
num('g_pole', (e1.NBEMP_AGE_Y_GE15/e1.POP_EMPSTA_ENQ_1_AGE_Y_GE15)[ok]*100)

D = ['POP_EDUC_%s_RP' % k for k in ('001T100', '200', '300', '350T351', '500')]
d0 = tab('FOR_G2', D + ['POP_EDUC_600T702_RP'], 2012); d1 = tab('FOR_G2', D + ['POP_EDUC_600_RP', 'POP_EDUC_700_RP'], 2023)
s0 = (d0.POP_EDUC_500_RP.fillna(0)+d0.POP_EDUC_600T702_RP.fillna(0))/d0.sum(axis=1)
s1 = (d1.POP_EDUC_500_RP.fillna(0)+d1.POP_EDUC_600_RP.fillna(0)+d1.POP_EDUC_700_RP.fillna(0))/d1.sum(axis=1)
nn = d1.sum(axis=1); ok = (nn >= 250) & (d0.sum(axis=1) >= 250); g = (s1-s0)*100
se = np.sqrt(s1*(1-s1)/nn + s0*(1-s0)/d0.sum(axis=1))*100
num('c_diplomes', g[ok & (g > 5)], (g-1.645*se)[ok & (g > 5)])
sc = tab('FOR_G1', ['POP_AGE_Y18T24', 'POP_STUD_1_AGE_Y18T24'], 2023)
part('c_etudes', sc.POP_STUD_1_AGE_Y18T24, sc.POP_AGE_Y18T24, 30, 60)

cr = c.sql(f"select GEO code, TIME_PERIOD::int an, OBS_VALUE v from '{R}dossier.parquet' where GEO_OBJECT='COM' and GEO_REF='2026' and ID_TAB='DEN_G1' and TAB_MEASURE='BURE' and TIME_PERIOD in ('2023','2024','2025')").df()
cr['code'] = norm(cr.code); taux('d_crea', cr.dropna().groupby('code').v.sum(), pop*3, 1000, 20, 100)
em = tab('RES_T2', ['EMPL3112', 'EMPL3112_ACTIVITY_BE', 'EMPL3112_ACTIVITY_FZ'], 2024)
part('g_indus', em.EMPL3112_ACTIVITY_BE, em.EMPL3112, 30, 60); part('g_batir', em.EMPL3112_ACTIVITY_FZ, em.EMPL3112, 20, 60)
sa = tab('SAL_G4', ['SALAIRE_NET_EQTP_MENSUEL_MOYENNE_SEX_F', 'SALAIRE_NET_EQTP_MENSUEL_MOYENNE_SEX_M'], 2024)
ec = (1-sa.iloc[:, 0]/sa.iloc[:, 1])*100; num('b_salaires', -ec[(ec > -3) & (pop >= 2000)])      # négatif : un petit écart est une fierté
to = [tab('TOU_T%d' % i, ['PLACE_ACTIVITY_I551'] if i == 1 else ['PLACE_ACTIVITY_I553'] if i == 2 else ['PLACE'], 2026) for i in (1, 2)]

# ------------------------------------------------------------------ équipements (BPE 2025)
b = c.sql(f"select GEO code, FACILITY_TYPE t, OBS_VALUE::int n from read_csv('{R}z/DS_BPE_2025_data.csv',delim=';') where GEO_OBJECT='COM' and BPE_MEASURE='FACILITIES' and OBS_VALUE>0 and FACILITY_TYPE<>'_T'").df()
b['code'] = norm(b.code); b = b.dropna().groupby(['code', 't']).n.sum().unstack(fill_value=0).reindex(ref.index, fill_value=0)
b.to_parquet(O + 'bpe.parquet')
UTILE = [x for x in b.columns if x[0] in 'ABCDEF' and x not in ('A129', 'F312', 'F313', 'A401', 'A402', 'A403', 'A404', 'A405', 'A406')]
num('f_equip', (b[UTILE] > 0).sum(axis=1)[(pop >= 50)].replace(0, np.nan))
COM = [x for x in ('B201', 'B202', 'B204', 'B206', 'B207', 'B208', 'B210', 'B324', 'B325', 'B312', 'A501', 'A504', 'D307') if x in b]
taux('f_commerces', b[COM].sum(axis=1), pop, 1000, 5, 100)
SOIN = [x for x in b.columns if x in ('D265', 'D277', 'D278', 'D279', 'D280', 'D281', 'D282', 'D307', 'D250')]
taux('b_soins', b[SOIN].sum(axis=1), pop, 1000, 6, 300)
ENF = [x for x in ('D502', 'D503', 'D504', 'D505', 'D509') if x in b]
art = [x for x in ('A401', 'A402', 'A403', 'A404', 'A405', 'A406') if x in b]
taux('g_artisans', b[art].sum(axis=1), pop, 1000, 6, 150)

# ------------------------------------------------------------------ faire ensemble
l = pd.read_csv(R + 'lic2023.csv', sep=';', encoding='utf-8-sig', dtype=str)
l['code'] = norm(l['Code Commune']); H = [x for x in l.columns if x.startswith('H - ')]; F = [x for x in l.columns if x.startswith('F - ')]
for x in H + F + ['Total']: l[x] = pd.to_numeric(l[x], errors='coerce').fillna(0)
l = l.dropna(subset=['code']); lt = l.groupby('code').Total.sum(); lf = l.assign(f=l[F].sum(axis=1), h=l[H].sum(axis=1)).groupby('code')[['f', 'h']].sum()
part('a_lic', lt, pop, 40, 200); part('b_sportives', lf.f, lf.f+lf.h, 60, 150)
k = pd.read_csv(R + 'clubs2023.csv', sep=';', encoding='utf-8-sig', dtype=str); k['code'] = norm(k['Code Commune']); k['n'] = pd.to_numeric(k['Total_actifs'], errors='coerce').fillna(pd.to_numeric(k['Total'], errors='coerce')).fillna(0)
taux('a_clubs', k.groupby('code').n.sum(), pop, 1000, 5, 100)

w = c.sql(f"select adrs_codeinsee code, count(*) n from '{R}waldec.parquet' where position='A' and date_creat between '2021-01-01' and '2025-12-31' and adrs_codeinsee is not null group by 1").df()
w['code'] = norm(w.code); w = w.dropna().groupby('code').n.sum(); taux('a_assos', w, pop*5, 10000, 8, 100)

v = c.sql(f"""select code_commune code, id_election e, sum(votants) v, sum(inscrits) i from '{R}elections.parquet'
  where id_election in ('2022_pres_t1','2022_pres_t2','2024_euro_t1','2024_legi_t1','2026_muni_t1') group by all""").df()
v['code'] = norm(v.code); v = v.dropna().groupby(['code', 'e'])[['v', 'i']].sum(); pv = (v.v/v.i).unstack()*100; ins = v.i.unstack()
nat = pv[['2022_pres_t1', '2024_euro_t1', '2024_legi_t1']]; ok = nat.notna().all(axis=1) & (ins['2024_legi_t1'] >= 40)
mo = nat.mean(axis=1)[ok]; num('a_vote', mo, wilson_bas(mo/100, ins['2024_legi_t1'][ok])*100)
ok = (ins['2026_muni_t1'] >= 40) & (pv['2026_muni_t1'] < 97); num('a_muni', pv['2026_muni_t1'][ok], wilson_bas(pv['2026_muni_t1'][ok]/100, ins['2026_muni_t1'][ok])*100)

dv = v.reset_index(); dv['dep'] = dv.code.map(ref.dep_code); md = dv.groupby(['dep', 'e'])[['v', 'i']].sum(); md = (md.v/md.i).unstack()*100
z = pv.sub(md.reindex(pv.index.map(ref.dep_code)).set_axis(pv.index)); ok = z.notna().all(axis=1) & (z >= 5).all(axis=1) & (ins['2024_legi_t1'] >= 150); trait('a_fidele', z[ok].index, z[ok].min(axis=1).values)
g = pd.read_csv(R + 'geodae.csv', sep=';', dtype=str, usecols=['c_etat_valid', 'c_com_insee', 'c_etat_fonct', 'c_lat_coor1', 'c_long_coor1', 'c_doublon'])
g = g[(g.c_etat_valid == 'validées') & (g.c_etat_fonct == 'En fonctionnement') & (g.c_doublon != 't')]
communes = gpd.read_file(R + 'communes-100m.geojson')[['code', 'geometry']]
communes['code'] = norm(communes.code); communes = communes.dropna(subset=['code']); communes['geometry'] = communes.geometry.make_valid(); communes = communes.dissolve('code').reset_index()
print('contours', len(communes), 'manquants', len(codes-set(communes.code)))
def dans(lon, lat):
    p = gpd.GeoDataFrame(geometry=gpd.points_from_xy(pd.to_numeric(lon, errors='coerce').fillna(0), pd.to_numeric(lat, errors='coerce').fillna(0)), crs=4326)
    j = gpd.sjoin(p, communes.set_crs(4326, allow_override=True), how='left', predicate='within'); return j[~j.index.duplicated()].code.values
g = g.drop_duplicates(['c_lat_coor1', 'c_long_coor1']); g['code'] = dans(g.c_long_coor1, g.c_lat_coor1)
taux('a_dae', g.groupby('code').size(), pop, 1000, 2, 50)

s = pd.read_csv(R + 'ofgl.csv', sep=';', encoding='utf-8-sig', dtype={'insee': str}); s['code'] = norm(s.insee)
s = s.dropna(subset=['code']).groupby(['code', 'agregat', 'exer'])[['montant', 'ptot']].sum()
eq = s.xs("Dépenses d'équipement", level='agregat').reset_index(); eq = eq[eq.exer >= 2022].groupby('code').agg(m=('montant', 'sum'), p=('ptot', 'sum'), n=('exer', 'nunique'))
num('d_invest', (eq.m/eq.p)[(eq.n == 4) & (eq.p/4 >= 150)])
sb = s.xs('Subventions aux personnes de droit privé', level='agregat').reset_index(); sb = sb[sb.exer >= 2022].groupby('code').agg(m=('montant', 'sum'), n=('exer', 'nunique')); pq = eq.p/4
num('a_subv', (sb.m/sb.n/pq)[(sb.n >= 3) & (pq >= 200) & (sb.m > 0)])
de = s.xs('Encours de dette', level='agregat').montant.unstack(); z = de[(de[2025] <= 0) & (de[2024] <= 0)].index
trait('d_dette0', [x for x in z if pop.get(x, 0) >= 200])
ok = (de[2020]/pop >= 200) & (de[2025] < de[2020]*.75) & (pop >= 300); num('d_desend', ((1-de[2025]/de[2020])*100)[ok])

# ------------------------------------------------------------------ égalité d'accès
x = pd.read_excel(R + 'apl_mg.xlsx', sheet_name='APL 2024', header=8, dtype=str).iloc[1:]
x['code'] = norm(x.iloc[:, 0]); num('b_medecins', pd.to_numeric(x.set_index('code').iloc[:, 2], errors='coerce').groupby(level=0).mean())
fs = pd.read_csv(R + 'france_services.csv', sep=';', encoding='utf-8-sig', dtype=str); fs['code'] = norm(fs.insee_com); trait('b_fs', fs.dropna(subset=['code']).code.unique())
es = c.sql(f"""select new_code code, equip_numero e, equip_acces_handi_mobilite a, equip_nature nat, inst_acc_handi_bool h from read_csv('{R}dataes.csv',delim=';',all_varchar=true,ignore_errors=true,quote='"')""").df()
es['code'] = norm(es.code); es = es.dropna(subset=['code']).drop_duplicates('e'); q = es.assign(ok=es.a.notna() & (es.a.str.len() > 2)).groupby('code').ok.agg(['sum', 'size'])
part('b_handisport', q['sum'], q['size'], 4, 6); taux('a_terrains', q['size'], pop, 1000, 5, 100)
iv = pd.read_csv(R + 'ivac.csv', sep=';', encoding='utf-8-sig', dtype=str); iv = iv[iv.Session.isin(['2023', '2024', '2025'])]
iv['va'] = pd.to_numeric(iv['VA du taux de réussite G'], errors='coerce'); iv['nb'] = pd.to_numeric(iv['Nb candidats G'], errors='coerce')
iv = iv.groupby('UAI').agg(va=('va', 'mean'), mi=('va', 'min'), n=('va', 'count'), nb=('nb', 'mean'), com=('Commune', 'first'), dep=('Code département', 'first'), nom=("Nom de l'établissement", 'first'))
iv = iv[(iv.n == 3) & (iv.mi > 0) & (iv.va >= 3) & (iv.nb >= 40)]
nk = lambda z: z.str.normalize('NFKD').str.encode('ascii', 'ignore').str.decode('ascii').str.upper().str.replace(r'[^A-Z0-9]+', ' ', regex=True).str.strip().str.replace(r'\bST\b', 'SAINT', regex=True).str.replace(r'\bSTE\b', 'SAINTE', regex=True).str.replace(r' \d+E?(R|ER|EME)?( ARRONDISSEMENT)?$', '', regex=True).str.replace(r' CEDEX.*', '', regex=True).str.replace(r'^(L|LE|LA|LES) ', '', regex=True)
kref = (ref.dep_code + '|' + nk(ref.nom)); inv = {b_: a_ for a_, b_ in kref.items()}
iv['code'] = (iv.dep.str.lstrip('0').str.zfill(2) + '|' + nk(iv.com)).map(inv); print('collèges rattachés', iv.code.notna().mean())
iv = iv.dropna(subset=['code']).sort_values('va', ascending=False).drop_duplicates('code').set_index('code'); num('b_college', iv.va); TXC = iv.nom

# ------------------------------------------------------------------ progrès
fi = gpd.read_file(R + 'z/communes_2026T3.shp', ignore_geometry=True); fi['code'] = norm(fi.INSEE_COM); fi = fi.dropna(subset=['code'])
fi = fi[fi.Locaux > 0].groupby('code')[['Locaux', 'ftth']].sum(); r_ = fi.ftth/fi.Locaux*100
trait('d_fibre', r_[(r_ >= 99.5) & (fi.Locaux >= 50)].index, r_[(r_ >= 99.5) & (fi.Locaux >= 50)].values)
el = pd.read_csv(R + 'elec_reg.csv', sep=';', encoding='utf-8-sig', dtype=str); el['code'] = norm(el.codeINSEECommune.fillna(''))
el = el[el.dateDeraccordement.isna()].dropna(subset=['code'])
for q_ in ('nbInstallations', 'energieAnnuelleGlissanteInjectee', 'puisMaxInstallee'): el[q_] = pd.to_numeric(el[q_], errors='coerce').fillna(0)
so = el[el.codeFiliere == 'SOLAI'].groupby('code').nbInstallations.sum(); taux('d_solaire', so, l23.DWELLINGS_OCS_DW_MAIN, 100, 10, 40)
en = el[el.codeFiliere.isin(['SOLAI', 'EOLIE', 'HYDLQ', 'BIOEN', 'GEOTH', 'MARIN'])].groupby('code').energieAnnuelleGlissanteInjectee.sum()/1000
co = c.sql(f"""select "Code Commune" code, annee::int an, "CODE CATEGORIE CONSOMMATION" cat, sum(try_cast("Conso totale (MWh)" as double)) mwh, sum(try_cast("Nb sites" as double)) sites
  from read_csv('{R}conso.csv',all_varchar=true,ignore_errors=true) where FILIERE ilike 'elec%' and annee::int in (2018,2019,2024,2025) group by all""").df()
co['code'] = norm(co.code); co = co.dropna(subset=['code'])
ct = co[co.an == 2025].groupby('code').mwh.sum(); ra = en/ct*100
num('d_enr', ra[(ct >= 300) & (en >= 200)])
re_ = co[co.cat == 'RES'].groupby(['code', 'an'])[['mwh', 'sites']].sum().unstack()
m0 = (re_.mwh[2018]+re_.mwh[2019])/(re_.sites[2018]+re_.sites[2019]); m1 = (re_.mwh[2024]+re_.mwh[2025])/(re_.sites[2024]+re_.sites[2025])
bz = (1-m1/m0)*100; ok = (re_.sites[2018] >= 80) & (re_.sites[2025] >= 80) & (bz > 5) & (bz < 45) & ((re_.sites[2025]/re_.sites[2018]).between(.8, 1.3)); num('d_sobre', bz[ok])
ir = pd.read_csv(R + 'irve.csv', dtype=str, usecols=['id_pdc_itinerance', 'id_station_itinerance', 'consolidated_longitude', 'consolidated_latitude', 'nbre_pdc'])
ir = ir.drop_duplicates(['id_pdc_itinerance']); ir['code'] = dans(ir.consolidated_longitude, ir.consolidated_latitude)
taux('d_irve', ir.groupby('code').size(), pop, 1000, 6, 100)
cv = c.sql(f"""select code, count(*) n from (select journey_start_insee code from read_csv('{R}covoit11.csv',delim=';',all_varchar=true) union all select journey_end_insee from read_csv('{R}covoit11.csv',delim=';',all_varchar=true)) group by 1""").df()
cv['code'] = norm(cv.code.fillna('')); taux('d_covoit', cv.dropna().groupby('code').n.sum(), pop, 100, 150, 100)
ba = pd.read_csv(R + 'ban.csv', dtype={'code_commune': str}); ba['code'] = norm(ba.code_commune)
ba = ba[(ba.nb_numeros >= 40) & (ba.nb_numeros_certifies >= ba.nb_numeros)]; trait('d_adresses', ba.code.dropna().unique())
fv = pd.concat([pd.read_csv(R + 'fondsvert%d.csv' % y, dtype=str)[['nom_du_projet', 'demarche', 'code_commune', 'forme juridique_beneficiaire' if y == 2024 else 'forme_juridique_beneficiaire', 'raison_sociale_beneficiaire']].set_axis(['p', 'd', 'code', 'fj', 'rs'], axis=1).assign(an=y) for y in (2024, 2025)])
fv = fv[~fv.d.isin(['PCAET', 'Maires batisseurs', 'Ingénierie', 'ZFE', 'Plan eau Mayotte'])]; fv['code'] = norm(fv.code.fillna(''))
fv = fv[fv.rs.fillna('').str.upper().str.contains('COMMUNE|MAIRIE|VILLE')].dropna(subset=['code']).drop_duplicates(['code', 'p']); num('d_fondsvert', fv.groupby('code').size()); 
# les intitulés bruts sont inégaux (et l'un d'eux est un nom de personne) : on ne garde que le sujet du projet
SUJ = [(r'covoitur', 'covoiturage'), (r'cyclable|v[ée]lo|voie verte', 'vélo'), (r'bio-?d[ée]chet|tri [àa] la source|compost', 'biodéchets'), (r'incendie|\bdeci|coupe-feu|feux|d[ée]fendabilit', 'protection contre l’incendie'), (r'inondation|submersion|falaise|[ée]boulement|avalanche|[ée]rosion|crue', 'prévention des risques'), (r'r[ée]serve communale|s[ée]curit[ée] civile|\brcsc|\brisc', 'sécurité civile'),
 (r'friche|d[ée]pollution', 'friche remise en vie'), (r'[ée]clairage|\bleds?\b|luminaire|relanternage|extinction', 'éclairage public'), (r'cours?\b.*([ée]cole|scolaire|maternelle)|cours? oasis|([ée]cole|scolaire).*\bcours?\b', 'cour d’école rafraîchie'), (r'[ée]cole|scolaire|maternelle|[ée]l[ée]mentaire|cantine|cr[èe]che|garderie', 'école'),
 (r'biodiversit|\blac\b|rivi[èe]re|cours d.eau|zones? humides?|[ée]cologique', 'biodiversité'), (r'renatur|v[ée]g[ée]tal|d[ée]simperm|\barbres?\b|for[êe]t urbaine|\bhaies?\b|jardin|square', 'retour de la nature'), (r'chauff|isolation|[ée]nerg|thermique|pompe [àa] chaleur|photovolt', 'rénovation énergétique')]
fv['suj'] = fv.p.fillna('').str.lower().map(lambda x: next((n_ for r_, n_ in SUJ if re.search(r_, x)), '')); TXF = fv[fv.suj != ''].groupby('code').suj.agg(lambda q: ', '.join(q.value_counts().index[:3])); print('Fonds vert, projets avec sujet', round((fv.suj != '').mean(), 3))

# ------------------------------------------------------------------ vivant
cl = pd.read_csv(R + 'clc.csv', dtype={'insee_com': str}); cl['code'] = norm(cl.insee_com); cl = cl.dropna(subset=['code']).groupby('code')[['st_area', 's1', 's2', 's3', 's4', 's5']].sum()
ag = cl.s2/cl.st_area*100; num('e_agri', ag[ag >= 50]); fo = cl.s3/cl.st_area*100; num('e_foret', fo[fo >= 20]); hu = (cl.s4+cl.s5)/cl.st_area*100; num('e_eau', hu[hu >= 3])
L93 = communes.set_crs(4326, allow_override=True).copy(); metro = ~L93.code.str.startswith('97')
def couverture(f, k, seuil):
    z = gpd.read_file(R + f).to_crs(4326)[['geometry']]; z['geometry'] = z.geometry.make_valid().simplify(.0004).make_valid()
    A = L93.to_crs(6933); A['geometry'] = A.geometry.make_valid(); Z = z.to_crs(6933); Z['geometry'] = Z.geometry.make_valid(); Z = Z[Z.geom_type.isin(['Polygon', 'MultiPolygon'])]
    i = gpd.overlay(A, Z, how='intersection', keep_geom_type=True); i = i.dissolve('code'); s_ = i.area/A.set_index('code').area*100
    s_ = s_[s_ >= seuil].clip(upper=100); return s_
def nom_zone(f, seuil, champ):
    z = gpd.read_file(R + f).to_crs(4326); z = z[[champ, 'geometry']]; z['geometry'] = z.geometry.make_valid().simplify(.0004).make_valid()
    A = L93.to_crs(6933); A['geometry'] = A.geometry.make_valid(); A['s'] = A.area; i = gpd.overlay(A, z.to_crs(6933), how='intersection', keep_geom_type=True); i['p'] = i.area/i.s*100
    i = i[i.p >= seuil].sort_values('p', ascending=False).drop_duplicates('code').set_index('code'); return i
sz = pd.concat([couverture('wfs_sic.json', 'sic', 5).rename('a'), couverture('wfs_zps.json', 'zps', 5).rename('b')], axis=1).max(axis=1); num('e_natura', sz)
for f_, k_ in (('wfs_pnr.json', 'e_pnr'), ('wfs_pn2.json', 'e_pn'), ('wfs_geoparc.json', 'e_geoparc'), ('wfs_bios.json', 'e_biosphere')):
    z = gpd.read_file(R + f_); print(k_, [x for x in z.columns if 'nom' in x.lower() or 'name' in x.lower()][:4])
    ch = next(x for x in z.columns if x.lower() in ('nom_site', 'nom', 'nom_bien', 'site_name', 'name', 'nom_bpm', 'nom_1')) if any(x.lower() in ('nom_site', 'nom', 'nom_bien', 'site_name', 'name', 'nom_bpm', 'nom_1') for x in z.columns) else z.columns[1]
    i = nom_zone(f_, 50 if k_ in ('e_pnr', 'e_geoparc', 'e_biosphere') else 3 if k_ == 'e_pn' else .3, ch); trait(k_, i.index, i.p.values, i[ch].astype(str).values)
ea = c.sql(f"select geocode_commune code, year(date_mesure::date) an, sum(valeur) v from read_csv('{R}enaf.csv') group by all").df(); ea['code'] = norm(ea.code.astype(str)); print('ENAF ans', sorted(ea.an.unique()), ea.v.sum())
ea = ea.dropna(subset=['code']).groupby(['code', 'an']).v.sum().unstack(); ans = sorted(ea.columns); av, ap = ea[ans[:5]].sum(axis=1), ea[ans[-5:]].sum(axis=1)
un = 1e4 if ea[ans].sum().sum() > 1e8 else 1; ok = av/un >= 2; num('e_sobre', ((1-ap/av)*100)[ok & (ap < av*.6)])
croit = (ph[2025]-ph[2015]); dec = ea[ans[-10:]].sum(axis=1)/un; ok = (croit >= 40) & (pop >= 300); num('e_dense', -(dec*1e4/croit)[ok])   # m² consommés par habitant gagné (négatif : peu = bien)
bi = pd.read_csv(R + 'bio_sau.csv', encoding='utf-8-sig', dtype=str); bi = bi[bi.annee == '2025']; bi['code'] = norm(bi.codeinseecommune); bi['s'] = pd.to_numeric(bi.surfbio, errors='coerce'); bi['x'] = pd.to_numeric(bi.nb_exp, errors='coerce')
bi = bi.dropna(subset=['code', 's']).groupby('code')[['s', 'x']].sum(); agri = (cl.s2/1e4); y = (bi.s/agri*100)[(agri >= 80) & (bi.x >= 3)]; num('e_bio', y[y <= 90])   # les surfaces sont déclarées au siège de la ferme : au-delà de 90 %, on n'affirme rien
td = pd.read_csv(R + 'td2024.csv', dtype=str); td['code'] = norm(td.canteen_city_insee_code.fillna('')); td['r'] = pd.to_numeric(td.teledeclaration_ratio_bio, errors='coerce')*100
td = td[td.canteen_sector_list.fillna('').str.contains('cole|rimaire|aternel|ollège|ycée|rèche') & (td.canteen_economic_model == 'public')].dropna(subset=['code', 'r'])
tb = td.groupby('code').r.max(); num('e_cantine', tb[(tb >= 20) & (tb <= 100)])
ud = pd.read_csv(R + 'z/DIS_COM_UDI_2025.txt', dtype=str, encoding='utf-8', on_bad_lines='skip'); ud['code'] = norm(ud.inseecommune)
pl = c.sql(f"""select cdreseau, count(*) n, count(*) filter (where plvconformitebacterio in ('C','S') or plvconformitebacterio is null) b, count(*) filter (where plvconformitechimique in ('C','S') or plvconformitechimique is null) h
   from read_csv('{R}z/DIS_PLV_2025.txt',all_varchar=true,ignore_errors=true) group by 1""").df()
u = ud.dropna(subset=['code'])[['code', 'cdreseau']].drop_duplicates().merge(pl, on='cdreseau').groupby('code')[['n', 'b', 'h']].sum(); ok = (u.n >= 12) & (u.b == u.n) & (u.h == u.n); trait('e_eaupot', u[ok].index, u[ok].n.values)
bg = pd.read_csv(R + 'baignade_sites.csv', sep=';', dtype=str, encoding='latin-1'); cg = [x for x in bg.columns if 'INSEE' in x][0]; bg['code'] = norm(bg[cg]); bg = bg.dropna(subset=['code']).groupby('code').size(); trait('e_baignade', bg.index, bg.values)

# ------------------------------------------------------------------ culture, savoirs
bs = pd.read_csv(R + 'basilic.csv', sep=';', encoding='utf-8-sig', dtype=str); bs['code'] = norm(bs.code_insee.fillna('')); bs = bs.dropna(subset=['code']); ty, la = bs['Type équipement ou lieu'], bs['Label et appellation'].fillna('')
cu = bs[ty.isin(['Bibliothèque', 'Librairie', 'Cinéma', 'Musée', 'Théâtre', 'Conservatoire', 'Scène', 'Centre de création artistique', "Centre d'art", 'Centre culturel', 'Centre de création musicale', 'Opéra', "Service d'archives"])]
num('c_lieux', cu.groupby('code').size()); taux('c_lieuxh', cu.groupby('code').size(), pop, 1000, 3, 100)
for k_, lab in (('c_microfolie', 'Microfolie'), ('c_lir', 'LIR'), ('c_artessai', 'Art et essai'), ('c_museefr', 'Musée de France'), ('h_jardin', 'Jardin remarquable'), ('h_illustre', 'Maison des illustres'), ('h_unesco', "Patrimoine mondial de l'Unesco")):
    q = bs[la.str.contains(lab, regex=False)]; q = q.groupby('code').agg(n=('Nom', 'size'), t=('Nom', 'first')); trait(k_, q.index, q.n.values, q.t.values)
sc_ = bs[la.str.contains('Scène|Centre dramatique|Centre chorégraphique|développement chorégraphique|Pôle national|arts de la rue|création musicale|de la marionnette|art contemporain|Centre culturel de rencontre', regex=True)]; q = sc_.assign(L=sc_['Label et appellation']).groupby('code').agg(n=('Nom', 'size'), t=('L', lambda s_: ', '.join(s_.unique()[:2]))); trait('c_scene', q.index, q.n.values, q.t.values)
fe = pd.read_csv(R + 'festivals.csv', sep=';', encoding='utf-8-sig', dtype=str); cf = [x for x in fe.columns if 'Insee commune' in x][0]; fe['code'] = norm(fe[cf].fillna('')); fe['nomf'] = fe.iloc[:, 0]
fe['an'] = pd.to_numeric(fe['Année de création du festival'].str[:4], errors='coerce'); q = fe.dropna(subset=['code']).sort_values('an').groupby('code').agg(n=('nomf', 'size'), t=('nomf', 'first')); num('c_festivals', q.n); TX = {'c_festivals': q.t}
mh = pd.read_csv(R + 'merimee.csv', sep='|', dtype=str, on_bad_lines='skip'); mh['code'] = norm(mh.COG_Insee_lors_de_la_protection.fillna('').str[:5]); q = mh.dropna(subset=['code']).drop_duplicates('Reference').groupby('code').size(); num('h_mh', q)
ac = pd.read_csv(R + 'acr.csv', sep='|', dtype=str, on_bad_lines='skip'); ac['code'] = norm(ac.INSEE.fillna('').str[:5]); q = ac.dropna(subset=['code']).groupby('code').agg(n=('Titre_courant', 'size'), t=('Titre_courant', 'first')); trait('h_acr', q.index, q.n.values, q.t.str.strip().values)
ep = pd.read_csv(R + 'epv.csv', sep=';', encoding='utf-8-sig', dtype=str); gl = ep.geolocetablissement.str.split(',', expand=True); ep['code'] = dans(gl[1], gl[0]); q = ep.dropna(subset=['code']).groupby('code').agg(n=('SIRET', 'size'), t=('Raison sociale', 'first'), u=('Univers', 'first')); trait('g_epv', q.index, q.n.values, q.t.values)

# ------------------------------------------------------------------ distinctions et figures
def wd(f, exclu=()):
    d = pd.read_csv(R + f, dtype=str); d['q'] = d.p.str.split('/').str[-1]; d = d[~d.q.isin(exclu) & ~d.pLabel.str.match(r'^Q\d+$')]; d['code'] = norm(d.insee); return d.dropna(subset=['code']).drop_duplicates(['q'])
for k_, f_ in (('h_compagnon', 'wd_compagnons.csv'), ('h_juste', 'wd_justes.csv'), ('h_nobel', 'wd_nobel.csv'), ('h_pantheon', 'wd_pantheon.csv')):
    q = wd(f_, ('Q2831264', 'Q2839371', 'Q3483308', 'Q2827110', 'Q354979')).groupby('code').pLabel.agg(['size', lambda s: ', '.join(sorted(s)[:3])]); trait(k_, q.index, q['size'].values, q.iloc[:, 1].values)
dc = pd.read_csv(R + 'wd_communes_dec.csv', dtype=str); dc['code'] = norm(dc.insee); trait('h_comliberation', dc.dropna(subset=['code']).code.unique())
ju = pd.read_csv(R + 'wd_jumelages.csv', dtype=str); ju['code'] = norm(ju.insee); ju = ju.dropna(subset=['code']).assign(n=ju.n.astype(float)).groupby('code').n.sum(); num('a_jumelages', ju)
tj = pd.read_csv(R + 'terrejeux.csv', sep=';', encoding='utf-8-sig', dtype=str); tj = tj[tj.type_de_collectivite == 'Commune']
tj['cp'] = tj.code_postal.str.replace('.0', '', regex=False).str.zfill(5); rp = pd.read_parquet(R + 'communes2026.parquet')[['code_insee', 'nom_standard', 'codes_postaux', 'dep_nom']]
kd = {(a_, b_): c_ for a_, b_, c_ in zip(rp.dep_nom, nk(rp.nom_standard), rp.code_insee)}; tj['nm'] = nk(tj.nom.str.replace(r'\s*-\s*\d{5}$', '', regex=True)); tj['code'] = [kd.get(x) for x in zip(tj.departement, tj.nm)]
print('Terre de Jeux rattachées', tj.code.notna().mean(), len(tj)); trait('a_terrejeux', tj.code.dropna().unique())
pb = pd.read_csv(R + 'pbvf.csv', sep=';', encoding='utf-8-sig'); trait('h_pbvf', [x for x in dans(pb.longitude, pb.latitude) if isinstance(x, str)])
pc = pd.read_csv(R + 'pcc.csv', dtype=str); pc['code'] = norm(pc.code_commune); trait('h_pcc', pc.dropna(subset=['code']).code.unique())

# ------------------------------------------------------------------ conseil municipal (agrégats seulement)
cm = pd.read_csv(R + 'elus_cm.csv', sep=';', dtype=str); cm['code'] = norm(cm['Code de la commune']); cm['age'] = (pd.Timestamp('2026-12-30')-pd.to_datetime(cm['Date de naissance'], errors='coerce')).dt.days/365.25
q = cm.dropna(subset=['code']).groupby('code').agg(n=('age', 'size'), j=('age', lambda s: (s < 35).sum())); ok = q.n >= 7; num('a_conseil', (q.j/q.n*100)[ok & (q.j >= 2)]); num('a_elus', (pop/q.n).rdiv(100)[(q.n >= 7) & (pop >= 20) & (pop < 500)])

# ------------------------------------------------------------------ raretés : l'équipement le plus rare pour une commune de cette taille
RARE = {'B324': 'une librairie', 'F303': 'un cinéma', 'F307': 'une bibliothèque', 'F315': 'une salle de spectacle', 'F305': 'un conservatoire', 'F101': 'une piscine', 'F121': 'un gymnase', 'F130': 'un skatepark',
 'F127': "un mur d'escalade", 'F107': "une piste d'athlétisme", 'F118': 'une base de sports nautiques', 'F201': 'une baignade aménagée', 'F110': 'une patinoire', 'C201': 'un collège', 'C301': 'un lycée', 'C302': 'un lycée professionnel',
 'C303': 'un lycée agricole', 'D113': 'une maison de santé', 'D108': 'un centre de santé', 'D307': 'une pharmacie', 'D265': 'un médecin généraliste', 'D502': "un lieu d'accueil des tout-petits", 'D509': 'une micro-crèche',
 'D506': 'un centre social', 'D508': 'un espace de vie sociale', 'D503': 'un lieu d’accueil enfants-parents', 'D504': 'un relais petite enfance', 'D505': 'un accueil de loisirs', 'A206': 'un bureau de poste', 'B207': 'une boulangerie',
 'B202': 'une épicerie', 'B201': 'une supérette', 'B204': 'une boucherie-charcuterie', 'B206': 'une poissonnerie', 'B323': 'une boutique de seconde main', 'E108': 'une gare', 'E109': 'une gare', 'E107': 'une gare',
 'D605': 'un établissement de travail protégé', 'D711': 'un service d’aide aux femmes', 'D278': 'une sage-femme', 'D107': 'une maternité', 'D106': 'un service d’urgences', 'C501': 'un pôle universitaire', 'C503': "une école d'ingénieurs",
 'C108': 'une école', 'C109': 'une école', 'C107': 'une école', 'A504': 'un restaurant', 'B208': 'un primeur', 'B312': 'un fleuriste', 'F106': 'un centre équestre', 'D403': "un service d'aide à domicile", 'D401': 'une résidence pour personnes âgées', 'A502': 'un vétérinaire'}
gr = {}                                                    # on regroupe les types de même nom (écoles, gares)
for t_, nm in RARE.items():
    if t_ in b: gr.setdefault(nm, []).append(t_)
G = pd.DataFrame({nm: (b[tl].sum(axis=1) > 0) for nm, tl in gr.items()}); lib = list(G.columns); json.dump(lib, open(O + 'raretes.json', 'w'), ensure_ascii=False)
fr = G.groupby(ref.taille).mean(); nb_t = ref.groupby('taille').size()
P = G.mul(1).where(G); P = pd.DataFrame({nm: ref.taille.map(fr[nm]).where(G[nm]) for nm in lib})
ordre = np.argsort(P.fillna(9).values, axis=1); rows = []
for i_, code in enumerate(P.index):
    for r_ in range(2):
        j = ordre[i_, r_]; val = P.values[i_, j]
        if val == val and val <= .20: rows.append((code, r_, j, val))
rr = pd.DataFrame(rows, columns=['code', 'rang', 'type', 'part']); rr.to_parquet(O + 'raretes.parquet'); print('raretés', len(rr), rr.code.nunique())

# ------------------------------------------------------------------ sorties
pd.concat([d.assign(k=k_) for k_, d in NUM.items()]).rename_axis('code').reset_index().to_parquet(O + 'num.parquet')
pd.concat([d.assign(k=k_) for k_, d in TRAIT.items()]).rename_axis('code').reset_index().to_parquet(O + 'traits.parquet')
pd.concat([x.rename('t').rename_axis('code').reset_index().assign(k=k_) for k_, x in (('c_festivals', TX['c_festivals']), ('b_college', TXC), ('d_fondsvert', TXF))]).to_parquet(O + 'textes.parquet')
ref.reset_index().to_parquet(O + 'ref.parquet'); communes.to_file(O + 'communes.gpkg'); print('ok', len(ref), len(NUM), len(TRAIT))
