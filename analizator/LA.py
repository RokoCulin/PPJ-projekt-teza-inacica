import sys;
import os, pickle
from dataclasses import dataclass, field

@dataclass
class Automat:
    pocetnoStanje: int = -1
    prihvatljivoStanje: int = -1 
    prijelaziPoZnaku: dict = field(default_factory = dict)
    epsilonPrijelazi: dict = field(default_factory = dict)
    brojStanja: int = 0

putanja = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tablica.pkl")
with open(putanja, "rb") as datoteka:
    podaci = pickle.load(datoteka)
#Podaci - dictionary koji ima pocetnoStanje: stanja[0] i pravila: pravila <-(lista objekata iz GLA)

#Ucita program iz kojeg treba izvuci leksicke jedinke
ulazniSpremnik = sys.stdin.read()

def EpsilonOkruzenje(automat, skupStanja):
    okruzenje = set(skupStanja)  
    stog = list(skupStanja)  
    while stog:
        stanje = stog.pop()
        for sljedece in automat.epsilonPrijelazi.get(stanje, []):
            if sljedece not in okruzenje:  
                okruzenje.add(sljedece)
                stog.append(sljedece)
    return okruzenje

stanje = podaci["pocetnoStanje"]
pravila = podaci["pravila"]   

pocetak = 0
zavrsetak = 0
brojacRedaka = 1
while pocetak < len(ulazniSpremnik):
    posljednji = 0
    izraz = None
    index = -1
    for pravilo in pravila:
        index += 1
        R = [] #skup stanja
        if pravilo["stanje"] == stanje:
            zavrsetak = pocetak
            automat = pravilo["Automat"]
            R.append(automat.pocetnoStanje)
            R = EpsilonOkruzenje(automat, R)
            if automat.prihvatljivoStanje in R:
                if izraz != None:
                    if zavrsetak > posljednji:
                        izraz = index
                        posljednji = zavrsetak  
                else:
                    izraz = index
                    posljednji = zavrsetak 
        while R and zavrsetak < len(ulazniSpremnik):
            a = ulazniSpremnik[zavrsetak]
            zavrsetak += 1
            Q = R
            R = []
            for q in Q:
                R.append(automat.prijelaziPoZnaku.get((q,a), []))
            R = set().union(*R) # pretvori listu listi u listu sa svim elementima unutarnjih listi
            R = EpsilonOkruzenje(automat, R)
            if automat.prihvatljivoStanje in R:
                if izraz != None:
                    if zavrsetak > posljednji:
                        izraz = index
                        posljednji = zavrsetak  
                else:
                    izraz = index
                    posljednji = zavrsetak
    if izraz is None:
        print(pocetak, file=sys.stderr)
        pocetak += 1
    else:
        listaAkcija = pravila[izraz].get("listaAkcija")
        i = 0
        ispis = ""
        tempBrojRedaka = brojacRedaka
        ispisi = True
        while i < len(listaAkcija):
            if i == 0 and listaAkcija[i] != "-":
                ispis = ispis + listaAkcija[i]
            if i == 0 and listaAkcija[i] == "-":
                ispisi = False
            if i != 0:
                parAkcijaParametar = listaAkcija[i].split()
                if parAkcijaParametar[0] == "NOVI_REDAK":
                    brojacRedaka += 1
                if parAkcijaParametar[0] == "UDJI_U_STANJE":
                    stanje = parAkcijaParametar[1]
                if parAkcijaParametar[0] == "VRATI_SE":
                    posljednji = pocetak + int(parAkcijaParametar[1])
            i += 1
        if ispisi:
            ispis += " " + str(tempBrojRedaka) + " " + ulazniSpremnik[pocetak:posljednji]
            print(ispis)
        pocetak = posljednji



