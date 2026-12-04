### LEMKE-HOWSON algorithm from scratch

import random
import os
os.system("")

VERT = "\033[92m"
ROUGE = "\033[91m"
CYAN = "\033[96m"
JAUNE = "\033[93m"
GRAS = "\033[1m"
FIN = "\033[0m"


# A matrice des gains du joueur 1
# B celle des gains du joueur 2
def rendre_positif(A, B):
    plus_petit = min(min(ligne) for ligne in A + B)
    if plus_petit > 0:
        decalage = 0
    else:
        decalage = 1 - plus_petit   # pour que la plus petite valeur devienne 1
    A2 = [[a + decalage for a in ligne] for ligne in A]
    B2 = [[b + decalage for b in ligne] for ligne in B]
    return A2, B2, decalage


def construire_tableaux(A, B):
    m = len(A)        # nombre de strategies du joueur 1 (nb lignes)
    n = len(A[0])     # nombre de strategies du joueur 2
    taille = m + n

    P = []
    for j in range(n):
        ligne = [0] * taille + [1]        # on commence avec des 0 et le second membre = 1
        for i in range(m):
            ligne[i] = B[i][j]            # coefficients de x_i
        ligne[m + j] = 1                  # la variable d'écart s_j
        P.append(ligne)
    base_P = [m + j for j in range(n)]    # au depart, les s_j sont dans la base

    Q = []
    for i in range(m):
        ligne = [0] * taille + [1]
        ligne[i] = 1                      # la var d'ecart r_i
        for j in range(n):
            ligne[m + j] = A[i][j]        # coefficients de y_j
        Q.append(ligne)
    base_Q = [i for i in range(m)]        # au depart, les r_i sont dans la base

    return P, base_P, Q, base_Q


def afficher_tableau(nom, T, base):
    print(f"Tableau {nom}")
    for k in range(len(T)):
        print(f"  base = {base[k]} | ", T[k])



'''
# STEP 1 : TEST GAME -> preparation data + construction tableaux

if __name__ == "__main__":
    # dilemme du prisonnier
    A = [[3, 0],
         [5, 1]]
    B = [[3, 5],
         [0, 1]]

    A2, B2, decalage = rendre_positif(A, B)
    print("Décalage :", decalage)
    print("A =", A2)
    print("B =", B2)

    P, base_P, Q, base_Q = construire_tableaux(A2, B2)
    afficher_tableau("P", P, base_P)
    afficher_tableau("Q", Q, base_Q)
'''



EPS = 1e-9   # tolerance pour comparer des nombres decimaux à 0


def pivoter(T, base, col):
    ligne_pivot = None
    meilleur_ratio = None
    for r in range(len(T)):
        coef = T[r][col]
        if coef > EPS:
            ratio = T[r][-1] / coef
            if meilleur_ratio is None or ratio < meilleur_ratio - EPS:
                meilleur_ratio = ratio
                ligne_pivot = r

    if ligne_pivot is None:
        raise ValueError("Aucune ligne ne convient pour le pivot.")

    p = T[ligne_pivot][col]
    # normalisation
    T[ligne_pivot] = [v / p for v in T[ligne_pivot]]
    for r in range(len(T)):
        if r != ligne_pivot:
            facteur = T[r][col]
            T[r] = [T[r][c] - facteur * T[ligne_pivot][c] for c in range(len(T[r]))]

    sortant = base[ligne_pivot]    # l'etiquette qui part
    base[ligne_pivot] = col        # la nouvelle var de base
    return sortant


def lemke_howson(A, B, k):
    m = len(A)
    P, base_P, Q, base_Q = construire_tableaux(A, B)

    chemin = []          # etiquettes qui sortent, ordonnees
    entrant = k          # celles qui entrent

    if k < m:
        en_cours = "P"
    else:
        en_cours = "Q"

    while True:
        if en_cours == "P":
            sortant = pivoter(P, base_P, entrant)
            en_cours = "Q"          # le prochain pivot sera dans l'autre tableau
        else:
            sortant = pivoter(Q, base_Q, entrant)
            en_cours = "P"

        chemin.append(sortant)

        if sortant == k:            # on a retrouve l'etiquette k : end
            break
        entrant = sortant           # sinon, l'etiquette sortie entre dans l'autre tableau

    return P, base_P, Q, base_Q, chemin


'''
# STEP 2 TEST GAME -> le pivot + chemin de Lemke-Howson
# ------------------ test ------------------
if __name__ == "__main__":
    # dilemme du prisonnier
    A = [[3, 0],
         [5, 1]]
    B = [[3, 5],
         [0, 1]]

    A2, B2, decalage = rendre_positif(A, B)

    for k in range(len(A2) + len(A2[0])):
        P, base_P, Q, base_Q, chemin = lemke_howson(A2, B2, k)
        print(f"--- On laisse tomber l'étiquette {k} ---")
        print("Étiquettes sorties :", chemin)
        afficher_tableau("P", P, base_P)
        afficher_tableau("Q", Q, base_Q)

'''



def extraire_strategie(T, base, debut, taille):
    v = [0.0] * taille
    for r in range(len(T)):
        etiquette = base[r]
        if debut <= etiquette < debut + taille:
            v[etiquette - debut] = T[r][-1]
    somme = sum(v)
    return [valeur / somme for valeur in v]


def resoudre(A, B, k=0):
    m = len(A)
    n = len(A[0])
    A2, B2, _ = rendre_positif(A, B)
    P, base_P, Q, base_Q, chemin = lemke_howson(A2, B2, k)
    x = extraire_strategie(P, base_P, 0, m)
    y = extraire_strategie(Q, base_Q, m, n)
    return x, y  # x -> strat joueur 1
                 # y -> strat joueur 2


