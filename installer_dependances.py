"""
Installe toutes les bibliothèques listées dans requirements.txt.

Utilisation :  python installer_dependances.py
(à lancer avec le même Python que celui qui exécute tes scripts)
"""

import subprocess
import sys
from pathlib import Path

FICHIER = Path(__file__).with_name("requirements.txt")


def main():
    if not FICHIER.exists():
        sys.exit(f"Fichier introuvable : {FICHIER}")

    print(f"Python utilisé : {sys.executable}")
    print(f"Installation des bibliothèques de {FICHIER.name}...\n")

    resultat = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", str(FICHIER)]
    )

    if resultat.returncode == 0:
        print("\nTout est installé. Tu peux lancer tes scripts.")
    else:
        print(
            "\nL'installation a échoué. Si le message parle de "
            "'externally-managed-environment', crée un environnement virtuel :\n"
            "    python3 -m venv .venv\n"
            "    source .venv/bin/activate      (Windows : .venv\\Scripts\\activate)\n"
            "    python installer_dependances.py"
        )
        sys.exit(resultat.returncode)


if __name__ == "__main__":
    main()