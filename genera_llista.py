"""Genera data/paraules.txt a partir del diccionari arrel de Softcatala.

Us:  py genera_llista.py "C:/ruta/a/catalan-dict-tools/diccionari-arrel"
Sortida: data/paraules.txt amb linies  paraula<TAB>tipus
Tipus: lema (nom/adjectiu masculi o infinitiu), fem (femeni), part (participi),
       adv (adverbi), altre (preposicio, conjuncio, interjeccio)
"""
import os
import re
import sys
import unicodedata

FONTS_DUBTOSES = ("dsalut", "termcat", "sigla", "simbol", "data", "esadir",
                  "english", "wiki", "viquipedia", "jané", "avl", "dnv")


def normalitza(paraula):
    p = paraula.lower().replace("ç", "@")
    p = "".join(c for c in unicodedata.normalize("NFD", p)
                if not unicodedata.combining(c))
    return p.replace("@", "ç")


def valida(p):
    """Nomes minuscules, sense numeros, guionets, apostrofs ni l.l"""
    return p.islower() and p.isalpha()


def parseja(linia):
    """Retorna (formes, categories, fonts) o None."""
    if not linia.strip() or linia.startswith("#") or "=" not in linia:
        return None
    esq, dreta = linia.split("=", 1)
    esq = re.sub(r"\[[^\]]*\]", "", esq)          # treu [pl. ...] i [sup. ...]
    formes = [re.sub(r"_\d+$", "", t) for t in esq.split()]
    m = re.search(r"categories:\s*([A-Z]+)", dreta)
    cat = m.group(1) if m else ""
    fonts = dreta.lower()
    return formes, cat, fonts


def llegeix_noms_adjectius(ruta, es_adjectiu, sortida):
    descartades = 0
    with open(ruta, encoding="utf-8") as f:
        for linia in f:
            r = parseja(linia.rstrip("\n"))
            if not r:
                continue
            formes, cat, fonts = r
            if any(x in fonts for x in FONTS_DUBTOSES):
                descartades += 1
                continue
            if "P" in cat and "S" not in cat and not es_adjectiu:
                continue                         # noms nomes en plural
            masc = formes[0]
            fem = None
            if len(formes) >= 2 and not formes[1].startswith("-") \
                    and (es_adjectiu or ("M" in cat and "F" in cat)):
                fem = formes[1]
            if len(formes) > 2 and not es_adjectiu:
                continue                         # locucions i similars
            if valida(masc):
                sortida.setdefault(normalitza(masc), (masc, "lema"))
            if fem and valida(fem):
                sortida.setdefault(normalitza(fem), (fem, "fem"))
    return descartades


def llegeix_verbs(dir_arrel, sortida):
    models = {}
    for nom in os.listdir(os.path.join(dir_arrel, "models-verbals")):
        regles = []
        with open(os.path.join(dir_arrel, "models-verbals", nom),
                  encoding="utf-8") as f:
            for l in f:
                l = l.split("#")[0].split()
                if len(l) == 4:
                    regles.append(l)
        models[nom[:-len(".model")]] = regles

    with open(os.path.join(dir_arrel, "verbs-fdic.txt"), encoding="utf-8") as f:
        for linia in f:
            r = parseja(linia.rstrip("\n"))
            if not r:
                continue
            formes, cat, fonts = r
            lema = formes[0]
            mm = re.search(r"model:\s*([^;\s]+)", linia)
            if not valida(lema):
                continue
            sortida.setdefault(normalitza(lema), (lema, "lema"))
            if not mm or mm.group(1) not in models:
                continue
            for a, b, fi, tag in models[mm.group(1)]:
                if tag not in ("VMP00SM0", "VMP00SF0"):
                    continue
                if not lema.endswith(fi):
                    continue
                arrel = lema[:len(lema) - len(a)] if a != "0" else lema
                forma = arrel + ("" if b == "0" else b)
                if valida(forma):
                    sortida.setdefault(normalitza(forma), (forma, "part"))


def llegeix_resta(dir_arrel, sortida):
    for nom, tipus_ok in (("adverbis-lt.txt", ("RG",)),
                          ("adverbis-ment-lt.txt", ("RG",)),
                          ("resta-lt.txt", ("SP", "CC", "CS", "I"))):
        with open(os.path.join(dir_arrel, nom), encoding="utf-8") as f:
            for l in f:
                if l.startswith("#") or "extrets de corpus" in l:
                    continue
                t = l.split("#")[0].split()
                if len(t) < 3 or not valida(t[0]):
                    continue
                if any(t[2].startswith(x) for x in tipus_ok):
                    sortida.setdefault(normalitza(t[0]), (t[0], "adv" if t[2] == "RG" else "altre"))


if __name__ == "__main__":
    dir_arrel = sys.argv[1]
    sortida = {}
    d1 = llegeix_noms_adjectius(os.path.join(dir_arrel, "noms-fdic.txt"), False, sortida)
    d2 = llegeix_noms_adjectius(os.path.join(dir_arrel, "adjectius-fdic.txt"), True, sortida)
    llegeix_verbs(dir_arrel, sortida)
    llegeix_resta(dir_arrel, sortida)
    os.makedirs("data", exist_ok=True)
    with open("data/paraules.txt", "w", encoding="utf-8") as f:
        for n in sorted(sortida):
            orig, tipus = sortida[n]
            if len(n) >= 3:
                f.write(f"{n}\t{orig}\t{tipus}\n")
    from collections import Counter
    c = Counter(t for _, t in sortida.values())
    print("Entrades descartades per font dubtosa:", d1 + d2)
    print("Total:", len(sortida), dict(c))