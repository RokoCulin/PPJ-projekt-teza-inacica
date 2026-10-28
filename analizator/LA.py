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