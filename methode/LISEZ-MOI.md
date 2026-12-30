# La méthode, pas à pas

Deux façons de reprendre le travail. La première prend cinq minutes, la seconde une demi-journée.

## 1. Changer un texte, un poids ou une règle

Les tables déjà calculées sont dans [`donnees/`](../donnees). Rien à télécharger.

```bash
pip install -r methode/requirements.txt
python3 methode/02_fiertes.py    # choisit les fiertés de chaque commune
python3 methode/04_donnees.py    # emballe tout dans donnees/outil.bin
python3 assembler.py             # refait le site
```

Les mots, les poids et les règles de fiabilité sont tous dans [`config.py`](config.py) : une ligne par sujet.

## 2. Repartir des fichiers d'origine

```bash
python3 methode/telecharger.py           # près de 10 Go dans brut/
python3 methode/telecharger_ign.py       # cascades, lavoirs, grottes, volcans
python3 methode/telecharger_mars.py      # cours d'eau qui ont donné un nom à Mars
python3 methode/telecharger_wikidata.py  # films, tableaux, noms partis au loin
python3 methode/voies.py                 # noms de rues
```

Quelques fichiers se prennent à la main, sur la page de leur source. Les ranger sous ces noms :

| Fichier dans `brut/` | Où le prendre |
|---|---|
| `deleg.json` | [geo.api.gouv.fr](https://geo.api.gouv.fr) : communes associées et déléguées, avec leur chef-lieu |
| `ofgl.csv` | [OFGL](https://data.ofgl.fr/explore/dataset/ofgl-base-communes-consolidee/) : colonnes exer, insee, agregat, montant, ptot |
| `td2024.csv` | [Ma cantine](https://www.data.gouv.fr/datasets/6482ed2ee3f9ec5215b41828), campagne 2024 |
| `insolite/topo.csv.gz` | [Fichier TOPO](https://www.data.gouv.fr/datasets/662c47ee3d303760163d4fc8), DGFiP |
| `insolite/palissy.csv` | [Base Palissy](https://pop.culture.gouv.fr), ministère de la Culture |
| `insolite/nuit.gpkg` | [Éclairage nocturne](https://www.data.gouv.fr/datasets/683ef7d1be0f78757411a7fd), Cerema |
| `insolite/ao.csv` | [Aires des AOC et AOP](https://www.data.gouv.fr/datasets/53698ecca3a729239d203579), Inao |
| `insolite/gentiles_hab.csv` | [Référentiel des gentilés](https://www.data.gouv.fr/datasets/6a9899255369f45f95bdd226), Habitants.fr |
| `wd_*.csv`, `insolite/w_*.json`, `insolite/meteorites.json` | Déjà dans [`donnees/petits/`](../donnees/petits) : les copier dans `brut/` |

Puis, dans l'ordre :

| Étape | Ce qu'elle fait |
|---|---|
| `01_indicateurs.py` | Calcule les indicateurs, commune par commune |
| `01b_complements.py` | Écoles, associations centenaires, entreprises cinquantenaires |
| `01c_recoins.py` | Les trésors : rues, cascades, cloches, météorites, nuits, méridiens |
| `02_fiertes.py` | Choisit ce qui distingue chaque commune |
| `03_carte.py` | Projette les contours et rapproche l'outre-mer. Le tracé se simplifie ensuite avec [mapshaper](https://mapshaper.org), en TopoJSON : `donnees/communes.topo.json` |
| `04_donnees.py` | Emballe tout dans un seul fichier |
| `06_controle.py`, `06b_controle_tresors.py` | Recalculent les valeurs par un autre chemin, puis comparent |

## Ce qui a été vérifié

- **Depuis les tables du dépôt** : les étapes 02 et 04 redonnent exactement les données en ligne.
- **Par un second calcul** : 64 valeurs et 400 rangs repris depuis les fichiers d'origine, puis 1 044 trésors. Aucun écart.
- **Non vérifié** : un téléchargement complet sur un ordinateur neuf. Les fichiers des producteurs changent avec le temps, les résultats aussi.

## Ajouter un sujet

1. Calculer une valeur par commune dans `01c_recoins.py` : `num('o_monsujet', valeurs)`, ou `trait('o_monsujet', communes)` pour un simple oui.
2. Ajouter une ligne dans `config.py` : thème, poids, portée, titre, phrase, source, règle de fiabilité.
3. Écrire la phrase à l'oral dans [`src/phrases.js`](../src/phrases.js), et choisir une petite scène dans [`src/scenes.js`](../src/scenes.js).
4. Relancer 02, 04 et `assembler.py`.

**La règle d'or** : que du positif, que du vérifiable, et jamais une commune derrière une autre.
