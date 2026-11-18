import sys
import os
import pickle

ulazni_podatci = sys.stdin.read()
ulazni_podatci = ulazni_podatci.rstrip()
ulazni_podatci = ulazni_podatci.splitlines()

nezavrsni_znakovi = ulazni_podatci[0][2:].split()
zavrsni_znakovi = ulazni_podatci[1][2:].split()
sinkronizacijski_znakovi = ulazni_podatci[2][4:].split()
produkcije_gramatike = []

brojac = 3 
while brojac < len(ulazni_podatci):
    lijeva_strana = ulazni_podatci[brojac]
    brojac += 1
    while brojac < len(ulazni_podatci) and ulazni_podatci[brojac][0] == " ":
        if ulazni_podatci[brojac].strip() != "$":
            desna_strana = ulazni_podatci[brojac].split()
        else:
            desna_strana = []
        brojac += 1
        produkcije_gramatike.append({
            "lijeva_strana" : lijeva_strana,
            "desna_strana" : desna_strana
        })

# print(produkcije_gramatike) # provjera parsiranja

temp = ["<S'>"]
for znak in nezavrsni_znakovi:
    temp.append(znak)
nezavrsni_znakovi = temp

produkcije_gramatike.append({
    "lijeva_strana" : nezavrsni_znakovi[0],
    "desna_strana" :  [nezavrsni_znakovi[1]]
})

def pronadi_prazne_znakove():
    prazni_znakovi_trenutni_korak = set()
    prazni_znakovi_prosli_korak = set()
    while True:
        prazni_znakovi_prosli_korak = prazni_znakovi_trenutni_korak.copy()
        for produkcija in produkcije_gramatike:
            if not produkcija["desna_strana"]:
                prazni_znakovi_trenutni_korak.add(produkcija["lijeva_strana"])
                continue
            samo_prazni_znakovi = True
            for znak in produkcija["desna_strana"]:
                if znak not in prazni_znakovi_trenutni_korak:
                    samo_prazni_znakovi = False
                    break
            if samo_prazni_znakovi:
                prazni_znakovi_trenutni_korak.add(produkcija["lijeva_strana"])
        if prazni_znakovi_trenutni_korak == prazni_znakovi_prosli_korak:
            break
    return prazni_znakovi_trenutni_korak

def kreiraj_zapocinje_izravno_znakom(prazni_znakovi):
    zapocinje_izravno_znakom = []
    for nezavrsni_znak in nezavrsni_znakovi:
        lista = []
        for produkcija in produkcije_gramatike:
            if produkcija["lijeva_strana"] == nezavrsni_znak:
                for znak in produkcija["desna_strana"]:
                    lista.append(znak)
                    if znak not in prazni_znakovi:
                        break
        zapocinje_izravno_znakom.append({
            "nezavrsni_znak": nezavrsni_znak,
            "zapocinju_izravno": lista
        })
    return zapocinje_izravno_znakom

def kreiraj_zapocinje_znakom(zapocinje_izravno_znakom: list):
    # pocetno stanje: svaki znak zapocinje samim sobom (refleksivnost)
    # i svim znakovima kojima zapocinje izravno
    zapocinje_znakom = []
    for redak in zapocinje_izravno_znakom:
        zapocinju = set(redak["zapocinju_izravno"])
        zapocinju.add(redak["nezavrsni_znak"])
        zapocinje_znakom.append({
            "nezavrsni_znak": redak["nezavrsni_znak"],
            "zapocinju_znakom": zapocinju
        })

    # tranzitivnost: ako X zapocinje s Y, a Y zapocinje sa Z, onda X zapocinje sa Z
    # ponavlja se dok se nijedan redak vise ne promijeni
    promjena = True
    while promjena:
        promjena = False
        for redak in zapocinje_znakom:
            novi_znakovi = set()
            for znak in redak["zapocinju_znakom"]:
                for drugi_redak in zapocinje_znakom:
                    if drugi_redak["nezavrsni_znak"] == znak:
                        novi_znakovi = novi_znakovi | drugi_redak["zapocinju_znakom"]
            if not novi_znakovi.issubset(redak["zapocinju_znakom"]):
                redak["zapocinju_znakom"] = redak["zapocinju_znakom"] | novi_znakovi
                promjena = True
    return zapocinje_znakom        

def kreiraj_zapocinje(zapocinje_znakom: list):
    zapocinje = []
    for redak in zapocinje_znakom:
        lista_zavrsnih_znakova = set()
        for znak in redak["zapocinju_znakom"]:
            if znak in zavrsni_znakovi:
                lista_zavrsnih_znakova.add(znak)
        zapocinje.append({
            "nezavrsni_znak": redak["nezavrsni_znak"],
            "zapocinje": lista_zavrsnih_znakova
        })
    return zapocinje

def kreiraj_zapocinje_za_proizvoljni_niz(zapocinje_za_nezavrsne: list, prazni_znakovi: list, desna_strana: list):
    zapocinje = set()
    for znak in desna_strana:
        if znak not in zavrsni_znakovi:
            zapocinje = zapocinje.union(set(next((r["zapocinje"] for r in zapocinje_za_nezavrsne if r["nezavrsni_znak"] == znak), set())))
        if znak in zavrsni_znakovi:
            zapocinje.add(znak)
        if znak not in prazni_znakovi:
            break
    return zapocinje

