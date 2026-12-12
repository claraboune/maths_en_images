"""
Trace une fonction ou une courbe à partir de son équation, et affiche
l'équation (en notation mathématique) sur le graphe.

Exemples :
    python tracer_equation.py "1/x"
    python tracer_equation.py "y = sin(x)/x" --xmin -20 --xmax 20
    python tracer_equation.py "x^2/9 - y^2/4 = 1"          (hyperbole)
    python tracer_equation.py "x^2 + y^2 = 4"              (cercle)
    python tracer_equation.py "1/x" --sortie inverse.png   (nomme le fichier enregistré)
    python tracer_equation.py                              (l'équation est demandée)

Installation :  pip install numpy matplotlib sympy
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

x, y = sp.symbols("x y", real=True)
LOCAL = {"x": x, "y": y, "e": sp.E}
TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
COULEUR = "#7F77DD"

# Dossier où les graphes sont enregistrés.
# Par défaut : un dossier "graphes" à côté de ce script.
# Exemples : Path("images")   ou   Path("C:/Users/moi/Documents/graphes")
DOSSIER_SORTIE = Path(__file__).resolve().parent / "graphes"


def analyser(texte):
    """Retourne (type, expression, équation sympy). type = 'explicite' ou 'implicite'."""
    texte = (
        texte.strip()
        .replace("²", "**2").replace("³", "**3")
        .replace("−", "-").replace("×", "*").replace("÷", "/")
    )

    def p(s):
        return parse_expr(s, local_dict=LOCAL, transformations=TRANSFORMS)

    if "=" in texte:
        gauche, droite = (s.strip() for s in texte.split("=", 1))
        if gauche.replace(" ", "").lower() in ("y", "f(x)"):
            expr = p(droite)
            if y not in expr.free_symbols:
                return "explicite", expr, sp.Eq(y, expr)
            return "implicite", y - expr, sp.Eq(y, expr)
        g, d = p(gauche), p(droite)
        return "implicite", g - d, sp.Eq(g, d)

    expr = p(texte)
    if y in expr.free_symbols:  # ex. "x^2 + y^2 - 4" -> on suppose = 0
        return "implicite", expr, sp.Eq(expr, 0)
    return "explicite", expr, sp.Eq(y, expr)


def tracer_explicite(ax, expr, xmin, xmax, ymin, ymax):
    f = sp.lambdify(x, expr, modules=["numpy"])
    xs = np.linspace(xmin, xmax, 4000)
    with np.errstate(all="ignore"):
        ys = np.asarray(f(xs), dtype=complex) * np.ones_like(xs)
    ys = np.where(np.abs(ys.imag) < 1e-9, ys.real, np.nan)  # on ignore le complexe

    valeurs = ys[np.isfinite(ys) & (np.abs(ys) < 1e6)]
    if valeurs.size == 0:
        raise ValueError("La fonction n'a aucune valeur réelle sur cet intervalle.")

    if ymin is None or ymax is None:
        bas, haut = np.percentile(valeurs, [2, 98])
        marge = 0.15 * (haut - bas) if haut > bas else 1.0
        ymin, ymax = bas - marge, haut + marge

    # On coupe le tracé aux discontinuités (ex. 1/x en 0, tan(x))
    saut = np.abs(np.diff(ys)) > (ymax - ymin)
    ys[1:][saut] = np.nan

    ax.plot(xs, ys, lw=2.2, color=COULEUR)
    return ymin, ymax


def tracer_implicite(ax, F, xmin, xmax, ymin, ymax):
    f = sp.lambdify((x, y), F, modules=["numpy"])
    X, Y = np.meshgrid(np.linspace(xmin, xmax, 1500), np.linspace(ymin, ymax, 1500))
    with np.errstate(all="ignore"):
        Z = np.real(f(X, Y)) * np.ones_like(X)
    ax.contour(X, Y, np.ma.masked_invalid(Z), levels=[0], colors=COULEUR, linewidths=2.2)
    ax.set_aspect("equal")


def main():
    parser = argparse.ArgumentParser(description="Trace une fonction à partir de son équation.")
    parser.add_argument("equation", nargs="?", help='ex. "1/x", "y = sin(x)", "x^2/9 - y^2/4 = 1"')
    parser.add_argument("--xmin", type=float, default=-10)
    parser.add_argument("--xmax", type=float, default=10)
    parser.add_argument("--ymin", type=float, default=None)
    parser.add_argument("--ymax", type=float, default=None)
    parser.add_argument("--sortie", default="graphe.png",
                        help="nom du fichier image (rangé dans DOSSIER_SORTIE) ou chemin complet")
    args = parser.parse_args()

    texte = args.equation or input("Équation (ex. 1/x ou x^2/9 - y^2/4 = 1) : ").strip()
    if not texte:
        texte = "x^2/9 - y^2/4 = 1"

    type_courbe, expr, equation = analyser(texte)

    fig, ax = plt.subplots(figsize=(8, 6))
    if type_courbe == "explicite":
        ymin, ymax = tracer_explicite(ax, expr, args.xmin, args.xmax, args.ymin, args.ymax)
    else:
        ymin = args.xmin if args.ymin is None else args.ymin
        ymax = args.xmax if args.ymax is None else args.ymax
        tracer_implicite(ax, expr, args.xmin, args.xmax, ymin, ymax)

    ax.set_xlim(args.xmin, args.xmax)
    ax.set_ylim(ymin, ymax)
    ax.axhline(0, color="gray", lw=0.8)
    ax.axvline(0, color="gray", lw=0.8)
    ax.grid(alpha=0.3)
    ax.set_xlabel("x")
    ax.set_ylabel("y")

    # Équation affichée sur le graphe (LaTeX via sympy, texte brut si non supporté)
    ax.set_title(f"${sp.latex(equation)}$", fontsize=18, pad=14)
    try:
        fig.canvas.draw()
    except Exception:
        ax.set_title(texte, fontsize=16, pad=14)

    chemin = Path(args.sortie)
    if chemin.parent == Path("."):  # simple nom de fichier -> dans DOSSIER_SORTIE
        chemin = DOSSIER_SORTIE / chemin.name
    chemin.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(chemin, dpi=150, bbox_inches="tight")
    print(f"Graphe enregistré : {chemin.resolve()}")
    plt.show()


if __name__ == "__main__":
    main()