# Resolutor del Paraulògic

Programa en Python que, donades les lletres del rusc d'un dia, troba les paraules que compleixen les normes del [Paraulògic](https://www.vilaweb.cat/paraulogic/) (VilaWeb / RodaMots) i les ordena per punts.

No cal instal·lar res: només Python 3.

## Ús

```
py paraulogic.py d aiqrtu
```

El primer argument és la **lletra central** i el segon les **sis lletres de voltant** (sense espais). Retorna les paraules ordenades de més a menys punts, amb el total al final. Els tutis (paraules amb les set lletres) hi surten amb els 10 punts extra inclosos.

Opcions:

- `--participis`: afegeix participis a la sortida. Per defecte no hi són, perquè fan pujar molt els falsos (vegeu els resultats).

## Normes que aplica

- Mínim 3 lletres, es poden repetir, i la lletra central és obligatòria.
- Dels verbs, només infinitius. Dels noms i adjectius, masculí i femení (no plurals).
- Sense noms propis, sigles, guionets, apòstrofs ni l·l.
- Puntuació: 1 punt per 3 lletres, 2 per 4 lletres, 1 per lletra a partir de 5, més 10 pel tuti.

Els accents s'ignoren en comparar amb les lletres del rusc (`diària` coincideix amb `diaria`), però la sortida mostra la paraula amb accents.

## Com funciona

1. Carrega la llista de paraules (`data/paraules.txt`).
2. Es queda amb les que contenen la lletra central i només lletres del rusc.
3. Calcula els punts i ordena.

La part difícil no és l'algorisme, sinó la llista de paraules. El DIEC2, que és el diccionari que fa servir el joc, no es pot descarregar com a llista. Per això la llista es genera a partir del **diccionari arrel de Softcatalà** (`genera_llista.py`), que separa les paraules per categoria gramatical. D'aquesta manera es poden quedar només els infinitius i els femenins i descartar les formes conjugades i els plurals.

`genera_llista.py` també descarta les entrades d'orígens tècnics o poc fiables (diccionari de salut, sigles, símbols...). Només cal executar-lo si es vol regenerar la llista:

```
py genera_llista.py "ruta/a/catalan-dict-tools/diccionari-arrel"
```

## Resultats i limitacions

Es pot comparar la sortida amb les solucions reals del joc:

```
py avalua.py d aiqrtu exemples/solucio-d-aiqrtu.txt
```

Amb el rusc `d` / `aiqrtu` (119 solucions reals):

| | proposades | correctes | falsos | precisió | cobertura |
|---|---|---|---|---|---|
| Només diccionari de formes base (versió inicial) | 157 | 108 | 49 | 69% | 91% |
| Versió actual | 131 | 113 | 18 | 86% | 95% |
| Versió actual + `--participis` | 173 | 118 | 55 | 68% | 99% |

Tingueu present:

- **És una mesura d'un sol dia.** Les xifres poden variar amb altres rusc.
- **No garanteix que totes les paraules siguin vàlides al joc.** La font és Softcatalà, no el DIEC2, i hi ha paraules rares que el diccionari té i el joc no (`quad`, `rudi`, `aduar`...). També en falten algunes que el joc accepta (sobretot participis que el DIEC2 recull com a adjectius).
- Els participis donen pocs encerts i molts falsos, per això són opcionals.

## Estructura

```
paraulogic.py      resolutor (el programa principal)
avalua.py          compara la sortida amb les solucions reals d'un dia
genera_llista.py   genera data/paraules.txt a partir de Softcatalà
data/paraules.txt  llista de paraules (paraula, forma original, tipus)
exemples/          solucions d'un dia concret, per provar avalua.py
```

## Crèdits i llicència de les dades

Les paraules de `data/paraules.txt` deriven del projecte [catalan-dict-tools](https://github.com/Softcatala/catalan-dict-tools) de Softcatalà, que es distribueix amb llicència GPL 2 / LGPL 2.1 (vegeu el repositori original per als detalls). El Paraulògic és un joc de RodaMots publicat per VilaWeb; aquest projecte no hi té cap vinculació oficial.
