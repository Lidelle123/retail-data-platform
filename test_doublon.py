
import pandas as pd

from ingest import acquerir, controler

sources = acquerir()

clients = sources["clients"]
clients_double = pd.concat([clients, clients.head(1)], ignore_index=True)
print("Clients valides       :", len(clients))
print("Copie avec un doublon :", len(clients_double),
      "| doublons :", clients_double.duplicated().sum())

try:
    controler({**sources, "clients": clients_double})
    print("PROBLÈME : le doublon n'a pas été détecté")
except AssertionError as erreur:
    print("Contrôle refusé, comme prévu ->", erreur)

controler(sources)
print("Données valides restaurées : contrôles OK")
