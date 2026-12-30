# Au beau fixe : ce qui rend chaque commune fière

**34 868 communes en France. Chacune a sa montgolfière, et de quoi être fière.**

[![La carte de France couverte de montgolfières, une par commune](images/accueil.webp)](https://sandrineanne.github.io/au-beau-fixe/)

### [➜ Ouvrir la carte](https://sandrineanne.github.io/au-beau-fixe/) · [➜ Découvrir l'outil](https://sandrineanne.github.io/au-beau-fixe/presentation.html) · [➜ Le garder sur un ordinateur](https://sandrineanne.github.io/au-beau-fixe/au-beau-fixe.html)

C'est un cadeau aux communes, pour la fin de l'année 2026. Gratuit, libre, sans compte.

## Pourquoi

Un maire disait que sa commune était la plus dynamique de sa région. Et les autres ? **Chaque commune a un talent, une histoire ou une drôle de trouvaille.** Ces pépites dorment dans les données publiques. L'outil va les chercher.

## Trois façons de s'en servir

**1. Chercher sa commune.** La carte s'approche, la commune se soulève et dit ce qui la rend fière, avec la preuve.

![La fiche de Gien : un nom d'ici a été donné à un astéroïde](images/fiche.webp)

**2. Voyager sans bouger.** « Se laisser porter » survole le pays au gré du vent. On peut aussi suivre un chemin : les peintres, les étoiles, les rues du Bonheur.

![Un voyage en montgolfière d'une commune à l'autre](images/voyage.webp)

**3. Envoyer une carte postale.** Le contour de la commune devient une montgolfière. Elle sort en PDF, recto verso, prête à imprimer.

![Le recto et le verso de la carte postale de Gien](images/carte-postale.webp)

## Des trésors

| | | | |
|---|---|---|---|
| ![](images/scene-mars.webp) | ![](images/scene-cloche.webp) | ![](images/scene-meteorite.webp) | ![](images/scene-plaque.webp) |
| La Loire a donné son nom à une vallée de **Mars** | Une cloche de **1239**, à Sidiailles | Une **météorite** tombée à Chassigny en 1815 | Une adresse **chemin du Paradis**, à Belberaud |

## La garder, la partager

| Pour | Faire |
|---|---|
| **S'en servir sans Internet** | Enregistrer [ce fichier](https://sandrineanne.github.io/au-beau-fixe/au-beau-fixe.html) (6,5 Mo), puis l'ouvrir d'un double-clic |
| **Envoyer le lien d'une commune** | Ajouter son code Insee : `https://sandrineanne.github.io/au-beau-fixe/#45155` |
| **La poser sur le site de la mairie** | Copier la ligne ci-dessous, avec le code Insee de la commune |

```html
<iframe src="https://sandrineanne.github.io/au-beau-fixe/#45155" title="Ce qui rend notre commune fière" width="100%" height="700" style="border:0" loading="lazy"></iframe>
```

## Comment une fierté est choisie

```mermaid
flowchart LR
  A[59 sources publiques] --> B[142 sujets calculés pour chaque commune]
  B --> C{Où se distingue-t-elle ?}
  C --> D[Pays, région, département, taille ou intercommunalité]
  D --> E[Sa fierté à la une, et les autres dessous]
```

La règle est la même pour toutes :

- **Que du positif.** Jamais de bas de classement, jamais une commune nommée derrière une autre.
- **Que du solide.** Il faut assez d'observations, et une marge de prudence de 95 % pour les petits effectifs.
- **Rien de blessant.** Délinquance, revenus et pauvreté sont écartés.
- **Aucun nom d'élu, aucune donnée personnelle.** Seules des figures de l'histoire, des arts et des sciences sont citées.

La montgolfière prend de la hauteur quand la fierté rayonne loin. Son motif dit le thème :

| Faire ensemble | À égalité | Partager les savoirs | Inventer demain | Prendre soin du vivant | Bien vivre ici | Savoir faire | Transmettre | Dénicher des trésors |
|---|---|---|---|---|---|---|---|---|
| Associations, votes | Soins, droits | Culture, école | Énergie, projets | Forêts, eau | Familles, services | Emploi, artisans | Mémoire, bâti | Étoiles, cascades |

## Ce qu'il faut savoir

- **Ce n'est pas un palmarès.** Avec 142 sujets, chaque commune brille quelque part : c'est le but.
- **À confirmer avant de les citer** : films, tableaux, jumelages et lieux de naissance viennent de Wikidata, une base collaborative.
- **Les chiffres décrivent une période.** Chaque fait donne sa source et son année. Rien ne se met à jour tout seul.
- **Rien ne sort du navigateur.** Ni compte, ni cookie, ni mesure d'audience.
- **Aucune IA dans l'outil.** Claude a servi à le fabriquer.
- **Accessibilité : non conforme.** Aucun audit RGAA n'a encore été mené.

Une erreur dans une commune, une idée de trésor ? [Ouvrir un ticket](https://github.com/SandrineAnne/au-beau-fixe/issues/new/choose) (compte GitHub gratuit nécessaire).

## Reprendre l'outil

Python suffit pour refaire le site. Rien à installer :

```bash
python3 assembler.py      # écrit le site dans site/
```

Pour l'essayer comme avant une mise en ligne :

```bash
pip install playwright==1.63.0 && playwright install chromium
python3 tests/essais.py
```

| Dossier | Ce qu'il contient |
|---|---|
| [`src/`](src) | L'outil : la carte, les petites scènes, les phrases, la carte postale |
| [`page/`](page) | La page de présentation, avec son ouverture animée |
| [`donnees/`](donnees) | Les tables déjà calculées, pour repartir sans rien télécharger |
| [`methode/`](methode/LISEZ-MOI.md) | Les programmes, étape par étape, et comment ajouter un sujet |
| [`tests/`](tests) | Les essais, passés avant chaque mise en ligne |
| [`SOURCES.md`](SOURCES.md) | Toutes les sources, avec ce qu'on en tire |

**L'adapter à un département ou à une région ?** Tout est dans [`methode/config.py`](methode/config.py) : une ligne par sujet, avec ses mots et son poids.

## Licences

Le code est sous [licence publique de l'Union européenne (EUPL 1.2)](LICENSE) : chacun peut l'utiliser, le modifier et le partager. Les données gardent la licence de leur source, le plus souvent la Licence Ouverte 2.0. L'outil embarque [earcut](https://github.com/mapbox/earcut) (ISC) et la police [Gabarito](https://github.com/naipefoundry/gabarito) (SIL OFL 1.1).
