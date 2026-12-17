"""Resolutor del Paraulògic.

Ús:
    py paraulogic.py d aiqrtu                 (central primer, després les 6 de voltant)
    py paraulogic.py d aiqrtu --participis    (afegeix participis: surten molts falsos)
"""
import os
import sys
import unicodedata

RUTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "paraules.txt")
TIPUS_BASE = {"lema", "fem", "adv", "altre"}


def normalitza(paraula):
    """Treu els accents (però conserva la ç)."""
    p = paraula.lower().replace("ç", "@")
    p = "".join(c for c in unicodedata.normalize("NFD", p)
                if not unicodedata.combining(c))
    return p.replace("@", "ç")


def carrega_paraules(participis=False, ruta=RUTA):
    """Retorna {paraula_sense_accents: paraula_original}."""
    tipus = TIPUS_BASE | ({"part"} if participis else set())
    paraules = {}
    with open(ruta, encoding="utf-8") as f:
        for linia in f:
            n, orig, t = linia.rstrip("\n").split("\t")
            if t in tipus:
                paraules.setdefault(n, orig)
    return paraules


def punts(p, lletres):
    n = len(p)
    pts = 1 if n == 3 else 2 if n == 4 else n
    if set(p) == lletres:  # tuti
        pts += 10
    return pts


def resol(central, voltant, paraules):
    lletres = set(central) | set(voltant)
    trobades = [(punts(n, lletres), orig)
                for n, orig in paraules.items()
                if central in n and set(n) <= lletres]
    return sorted(trobades, key=lambda x: (-x[0], x[1]))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    central, voltant = normalitza(args[0]), normalitza(args[1])
    resultat = resol(central, voltant, carrega_paraules("--participis" in sys.argv))
    for pts, paraula in resultat:
        print(f"{pts:>3}  {paraula}")
    print(f"\n{len(resultat)} paraules, {sum(p for p, _ in resultat)} punts")