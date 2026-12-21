# Prevoditelj za podskup jezika C (ppjC)

Projekt iz kolegija **Prevođenje programskih jezika** (FER, Sveučilište u Zagrebu), teža inačica laboratorijskih vježbi. Izrađujemo ga u paru.

Cilj je jezični procesor, napisan od nule u Pythonu, koji programe u podskupu jezika C (ppjC) prevodi u mnemonički kod procesora FRISC. Procesor se gradi u četiri faze:

1. **Generator leksičkog analizatora** – iz specifikacije regularnih izraza gradi ε-NKA i generira leksički analizator sa stanjima i oporavkom od pogrešaka.
2. **Generator LR(1) sintaksnog analizatora** – iz gramatike gradi LR(1) tablice i generira sintaksni analizator koji ispisuje generativno stablo i oporavlja se od pogrešaka.
3. **Semantički analizator** – obilazi generativno stablo, vodi tablicu znakova s djelokrugom te provjerava tipove, deklaracije i pozive funkcija.
4. **Generator koda** – provjereno stablo prevodi u FRISC asembler.

## Status

| Faza | Status |
|---|---|
| 1. Generator leksičkog analizatora (`GLA.py`, `analizator/LA.py`) | ✅ gotovo, prolazi sve službene testove |
| 2. Generator sintaksnog analizatora (`GSA.py`, `analizator/SA.py`) | ✅ gotovo, prolazi sve službene testove |
| 3. Semantički analizator | ⏳ u izradi |
| 4. Generator koda (FRISC) | ⏳ u izradi |

## Što je dosad napravljeno

### Leksička analiza
- Parsiranje `.lan` specifikacije: regularne definicije, stanja leksičkog analizatora, leksičke jedinke i pravila s akcijama (`NOVI_REDAK`, `UDJI_U_STANJE`, `VRATI_SE`, `-`).
- Pretvorba regularnih izraza u ε-NKA.
- Generirani analizator simulira ε-NKA, bira najdulji prefiks (a kod jednake duljine pravilo navedeno prvo) i oporavlja se od pogrešaka odbacivanjem znaka.
- Ispis uniformnih znakova u obliku `ZNAK REDAK TEKST`.

### Sintaksna analiza
- Parsiranje `.san` specifikacije: nezavršni i završni znakovi, sinkronizacijski znakovi i produkcije.
- Proširenje gramatike novim početnim znakom, izračun praznih znakova i skupova ZAPOČINJE.
- Izgradnja ε-NKA LR(1) stavki i pretvorba u DKA (691 stanje za gramatiku `simplePpjLang`).
- Izgradnja tablica Akcija (Pomakni, Reduciraj, Prihvati) i NovoStanje, uz razrješavanje konflikata Pomakni/Reduciraj i Reduciraj/Reduciraj.
- Generirani analizator ispisuje generativno stablo i oporavlja se od pogrešaka pomoću sinkronizacijskih znakova.

## Struktura

```
GLA.py              generator leksičkog analizatora
GSA.py              generator sintaksnog analizatora
analizator/
  LA.py             leksički analizator (čita tablica.pkl)
  SA.py             sintaksni analizator (čita tablica_sa.pkl)
materijali/         ulazne specifikacije i testni primjeri
  integration/      integracijski testovi za leksičku analizu
```

## Pokretanje

Potreban je Python 3, bez vanjskih biblioteka. Svi programi čitaju sa standardnog ulaza i pišu na standardni izlaz.

```bash
# Leksička analiza
python3 GLA.py < materijali/integration/minusLang.lan
python3 analizator/LA.py < materijali/integration/minusLang.in

# Sintaksna analiza (ulaz je izlaz leksičkog analizatora)
python3 GSA.py < materijali/minusLang.san
python3 analizator/SA.py < materijali/minusLang.in
```

Generatori spremaju tablice u `analizator/tablica.pkl` i `analizator/tablica_sa.pkl`, a analizatori ih učitavaju. Izlaz se može usporediti s očekivanim:

```bash
python3 analizator/SA.py < materijali/minusLang.in | diff - materijali/minusLang.out
```
