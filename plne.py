
import time
import pulp

from configuration import (
    N, M, positions, couts,
    afficher_resultats
)

# --------------------------------------------------
# 1. CRÉATION DU MODÈLE
# --------------------------------------------------

modele = pulp.LpProblem(
    "Placement_Capteurs",
    pulp.LpMinimize
)

# --------------------------------------------------
# 2. VARIABLES DE DÉCISION
# --------------------------------------------------

# X_i = 1 si un capteur est placé à la position i
X = {
    i: pulp.LpVariable(
        f"X_{i}",
        cat=pulp.LpBinary
    )
    for i in range(M)
}

# Z_ij = 1 si les deux positions sont occupées
Z = {
    (i, j): pulp.LpVariable(
        f"Z_{i}_{j}",
        cat=pulp.LpBinary
    )
    for (i, j) in couts
}

# --------------------------------------------------
# 3. FONCTION OBJECTIF
# --------------------------------------------------

modele += pulp.lpSum(
    aire * Z[i, j]
    for (i, j), aire in couts.items()
), "Chevauchement_Total"

# --------------------------------------------------
# 4. CONTRAINTES
# --------------------------------------------------

# Placer exactement N capteurs
modele += (
    pulp.lpSum(X[i] for i in range(M)) == N,
    "Nombre_Capteurs"
)

# Linéarisation du produit X_i * X_j
for (i, j) in couts:

    modele += (
        Z[i, j] <= X[i],
        f"Linearisation_1_{i}_{j}"
    )

    modele += (
        Z[i, j] <= X[j],
        f"Linearisation_2_{i}_{j}"
    )

    modele += (
        Z[i, j] >= X[i] + X[j] - 1,
        f"Linearisation_3_{i}_{j}"
    )

# --------------------------------------------------
# 5. RÉSOLUTION PLNE
# --------------------------------------------------

print("Résolution avec PLNE...")
print("Positions candidates :", M)
print("Variables X :", len(X))
print("Variables Z :", len(Z))

debut = time.perf_counter()

modele.solve(
    pulp.PULP_CBC_CMD(msg=False)
)

temps = time.perf_counter() - debut

# --------------------------------------------------
# 6. VÉRIFICATION DU STATUT
# --------------------------------------------------

statut = pulp.LpStatus[modele.status]

print("\nStatut :", statut)

if statut != "Optimal":
    raise RuntimeError(
        f"Résolution non optimale : {statut}"
    )

# --------------------------------------------------
# 7. EXTRACTION DES POSITIONS
# --------------------------------------------------

indices = [
    i for i in range(M)
    if pulp.value(X[i]) > 0.5
]

# --------------------------------------------------
# 8. AFFICHAGE DES RÉSULTATS
# --------------------------------------------------

print(
    "Valeur de la fonction objectif :",
    pulp.value(modele.objective)
)

afficher_resultats(
    indices,
    "PLNE (PuLP / CBC)",
    temps
)
