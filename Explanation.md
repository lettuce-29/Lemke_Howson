# Algorithme de Lemke–Howson

Calcul d'équilibres de Nash en **stratégies mixtes** pour un jeu à deux joueurs (forme bimatrice), implémenté en Python **sans bibliothèque**.

---

## 1. Data

- `A` : matrice des gains du joueur 1 (taille m × n)
- `B` : matrice des gains du joueur 2 (taille m × n)
- `x` : stratégie mixte du joueur 1 (m composantes, somme = 1)
- `y` : stratégie mixte du joueur 2 (n composantes, somme = 1)

**Équilibre de Nash** : aucun joueur n'a intérêt à changer de stratégie seul.

---

## 2. Idée de l'algorithme

1. On construit deux systèmes (tableaux) `P` et `Q` qui décrivent les stratégies possibles de chaque joueur.
2. Chaque variable porte une **étiquette** :
   - étiquettes `0 … m-1` : stratégies du joueur 1
   - étiquettes `m … m+n-1` : stratégies du joueur 2
3. Un couple (x, y) est un **équilibre** quand **toutes les étiquettes** apparaissent (on dit « complètement étiquetées »).
4. Départ : point artificiel `x = 0, y = 0` (toutes les étiquettes présentes, mais ce n'est pas un équilibre).
5. On **laisse tomber** une étiquette `k` : on fait des pivots en alternant entre `P` et `Q`, jusqu'à retrouver l'étiquette `k`. On est alors sur un équilibre.

---

## 3. Étapes du code

| Étape | Fonction | Rôle |
|---|---|---|
| 1 | `rendre_positif` | Décale A et B pour que tous les gains soient > 0 (nécessaire pour le test du ratio) |
| 2 | `construire_tableaux` | Construit `P` (contraintes de B) et `Q` (contraintes de A) avec leurs bases |
| 3 | `pivoter` | Test du ratio, normalisation de la ligne pivot, annulation de la colonne, maj de la base |
| 4 | `lemke_howson` | Suit le chemin pour une étiquette `k` donnée |
| 5 | `extraire_strategie` | Lit les valeurs dans la base, puis normalise (somme = 1) |
| 6 | `resoudre` | Enchaîne tout : positif → chemin → extraction de `x` et `y` |
| 7 | `est_equilibre` | Vérifie qu'aucune déviation vers une stratégie pure n'est rentable |

---

## 4. Le prolongement (pour trouver plus d'équilibres)

**Problème** : en partant seulement du point artificiel, chaque `k` donne un équilibre, et certains équilibres ne sont jamais atteints (ex. l'équilibre mixte de la bataille des couples).

**Idée** : les chemins de Lemke–Howson relient les points complètement étiquetés **deux par deux**. Depuis un équilibre déjà trouvé, on peut donc laisser tomber une étiquette et suivre le chemin dans l'autre sens. On arrive :

- soit au point artificiel (on l'ignore),
- soit à un **nouvel équilibre**.

**Fonctions** :

- `prolonger` : repart d'un équilibre et laisse tomber une étiquette `k`
- `tous_les_equilibres` : lance l'algorithme pour tous les `k`, puis explore depuis chaque équilibre trouvé, jusqu'à ne plus rien découvrir de nouveau

| | Sans prolongement | Avec prolongement |
|---|---|---|
| Point de départ | Point artificiel uniquement | Point artificiel + chaque équilibre trouvé |
| Résultat | Au plus m + n équilibres, souvent moins | Plus d'équilibres |

---

## 5. Jeux de test

| Jeu | Taille | Équilibre(s) attendu(s) |
|---|---|---|
| Dilemme du prisonnier | 2×2 | 1 équilibre pur (D, D) |
| Pile ou face | 2×2 | 1 équilibre mixte (1/2, 1/2) |
| Bataille des sexes | 2×2 | 2 purs + 1 mixte (2/3, 1/3) / (1/3, 2/3) |
| Pierre-feuille-ciseaux | 3×3 | 1 équilibre mixte (1/3, 1/3, 1/3) |
| Jeu 2×3 | 2×3 | 1 équilibre mixte |
| Jeux aléatoires | 4×4, 5×3, 6×7 | Variable, vérifiés avec `est_equilibre` |

---

## 6. Limites

- Lemke–Howson trouve **au moins un** équilibre, mais pas forcément **tous**. Le prolongement en trouve davantage, sans garantie d'exhaustivité.
- Sur un jeu **dégénéré** (égalités dans les gains), le pivot peut boucler sans règle lexicographique.
- Les calculs en flottants imposent une tolérance (`EPS`, `tol`) pour les comparaisons.

---

## 7. Utilisation

```bash
python lemke-howson.py
```

Le programme affiche, pour chaque jeu de test :

- l'équilibre trouvé pour chaque étiquette `k`, avec le verdict ÉCHEC si cela echoue,
- le nombre d'équilibres différents trouvés,
- la liste des équilibres obtenus avec prolongement, avec les gains espérés.