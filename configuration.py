
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

# Paramètres communs
L = 20 # dimensions en metres
N = 5 # nombre de capteurs
R = 5 # rayon d'un capteur
PAS = 2 # espacement entre positions candidates

# Positions candidates : cercles entièrement dans la forêt
positions = [
    (x, y)
    for x in range(R, L - R + 1, PAS)
    for y in range(R, L - R + 1, PAS)
]

M = len(positions)

def aire_intersection(p1, p2):
    """Aire d'intersection entre deux cercles de rayon R."""
    d = math.dist(p1, p2)

    if d >= 2 * R:
        return 0.0

    return (
        2 * R**2 * math.acos(d / (2 * R))
        - 0.5 * d * math.sqrt(max(0, 4 * R**2 - d**2))
    )

# Coûts précalculés pour toutes les paires
couts = {}

for i in range(M):
    for j in range(i + 1, M):
        aire = aire_intersection(positions[i], positions[j])

        if aire > 1e-9:
            couts[(i, j)] = aire

def chevauchement_total(indices):
    """Somme des intersections de toutes les paires."""
    total = 0.0

    for a in range(len(indices)):
        for b in range(a + 1, len(indices)):
            i, j = sorted((indices[a], indices[b]))
            total += couts.get((i, j), 0.0)

    return total

def couverture_approximative(indices, resolution=0.1):
    """Estime l'aire de l'union des cercles par échantillonnage."""
    axes = np.arange(
        resolution / 2, L, resolution
    )

    xx, yy = np.meshgrid(axes, axes)
    couvert = np.zeros(xx.shape, dtype=bool)

    for i in indices:
        x, y = positions[i]
        couvert |= (xx - x)**2 + (yy - y)**2 <= R**2

    aire = np.sum(couvert) * resolution**2
    return aire, 100 * aire / (L**2)

def afficher_solution(indices, methode):
    """Affiche la disposition des capteurs."""
    fig, ax = plt.subplots(figsize=(7, 7))

    ax.set_xlim(0, L)
    ax.set_ylim(0, L)
    ax.set_aspect("equal")
    ax.set_title(f"Placement des capteurs - {methode}")

    ax.set_xlabel("Position X (m)")
    ax.set_ylabel("Position Y (m)")
    ax.grid(True, alpha=0.3)

    for k, i in enumerate(indices, start=1):
        x, y = positions[i]

        cercle = Circle(
            (x, y),
            R,
            facecolor="skyblue",
            edgecolor="blue",
            alpha=0.25
        )

        ax.add_patch(cercle)
        ax.plot(x, y, "ro")
        ax.annotate(
            str(k), (x, y),
            xytext=(4, 4),
            textcoords="offset points"
        )

    plt.tight_layout()
    plt.show()

def afficher_resultats(indices, methode, temps):
    """Affiche les métriques de la solution."""
    chevauchement = chevauchement_total(indices)
    aire, pourcentage = couverture_approximative(indices)

    print(f"\nMéthode : {methode}")
    print(f"Temps d'exécution : {temps:.4f} s")
    print(f"Nombre de capteurs : {len(indices)}")
    print(f"Chevauchement total : {chevauchement:.4f} m²")
    print(f"Aire couverte estimée : {aire:.4f} m²")
    print(f"Couverture de la forêt : {pourcentage:.2f} %")

    for k, i in enumerate(indices, start=1):
        print(f"Capteur {k} : {positions[i]}")

    afficher_solution(indices, methode)
