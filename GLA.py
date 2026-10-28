import sys;
import os, pickle
from dataclasses import dataclass, field

#Ucitavanje pravila (npr. iz lab1_minusLang.txt)
ulazniPodatci = sys.stdin.read()
ulazniPodatci = ulazniPodatci.rstrip()
ulazniPodatci = ulazniPodatci.splitlines()

regularneDefinicije = {}
stanja = []
imenaJedinki = []
pravila = []

brojac = 0

#Parsiranje regularnih izraza i spremanje u dictionary "regularneDefinicije"
while True: 
    redak  = ulazniPodatci[brojac]
    if redak[0] == "%":
        break
    brojac += 1

    redak = redak.split(" ")
    regexName = redak[0]  #ovo je onaj dio {...}
    regex = redak [1]  #regularni izraz

    regularneDefinicije[regexName] = regex;

#obrada reddka sa stanjima oblika %X S_Po..... i spremanje svih stanja u listu "stanja"
redak = ulazniPodatci[brojac]
brojac += 1
redak = redak[2:].lstrip() #uklanja %X s pocetka
stanja = redak.split(" ")

#obrada reddka sa stanjima oblika %L OPERAND ..... i spremanje svih imena leksickih jedinki u listu "imenaJedinki"
redak = ulazniPodatci[brojac]
brojac += 1
redak = redak[2:].lstrip() #uklanja %L s pocetka
imenaJedinki = redak.split(" ")    

#Parsiranje ostatka inputa; Povezivanje odredenog stanja, njegovog regularnog izraza s akcijom u jedan objekt koji spremam u listu "pravila"
while brojac < len(ulazniPodatci):
    redak = ulazniPodatci[brojac]
    brojac += 1
    objekt = {} # dictionary koji je namjenjen da ima tri stvari: stanje, regex (regularni izraz) i listaAkcija
    objekt["stanje"] = redak[1:redak.find(">")]
    objekt["regex"] = redak[redak.find(">")+1:]
    lista = []
    while True:
        row = ulazniPodatci[brojac]
        brojac += 1
        if row[0] == "{":
            continue
        if row[0] == "}":
            break
        lista.append(row);
    objekt["listaAkcija"] = lista
    pravila.append(objekt);

#Sredivanje regularnih izraza; ako je jedan regularni izraz u definiciji drugoga, onda ga zamjeni s tom definicijom i stavi zagrade
for keyOfRegularExpression, regularExpression in regularneDefinicije.items():
    for key in regularneDefinicije:
        while key in regularExpression:
            startindIndex = regularExpression.find(key)
            regularExpression = regularExpression[0:startindIndex] + "(" + regularneDefinicije.get(key) + ")" + regularExpression[startindIndex+len(key):]
    regularneDefinicije[keyOfRegularExpression] = regularExpression

#Sredivanje regularnih izraza unutar pravila; ako je jedan regularni izraz u definiciji drugoga, onda ga zamjeni s tom definicijom i stavi zagrade
for pravilo in pravila:
    regularExpression = pravilo["regex"]
    for key in regularneDefinicije:
        while key in regularExpression:
            startindIndex = regularExpression.find(key)
            regularExpression = regularExpression[0:startindIndex] + "(" + regularneDefinicije.get(key) + ")" + regularExpression[startindIndex+len(key):]
    pravilo["regex"] = regularExpression

@dataclass
class Automat:
    pocetnoStanje: int = -1
    prihvatljivoStanje: int = -1 
    prijelaziPoZnaku: dict = field(default_factory = dict)
    epsilonPrijelazi: dict = field(default_factory = dict)
    brojStanja: int = 0

def NovoStanje(automat):
    automat.brojStanja = automat.brojStanja + 1
    return automat.brojStanja - 1

def DodajPrijelaz(automat, a, b, znak):
    if (a, znak) not in automat.prijelaziPoZnaku:
        automat.prijelaziPoZnaku[(a,znak)] = []
    automat.prijelaziPoZnaku[(a,znak)].append(b)
    return

def DodajEpsilonPrijelaz(automat, a, b):
    if a not in automat.epsilonPrijelazi:
        automat.epsilonPrijelazi[a] = []
    automat.epsilonPrijelazi[a].append(b);
    return

def JeOperator(izraz, i):
    broj = 0
    while i - 1 >= 0 and izraz[i - 1] == '\\':
        broj += 1
        i -= 1
    return broj % 2 == 0