def prazan_niz(prazni_znakovi: set, niz: list):
    for znak in niz:
        if znak not in prazni_znakovi:
            return False
    return True

def nakon_tocke(lista: list):
    pronaden = False #ovo kad postane true znaci da je iduci znak onaj kojeg treba vratiti
    nakon_tocke = []
    for znak in lista:
        if pronaden: nakon_tocke.append(znak)
        if znak != ".": continue
        pronaden = True
    return nakon_tocke

def pomakni_tocku(lista: list):
    nova_lista = lista.copy()
    changed = False
    for index in range(0, len(nova_lista)):
        if nova_lista[index] == "." and (index + 1) < len(nova_lista) and not changed:
            temp = nova_lista[index + 1]
            nova_lista[index + 1] = nova_lista[index]
            nova_lista[index] = temp
            changed = True
    return nova_lista

#################################################################################
# PRONALAZAK LR STAVKI

prazni_znakovi = pronadi_prazne_znakove()
zapocinje_izravno_znakom = kreiraj_zapocinje_izravno_znakom(prazni_znakovi)
zapocinje_znakom = kreiraj_zapocinje_znakom(zapocinje_izravno_znakom)
zapocinje = kreiraj_zapocinje(zapocinje_znakom)

lr_stavke = set()
prijelazi = []

def kljuc_stavke(stanje: dict):
    return (
        stanje["lijeva_strana"],
        tuple(stanje["desna_strana"]),
        frozenset(stanje["skup"])
    )

stog = [{
    "trenutno_stanje":{
        "lijeva_strana": produkcije_gramatike[-1]["lijeva_strana"],
        "desna_strana": list(["."] + produkcije_gramatike[-1]["desna_strana"]),
        "skup" : set("⊥")
    }
}]

pocetna_stavka = kljuc_stavke({
        "lijeva_strana": produkcije_gramatike[-1]["lijeva_strana"],
        "desna_strana": list(["."] + produkcije_gramatike[-1]["desna_strana"]),
        "skup" : set("⊥")
})
lr_stavke.add(pocetna_stavka)

while stog:
    stavka = stog.pop()

    niz = nakon_tocke(stavka["trenutno_stanje"]["desna_strana"])
    if not niz: 
        lr_stavke.add(kljuc_stavke(stavka["trenutno_stanje"]))
        continue
    stavka["znak"] = niz[0]

    nova_stavka_lista = pomakni_tocku(stavka["trenutno_stanje"]["desna_strana"])
    nova_stavka = {
        "trenutno_stanje": {
            "lijeva_strana": stavka["trenutno_stanje"]["lijeva_strana"],
            "desna_strana": nova_stavka_lista,
            "skup" : stavka["trenutno_stanje"]["skup"]
        }
    }
    if not lr_stavke.__contains__(kljuc_stavke(nova_stavka["trenutno_stanje"])):
        stog.append(nova_stavka)
        lr_stavke.add(kljuc_stavke(nova_stavka["trenutno_stanje"]))
        stavka["novo_stanje"] = nova_stavka["trenutno_stanje"]
        prijelazi.append(stavka.copy())

    if niz[0] in nezavrsni_znakovi:
        novi_skup = kreiraj_zapocinje_za_proizvoljni_niz(zapocinje, prazni_znakovi, niz[1:])

        if prazan_niz(prazni_znakovi, niz[1:]):
            novi_skup = novi_skup | stavka["trenutno_stanje"]["skup"]

        stavka["znak"] = "ε"

        for produkcija in produkcije_gramatike:
            if produkcija["lijeva_strana"] == niz[0]:
                temp_stavka = {
                    "trenutno_stanje" : {
                        "lijeva_strana": produkcija["lijeva_strana"],
                        "desna_strana": list(["."] + produkcija["desna_strana"]),
                        "skup": novi_skup
                    }
                }
                if not lr_stavke.__contains__(kljuc_stavke(temp_stavka["trenutno_stanje"])):
                    stog.append(temp_stavka)
                    lr_stavke.add(kljuc_stavke(temp_stavka["trenutno_stanje"]))
                stavka["novo_stanje"] = temp_stavka["trenutno_stanje"]
                prijelazi.append(stavka.copy())
                
###############################################################################

