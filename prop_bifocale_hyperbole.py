import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# Paramètres de l'hyperbole x²/a² − y²/b² = 1
a, b = 3, 2
c = np.sqrt(a**2 + b**2)
F1, F2 = np.array([-c, 0.0]), np.array([c, 0.0])

# Courbe (paramétrage x = ±a·cosh(t), y = b·sinh(t))
t_courbe = np.linspace(-2, 2, 400)
x_droite, x_gauche = a * np.cosh(t_courbe), -a * np.cosh(t_courbe)
y_courbe = b * np.sinh(t_courbe)

fig, ax = plt.subplots(figsize=(8, 6))
ax.plot(x_droite, y_courbe, color="#7F77DD", lw=2)
ax.plot(x_gauche, y_courbe, color="#7F77DD", lw=2)

# Asymptotes y = ±(b/a)·x
x_asym = np.array([-9, 9])
for pente in (b / a, -b / a):
    ax.plot(x_asym, pente * x_asym, "--", color="#D85A30", lw=1)

# Foyers et axes
ax.plot([F1[0], F2[0]], [0, 0], "o", color="#EF9F27", ms=7)
ax.text(F1[0], -0.5, "F₁", ha="center")
ax.text(F2[0], -0.5, "F₂", ha="center")
ax.axhline(0, color="gray", lw=0.5)
ax.axvline(0, color="gray", lw=0.5)

# Éléments animés : point M, segments MF₁ et MF₂, texte des distances
(point_M,) = ax.plot([], [], "o", color="#D85A30", ms=9)
(seg_F1,) = ax.plot([], [], color="#1D9E75", lw=2)
(seg_F2,) = ax.plot([], [], color="#D85A30", lw=2)
texte = ax.text(
    0.02, 0.97, "", transform=ax.transAxes, va="top",
    family="monospace", fontsize=11,
    bbox=dict(boxstyle="round", facecolor="white", alpha=0.85),
)

ax.set_xlim(-9, 9)
ax.set_ylim(-6, 6)
ax.set_aspect("equal")
ax.set_title(f"Hyperbole x²/{a**2} − y²/{b**2} = 1 : MF₁ − MF₂ = 2a = {2 * a}")

N_IMAGES = 200  # nombre d'images pour un aller-retour complet


def mise_a_jour(i):
    # M fait des allers-retours sur la branche de droite
    t = 1.8 * np.sin(2 * np.pi * i / N_IMAGES)
    M = np.array([a * np.cosh(t), b * np.sinh(t)])

    d1 = np.linalg.norm(M - F1)
    d2 = np.linalg.norm(M - F2)

    point_M.set_data([M[0]], [M[1]])
    seg_F1.set_data([F1[0], M[0]], [F1[1], M[1]])
    seg_F2.set_data([F2[0], M[0]], [F2[1], M[1]])
    texte.set_text(f"MF₁      = {d1:5.2f}\nMF₂      = {d2:5.2f}\nMF₁ − MF₂ = {d1 - d2:5.2f}")
    return point_M, seg_F1, seg_F2, texte


anim = FuncAnimation(fig, mise_a_jour, frames=N_IMAGES, interval=30, blit=True)

# Décommente pour enregistrer en GIF (nécessite pillow : pip install pillow)
# anim.save("hyperbole.gif", writer="pillow", fps=30)

import matplotlib
print(matplotlib.get_backend()) # si affiche "agg" aucune fenêtre ne peut s'ouvrir

plt.show()