def gains(A, B, x, y):
    #gain espere de chaque joueur : x^T A y et x^T B y
    m, n = len(A), len(A[0])
    g1 = sum(x[i] * A[i][j] * y[j] for i in range(m) for j in range(n))
    g2 = sum(x[i] * B[i][j] * y[j] for i in range(m) for j in range(n))
    return g1, g2  # g1-> gain espere du joueur 1
                   # g2 -> gain espere du joueur 2


def est_equilibre(A, B, x, y, tol=1e-7):
    m, n = len(A), len(A[0])
    g1, g2 = gains(A, B, x, y)
    for i in range(m):
        if sum(A[i][j] * y[j] for j in range(n)) > g1 + tol:
            return False
    for j in range(n):
        if sum(x[i] * B[i][j] for i in range(m)) > g2 + tol:
            return False
    return True



def prolonger(P, base_P, Q, base_Q, k):
    P = [l[:] for l in P]          # copies, pour ne pas modif l'original
    Q = [l[:] for l in Q]
    base_P, base_Q = base_P[:], base_Q[:]
    
    en_cours = "Q" if k in base_P else "P"
    entrant = k
    while True:
        if en_cours == "P":
            sortant = pivoter(P, base_P, entrant)
            en_cours = "Q"
        else:
            sortant = pivoter(Q, base_Q, entrant)
            en_cours = "P"
        if sortant == k:
            break
        entrant = sortant
    return P, base_P, Q, base_Q


def tous_les_equilibres(A, B):
    m, n = len(A), len(A[0])
    A2, B2, _ = rendre_positif(A, B)
    connus = {}         # dict des equilibres deja trouves
    a_explorer = []     # liste des equilibres nouvellement trouves

    def enregistrer(P, bP, Q, bQ):
        if all(e >= m for e in bP):
            return
        x = extraire_strategie(P, bP, 0, m)
        y = extraire_strategie(Q, bQ, m, n)
        # une cle qui contient les 2 strategies
        cle = (tuple(round(v, 6) for v in x), tuple(round(v, 6) for v in y))
        if cle not in connus:
            connus[cle] = (x, y)
            a_explorer.append((P, bP, Q, bQ))

    for k in range(m + n):
        P, bP, Q, bQ, _ = lemke_howson(A2, B2, k)
        enregistrer(P, bP, Q, bQ)

    while a_explorer:
        P, bP, Q, bQ = a_explorer.pop()
        # .POP -> recup dernier element liste, le supp et le retourne
        for k in range(m + n):
            enregistrer(*prolonger(P, bP, Q, bQ, k))

    return list(connus.values()) # get only values, no keys



def tester(nom, A, B):
    print(f"\n{GRAS}{JAUNE}=== {nom} ==={FIN}")
    trouves = set()
    tout_ok = True
    for k in range(len(A) + len(A[0])):
        x, y = resoudre(A, B, k)
        x = [round(v, 4) for v in x]
        y = [round(v, 4) for v in y]
        ok = est_equilibre(A, B, x, y, tol=1e-3)
        if not ok:
            tout_ok = False
        trouves.add((tuple(x), tuple(y)))
        verdict = f"{VERT}{FIN}" if ok else f"{ROUGE}ÉCHEC{FIN}"
        print(f"  k={k:<2} x={CYAN}{x}{FIN}  y={CYAN}{y}{FIN}  {verdict}")

    couleur = VERT if tout_ok else ROUGE
    print(f"  {couleur}→ {len(trouves)} équilibre(s) différent(s) trouvé(s)"
          f"{'' if tout_ok else ' , ATTENTION : au moins un échec'}{FIN}")
    # display les equilibres de nash trouves
    print(f"  {GRAS}Tous les équilibres (Lemke-Howson prolongé) :{FIN}")
    for (x, y) in tous_les_equilibres(A, B):
        g1, g2 = gains(A, B, x, y)
        print(f"    x={CYAN}{[round(v, 4) for v in x]}{FIN}  "
              f"y={CYAN}{[round(v, 4) for v in y]}{FIN}  "
              f"gains=({g1:.3f}, {g2:.3f})")





######################  tests
if __name__ == "__main__":
    # 1) dilemme du prisonnier (equilibre unique)
    tester("Dilemme du prisonnier",
           [[3, 0], [5, 1]],
           [[3, 5], [0, 1]])

    # 2) pile ou face (equilibre mixte unique : 1/2, 1/2)
    tester("Pile ou face",
           [[1, -1], [-1, 1]],
           [[-1, 1], [1, -1]])

    # 3) bataille des sexes (2 equilibres purs + 1 mixte)
    tester("Bataille des sexes",
           [[2, 0], [0, 1]],
           [[1, 0], [0, 2]])

    # 4) pierre-papier-ciseaux (3x3, equilibre mixte : 1/3, 1/3, 1/3)
    tester("Pierre-papier-ciseaux",
           [[0, -1, 1], [1, 0, -1], [-1, 1, 0]],
           [[0, 1, -1], [-1, 0, 1], [1, -1, 0]])

    # 5) jeu non carre : 2 strategies contre 3
    tester("Jeu 2x3",
           [[3, 1, 2], [0, 4, 1]],
           [[2, 3, 0], [1, 0, 4]])

    # 6) jeux alaetoires de taille quelconque
    random.seed(1)
    for (m, n) in [(4, 4), (5, 3), (6, 7)]:
        A = [[random.randint(-5, 9) for _ in range(n)] for _ in range(m)]
        B = [[random.randint(-5, 9) for _ in range(n)] for _ in range(m)]
        tester(f"Jeu aléatoire {m}x{n}", A, B)