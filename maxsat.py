
import time

from pysat.formula import WCNF
from pysat.card import CardEnc, EncType
from pysat.examples.rc2 import RC2

from configuration import (
    N, M, positions, couts,
    afficher_resultats
)

# Facteur de conversion des coûts réels en entiers
ECHELLE = 1

# Formule Weighted CNF
wcnf = WCNF()

# Variables booléennes :
# X_i = i + 1
variables = list(range(1, M + 1))

# --------------------------------------------------
# 1. CONTRAINTES DURES
# --------------------------------------------------

# Placer exactement N capteurs
contrainte_nombre = CardEnc.equals(
    lits=variables,
    bound=N,
    encoding=EncType.seqcounter
)

for clause in contrainte_nombre.clauses:
    wcnf.append(clause)

# --------------------------------------------------
# 2. CONTRAINTES SOUPLES
# --------------------------------------------------

# Pénaliser les chevauchements entre capteurs
for (i, j), aire in couts.items():

    poids = round(aire * ECHELLE)

    if poids > 0:
        # Clause : NON X_i OU NON X_j
        clause = [-(i + 1), -(j + 1)]

        wcnf.append(
            clause,
            weight=poids
        )

# --------------------------------------------------
# 3. RÉSOLUTION MAXSAT
# --------------------------------------------------

print("Résolution avec MaxSAT...")
print("Positions candidates :", M)
print("Clauses dures :", len(wcnf.hard))
print("Clauses souples :", len(wcnf.soft))

debut = time.perf_counter()

with RC2(wcnf) as solveur:
    modele = solveur.compute()

    if modele is None:
        raise RuntimeError(
            "Aucune solution admissible trouvée."
        )

    cout_maxsat = solveur.cost

temps = time.perf_counter() - debut

# --------------------------------------------------
# 4. EXTRACTION DES POSITIONS
# --------------------------------------------------

variables_vraies = set(
    v for v in modele if v > 0
)

indices = [
    i for i in range(M)
    if (i + 1) in variables_vraies
]

# --------------------------------------------------
# 5. AFFICHAGE DES RÉSULTATS
# --------------------------------------------------

print("\nStatut : OPTIMAL")
print(
    "Coût MaxSAT pondéré :",
    cout_maxsat
)

print(
    "Coût MaxSAT approximatif en m² :",
    cout_maxsat / ECHELLE
)

afficher_resultats(
    indices,
    "MaxSAT (RC2)",
    temps
)