def pretvori_enka_u_dka(pocetna_stavka: tuple):
    #prijelaze iz liste pretvorimo u rjecnik: kljuc stavke -> { znak -> skup kljuceva stavki u koje se prelazi }
    tablica_prijelaza = {}
    for stavka in lr_stavke:
        tablica_prijelaza[stavka] = {}
    for prijelaz in prijelazi:
        iz = kljuc_stavke(prijelaz["trenutno_stanje"])
        u = kljuc_stavke(prijelaz["novo_stanje"])
        if prijelaz["znak"] not in tablica_prijelaza[iz]:
            tablica_prijelaza[iz][prijelaz["znak"]] = set()
        tablica_prijelaza[iz][prijelaz["znak"]].add(u)

    #epsilon okruzenje skupa stavki
    def epsilon_okruzenje(skup_stavki: set):
        okruzenje = set(skup_stavki)
        stog_okruzenja = list(skup_stavki)
        while stog_okruzenja:
            stavka = stog_okruzenja.pop()
            for sljedeca in tablica_prijelaza[stavka].get("ε", set()):
                if sljedeca not in okruzenje:
                    okruzenje.add(sljedeca)
                    stog_okruzenja.append(sljedeca)
        return frozenset(okruzenje)

    #pretvorba e-nka u dka
    znakovi = nezavrsni_znakovi[1:] + zavrsni_znakovi
    dka_stanja = [epsilon_okruzenje({pocetna_stavka})]
    indeks_stanja = {dka_stanja[0]: 0}
    dka_prijelazi = []

    brojac_stanja = 0
    while brojac_stanja < len(dka_stanja):
        stanje = dka_stanja[brojac_stanja]
        for znak in znakovi:
            odrediste = set()
            for stavka in stanje:
                odrediste = odrediste | tablica_prijelaza[stavka].get(znak, set())
            if not odrediste:
                continue
            novo_stanje = epsilon_okruzenje(odrediste)
            if novo_stanje not in indeks_stanja:
                indeks_stanja[novo_stanje] = len(dka_stanja)
                dka_stanja.append(novo_stanje)
            dka_prijelazi.append({
                "stanje": brojac_stanja,
                "znak": znak,
                "novo_stanje": indeks_stanja[novo_stanje]
            })
        brojac_stanja += 1

    return dka_stanja, dka_prijelazi

dka_stanja, dka_prijelazi = pretvori_enka_u_dka(pocetna_stavka)

def tablica_akcija(dka_stanja, dka_prijelazi):
    akcije = {}
    znakovi = zavrsni_znakovi + ["⊥"]
    # indeks produkcije u produkcije_gramatike kako bi znali sto trbea u slucaju Reduciraj/Reduciraj
    indeks_produkcije = {}
    for indeks, produkcija in enumerate(produkcije_gramatike):
        indeks_produkcije[(produkcija["lijeva_strana"], tuple(produkcija["desna_strana"]))] = indeks

    #Pomakni: prijelazi DKA zavrsnim znakom
    for prijelaz in dka_prijelazi:
        if prijelaz["znak"] in zavrsni_znakovi:
            akcije[(prijelaz["stanje"], prijelaz["znak"])] = f"Pomakni({prijelaz['novo_stanje']})"

    #Reduciraj i Prihvati: potpune stavke odnosno tocka na kraju desne strane produkcije
    for broj_stanja, stanje in enumerate(dka_stanja):
        for stavka in stanje:
            lijeva_strana, desna_strana, skup = stavka[0], stavka[1], stavka[2]
            if desna_strana[-1] != ".":
                continue

            if lijeva_strana == "<S'>":
                akcije[(broj_stanja, "⊥")] = "Prihvati()"
                continue

            produkcija = indeks_produkcije[(lijeva_strana, desna_strana[:-1])]
            nova_akcija = f"Reduciraj({produkcija})"

            for znak in skup:
                stara_akcija = akcije.get((broj_stanja, znak))
                if stara_akcija is None:
                    akcije[(broj_stanja, znak)] = nova_akcija
                elif stara_akcija.startswith("Reduciraj") and stara_akcija != nova_akcija:
                    # Reduciraj/Reduciraj ostaje produkcija zadana ranije 
                    stara_produkcija = int(stara_akcija[len("Reduciraj("):-1])
                    if produkcija < stara_produkcija:
                        akcije[(broj_stanja, znak)] = nova_akcija

    #sve sto nije u tablici je Odbaci
    tablica = []
    for broj_stanja in range(len(dka_stanja)):
        for znak in znakovi:
            if (broj_stanja, znak) in akcije:
                tablica.append({"stanje": broj_stanja, "znak": znak, "akcija": akcije[(broj_stanja, znak)]})
    return tablica

def tablica_novo_stanje(dka_prijelazi):
    tablica = []
    for prijelaz in dka_prijelazi:
        if prijelaz["znak"] in nezavrsni_znakovi:
            tablica.append({"stanje": prijelaz["stanje"], "znak": prijelaz["znak"], "akcija": f"Stavi({prijelaz['novo_stanje']})"}) 
    return tablica

tablica_akcija_ = tablica_akcija(dka_stanja, dka_prijelazi)
tablica_novo_stanje_ = tablica_novo_stanje(dka_prijelazi)

#ispis u ./analizator/tablica1.pkl

direktorij = os.path.join(os.path.dirname(os.path.abspath(__file__)), "analizator")
os.makedirs(direktorij, exist_ok=True)
with open(os.path.join(direktorij, "tablica_sa.pkl"), "wb") as datoteka:
    pickle.dump({
        "akcija": tablica_akcija_,
        "novo_stanje": tablica_novo_stanje_,
        "produkcije": produkcije_gramatike,
        "sinkronizacijski_znakovi": sinkronizacijski_znakovi
    }, datoteka)