"""Contrôle indépendant : on repart des fichiers bruts, avec un autre code, et on compare aux fiertés publiées."""
from chemins import BRUT, DONNEES
import duckdb, pandas as pd, numpy as np, json, random
R=BRUT; O=DONNEES; f=pd.read_parquet(O+'fiertes.parquet'); r=pd.read_parquet(O+'ref.parquet').set_index('code'); con=duckdb.connect(); q=lambda s: con.execute(s); random.seed(12)
dc=lambda t,m,a,c: q(f"select sum(OBS_VALUE) from '{R}dossier.parquet' where GEO_OBJECT='COM' and GEO_REF='2026' and GEO='{c}' and ID_TAB='{t}' and TAB_MEASURE='{m}' and TIME_PERIOD='{a}'").fetchone()[0] or 0
pop=lambda c,a: q(f"select sum(OBS_VALUE) from read_csv('{R}z/DS_POPULATIONS_HISTORIQUES_data.csv',delim=';') where GEO_OBJECT='COM' and GEO='{c}' and TIME_PERIOD={a}").fetchone()[0]
C={
 'a_assos':lambda c: q(f"select count(*) from '{R}waldec.parquet' where position='A' and adrs_codeinsee='{c}' and year(try_cast(date_creat as date)) between 2021 and 2025").fetchone()[0]/pop(c,2025)/5*1e4,
 'a_vote':lambda c: np.mean([q(f"select 100.0*sum(votants)/sum(inscrits) from '{R}elections.parquet' where code_commune='{c}' and id_election='{e}'").fetchone()[0] for e in ('2022_pres_t1','2024_euro_t1','2024_legi_t1')]),
 'f_evol':lambda c: ((pop(c,2025)/pop(c,2015))**.1-1)*100,
 'f_rebond':lambda c:(pop(c,2025)/pop(c,1999)-1)*100,
 'f_accueil':lambda c: 100*sum(dc('POP_T6','POP_AGE_Y_GE1_PREV_RES_AREA_'+x,2023,c) for x in('21','22','23','24','25T32'))/dc('POP_T6','POP_AGE_Y_GE1',2023,c),
 'f_naissup':lambda c:(sum(dc('RFD_G1','LVB',y,c) for y in range(2021,2026))/sum(dc('RFD_G1','LVB',y,c) for y in range(2016,2021))-1)*100,
 'd_velo':lambda c:100*dc('ACT_G2','POP_TRANS_3',2023,c)/sum(dc('ACT_G2','POP_TRANS_%d'%k,2023,c) for k in range(1,7)),
 'b_femmes':lambda c:100*dc('EMP_T2','POP_SEX_F_EMPSTA_ENQ_1_AGE_Y25T54',2023,c)/dc('EMP_T2','POP_SEX_F_AGE_Y25T54',2023,c),
 'g_indus':lambda c:100*dc('RES_T2','EMPL3112_ACTIVITY_BE',2024,c)/dc('RES_T2','EMPL3112',2024,c),
 'd_crea':lambda c:1000*sum(dc('DEN_G1','BURE',y,c) for y in(2023,2024,2025))/3/pop(c,2025),
 'b_sportives':lambda c:(lambda d:100*d[0]/(d[0]+d[1]))(q("select sum(F),sum(H) from (select "+'+'.join(f'try_cast("F - {a}" as int)' for a in AGES)+' F,'+'+'.join(f'try_cast("H - {a}" as int)' for a in AGES)+f" H from read_csv('{R}lic2023.csv',delim=';',all_varchar=true) where \"Code Commune\"='{c}')").fetchone()),
 'd_enr':lambda c:100*q(f"select sum(try_cast(energieAnnuelleGlissanteInjectee as double)) from read_csv('{R}elec_reg.csv',delim=';',all_varchar=true) where codeINSEECommune='{c}' and dateDeraccordement is null and codeFiliere in ('SOLAI','EOLIE','HYDLQ','BIOEN','GEOTH','MARIN')").fetchone()[0]/1000/q(f"select sum(try_cast(\"Conso totale (MWh)\" as double)) from read_csv('{R}conso.csv',all_varchar=true,ignore_errors=true) where \"Code Commune\"='{c}' and annee='2025' and FILIERE ilike 'elec%'").fetchone()[0],
 'a_subv':lambda c:q(f"select avg(montant)/avg(ptot) from read_csv('{R}ofgl.csv',delim=';',types={{'insee':'VARCHAR'}}) where insee='{c}' and exer>=2022 and agregat='Subventions aux personnes de droit privé'").fetchone()[0],
 'e_bio':lambda c:100*float(q(f"select try_cast(surfbio as double) from read_csv('{R}bio_sau.csv',all_varchar=true) where codeinseecommune='{c}' and annee='2025'").fetchone()[0])/(q(f"select s2 from read_csv('{R}clc.csv',types={{'insee_com':'VARCHAR'}}) where insee_com='{c}'").fetchone()[0]/1e4),
 'c_festivals':lambda c:sum(l.split(';')[6].zfill(5)==c for l in open(R+'festivals.csv',encoding='utf-8-sig')),
 'f_equip':lambda c:q(f"select count(distinct FACILITY_TYPE) from read_csv('{R}z/DS_BPE_2025_data.csv',delim=';') where GEO_OBJECT='COM' and GEO='{c}' and OBS_VALUE>0 and FACILITY_TYPE<>'_T' and FACILITY_TYPE[1] in ('A','B','C','D','E','F') and FACILITY_TYPE not in ('A129','F312','F313','A401','A402','A403','A404','A405','A406')").fetchone()[0],
}
AGES=['1 à 4 ans','5 à 9 ans','10 à 14 ans','15 à 19 ans','20 à 24 ans','25 à 29 ans','30 à 34 ans','35 à 39 ans','40 à 44 ans','45 à 49 ans','50 à 54 ans','55 à 59 ans','60 à 64 ans','65 à 69 ans','70 à 74 ans','75 à 79 ans','80 à 99 ans','NR']
FUS={x['chefLieu'] for x in json.load(open(R+'deleg.json')) if x.get('chefLieu')}   # communes nouvelles : les fichiers bruts portent encore les anciens codes
ok=ko=0
for k,fn in C.items():
    d=f[f.une&(f.k==k)&(f.lv>=3)]
    d=d[~d.code.isin(FUS)]
    for i in random.sample(list(d.index),min(4,len(d))):
        x=d.loc[i]
        try: v=fn(x.code)
        except Exception as e: v=None; print('  ?',k,x.code,str(e)[:90])
        if v is None: continue
        if abs(v-x.v)<=max(.02*abs(x.v),.06): ok+=1
        else: ko+=1; print('ÉCART',k,x.code,r.nom[x.code],'publié',round(x.v,2),'recalculé',round(v,2))
print('valeurs recalculées conformes :',ok,'| écarts :',ko)
# rangs : recalcul direct pour 400 fiertés tirées au hasard
n=pd.read_parquet(O+'num.parquet'); g={'S':'taille','R':'reg_code','D':'dep_code','E':'epci_code'}; bad=0; ech=f[f.sc.isin(['F','S','R','D','E'])].sample(400,random_state=5)
for x in ech.itertuples():
    m=n[n.k==x.k].set_index('code').v; 
    if x.sc!='F': m=m[r[g[x.sc]].reindex(m.index)==r.at[x.code,g[x.sc]]]
    if (m>=m[x.code]).sum()!=x.r or len(m)!=x.n: bad+=1
print('rangs vérifiés :',len(ech),'| faux :',bad)
