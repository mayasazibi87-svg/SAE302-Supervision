"""Relie le serveur TCP à PostgreSQL. Remplace la version provisoire (fichier JSON) :
mêmes fonctions pour serveur.py, mais les données passent par le module database."""
import os
from getpass import getpass

import psycopg

from database.authentification import authentifier_agent
from database.database import connexion_bdd
from database.mesures import enregistrer_mesure as inserer_mesure

# Demandé une seule fois, au lancement du serveur
MOT_DE_PASSE = os.environ.get("DB_PASSWORD") or getpass("Mot de passe PostgreSQL : ")


class StockageIndisponible(Exception):
    pass


def verifier_agent(identifiant, secret):
    try:
        with connexion_bdd(MOT_DE_PASSE) as connexion:
            return authentifier_agent(connexion, identifiant, secret)
    except psycopg.Error as erreur:
        raise StockageIndisponible() from erreur


def enregistrer_mesure(identifiant, date, mesures):
    """La date est posée par PostgreSQL au moment de l'enregistrement ; celle du serveur n'est pas utilisée."""
    try:
        with connexion_bdd(MOT_DE_PASSE) as connexion:
            inserer_mesure(connexion, identifiant, mesures["cpu"], mesures["memoire"], mesures["disque"])
    except (psycopg.Error, ValueError) as erreur:
        raise StockageIndisponible() from erreur
