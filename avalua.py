"""Compara la sortida del resolutor amb les solucions reals del joc.

Ús:  py avalua.py d aiqrtu solucio.txt [--participis]
solucio.txt: les solucions copiades del joc, una per línia (admet "x o x").
"""
import sys
from paraulogic import carrega_paraules, resol, normalitza

args = [a for a in sys.argv[1:] if not a.startswith("--")]
central, voltant, fitxer = normalitza(args[0]), normalitza(args[1]), args[2]

reals = set()
for l in open(fitxer, encoding="utf-8"):
    for part in l.strip().split(" o "):
        if part.strip() and "-" not in part:
            reals.add(normalitza(part.strip()))

meves = {normalitza(p) for _, p in resol(central, voltant,
                                         carrega_paraules("--participis" in sys.argv))}

print("Sobren (jo les dono, el joc no):", sorted(meves - reals))
print()
print("Falten (el joc les accepta, jo no):", sorted(reals - meves))
print()
ok = len(meves & reals)
print(f"{ok} encertades de {len(reals)} reals | {len(meves)} proposades "
      f"| precisió {100 * ok / max(len(meves), 1):.0f}% | cobertura {100 * ok / max(len(reals), 1):.0f}%")