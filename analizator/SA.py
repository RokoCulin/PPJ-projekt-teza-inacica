import pickle
import sys 
sys.setrecursionlimit(10000) 
import os

mapa = os.path.dirname(os.path.abspath(__file__))
put = os.path.join(mapa, "tablica_sa.pkl")
with open(put, "rb") as datoteka:
    tablice = pickle.load(datoteka)

tablica_akcija = {}
for el in tablice["akcija"]:
    s = el["stanje"]
    z = el["znak"]
    a = el["akcija"]
    vrsta, broj = a.split("(")
    broj = broj.rstrip(")")
    if broj:
        broj = int(broj)
    else:
        broj = None
    tablica_akcija[(s, z)] = (vrsta, broj)

tablica_novo_stanje = {}
for el in tablice["novo_stanje"]:
    s = el["stanje"]
    z = el["znak"]
    a = el["akcija"]
    vrsta, broj = a.split("(")
    broj = broj.rstrip(")")
    broj = int(broj)
    tablica_novo_stanje[(s, z)] = broj

produkcije = tablice["produkcije"]
sinkronizacijski = set(tablice["sinkronizacijski_znakovi"])

ulazni_podatci = sys.stdin.read()
ulazni_podatci = ulazni_podatci.rstrip()
ulazni_podatci = ulazni_podatci.splitlines()
ulaz = []
for redak in ulazni_podatci:
    if redak.strip() == "":
        continue
    znak = redak.split(" ",1)[0]
    ulaz.append((znak, redak))
ulaz.append(("⊥","⊥"))

stog = [(0, None)]
i = 0
korijen = None
while True:
    stanje = stog[-1][0]
    znak = ulaz[i][0]
    akcija = tablica_akcija.get((stanje, znak))
    if akcija is None:
        while ulaz[i][0] not in sinkronizacijski and ulaz[i][0] != '⊥':
            i += 1    
        if ulaz[i][0] == '⊥':
            break
        sinkro = ulaz[i][0]
        while stog and (stog[-1][0], sinkro) not in tablica_akcija:
            stog.pop()
        if not stog:
            break
        continue
    vrsta, broj = akcija
    if vrsta == "Pomakni":
        oznaka = ulaz[i][1]
        list_cvor = (oznaka,[])
        stog.append((broj, list_cvor))
        i += 1
    elif vrsta == "Reduciraj":
        lijeva = produkcije[broj]["lijeva_strana"]
        n = len(produkcije[broj]["desna_strana"])
        djeca = []
        for _ in range(n):
            a, b = stog.pop(-1)
            djeca.append(b)
        djeca.reverse()
        if n == 0:
            djeca = [('$', [])]
        novi_cvor = (lijeva, djeca)
        vrh = stog[-1][0]
        stog.append((tablica_novo_stanje[(vrh, lijeva)], novi_cvor))
    elif vrsta == "Prihvati":
        korijen = stog.pop()[1]
        break

def ispisi(cvor, dubina):
    oznaka, djeca = cvor
    razmak = " " * dubina
    ispis = razmak + oznaka
    print(ispis)
    for dijete in djeca:
        ispisi(dijete, dubina + 1)
if korijen is not None: 
    ispisi(korijen, 0)