#Za ovu funkciju dobili smo pseudokod zadan
def Pretvori(izraz, automat):

    izbori = []

    brojZagrada = 0
    index = 0
    lijevaGranicaGrupiranja = 0

    while index < len(izraz):
        if izraz[index] == '(' and JeOperator(izraz, index):
            brojZagrada += 1
        elif izraz[index] == ')' and JeOperator(izraz, index):
            brojZagrada -= 1
        elif brojZagrada == 0 and izraz[index] == '|' and JeOperator(izraz, index):
            izbori.append(izraz[lijevaGranicaGrupiranja : index])
            lijevaGranicaGrupiranja = index + 1 
        index += 1

    if izbori:
        izbori.append(izraz[lijevaGranicaGrupiranja : ])

    lijevoStanje = NovoStanje(automat)
    desnoStanje = NovoStanje(automat)

    index = 0
    if izbori:
        while index<len(izbori):
            privLijevoIDesnoStanje = Pretvori(izbori[index], automat)
            DodajEpsilonPrijelaz(automat, lijevoStanje, privLijevoIDesnoStanje[0])
            DodajEpsilonPrijelaz(automat, privLijevoIDesnoStanje[1], desnoStanje)
            index += 1
    else:
        prefiksirano = False
        zadnjeStanje = lijevoStanje
        index = 0
        while index<len(izraz):
            a = b = 0
            if prefiksirano:
                prefiksirano = False
                prijelazniZnak = ''
                if izraz[index] == 't':
                    prijelazniZnak = '\t'
                elif izraz[index] == 'n':
                    prijelazniZnak = '\n'
                elif izraz[index] == '_':
                    prijelazniZnak = ' '
                else: 
                    prijelazniZnak = izraz[index]
                a = NovoStanje(automat)
                b = NovoStanje(automat)
                DodajPrijelaz(automat, a, b, prijelazniZnak)
            else:
                if izraz[index] == '\\':
                    prefiksirano = True
                    index += 1
                    continue
                if izraz[index] != '(':
                    a = NovoStanje(automat)
                    b = NovoStanje(automat)
                    if izraz[index] == '$':
                        DodajEpsilonPrijelaz(automat, a, b)
                    else:
                        DodajPrijelaz(automat, a, b, izraz[index])
                else:
                    brojac = 0
                    pomocniIndex = index
                    while pomocniIndex < len(izraz):
                        if izraz[pomocniIndex] == '(' and JeOperator(izraz, pomocniIndex):
                            brojac += 1
                        elif izraz[pomocniIndex] == ')' and JeOperator(izraz, pomocniIndex):
                            brojac -= 1
                            if brojac == 0:
                                break 
                        pomocniIndex += 1
                    privLijevoIDesnoStanje = Pretvori(izraz[index + 1 : pomocniIndex], automat)
                    a = privLijevoIDesnoStanje[0]
                    b = privLijevoIDesnoStanje[1]
                    index = pomocniIndex
            if index + 1 < len(izraz) and izraz[index + 1] == '*':
                x = a
                y = b
                a = NovoStanje(automat)
                b = NovoStanje(automat)
                DodajEpsilonPrijelaz(automat, a, x)
                DodajEpsilonPrijelaz(automat, y, b)
                DodajEpsilonPrijelaz(automat, a, b)
                DodajEpsilonPrijelaz(automat, y, x)
                index += 1
            DodajEpsilonPrijelaz(automat, zadnjeStanje, a)
            zadnjeStanje = b
            index += 1
        DodajEpsilonPrijelaz(automat, zadnjeStanje, desnoStanje)
    return (lijevoStanje, desnoStanje)

index = 0
while index < len(pravila):
    pravilo = pravila[index]
    automat = Automat()
    parPocetnoPrihvatljivoStanje = Pretvori(pravilo["regex"], automat)
    automat.pocetnoStanje = parPocetnoPrihvatljivoStanje[0]
    automat.prihvatljivoStanje = parPocetnoPrihvatljivoStanje[1]
    pravila[index]["Automat"] = automat
    index += 1


direktorij = os.path.join(os.path.dirname(os.path.abspath(__file__)), "analizator")
os.makedirs(direktorij, exist_ok=True)
with open(os.path.join(direktorij, "tablica.pkl"), "wb") as datoteka:
    pickle.dump({"pocetnoStanje": stanja[0], "pravila": pravila}, datoteka)
