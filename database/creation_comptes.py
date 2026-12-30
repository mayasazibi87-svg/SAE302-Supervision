# ==========================================
# SAE 302 - Création des comptes
# Auteur : Marwan
# ==========================================

import os
from getpass import getpass

import psycopg

from database.securite import hacher_secret
from database.database import RACINE
from dotenv import load_dotenv


load_dotenv(RACINE / ".env")


def demander_secret(message):
    """Demande et confirme un secret."""

    while True:
        secret = getpass(message)
        confirmation = getpass("Confirmation : ")

        if not secret:
            print("Le secret ne peut pas être vide.")
        elif secret != confirmation:
            print("Les secrets sont différents.")
        else:
            return secret


def creer_administrateur(connexion, identifiant, secret):
    """Enregistre un administrateur."""

    empreinte = hacher_secret(secret)

    with connexion.cursor() as curseur:
        curseur.execute("""
            INSERT INTO administrateurs
            (identifiant, mot_de_passe_hash)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING
        """, (identifiant, empreinte))

        return curseur.rowcount == 1


def creer_agent(connexion, nom, secret):
    """Enregistre un agent."""

    empreinte = hacher_secret(secret)

    with connexion.cursor() as curseur:
        curseur.execute("""
            INSERT INTO agents
            (nom, secret_hash)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING
        """, (nom, empreinte))

        return curseur.rowcount == 1


def main():
    """Création des comptes de démonstration."""

    mot_de_passe = getpass(
        "Mot de passe PostgreSQL sae302_gestion : "
    )

    resultats = []

    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        dbname=os.environ["DB_NAME"],
        user="sae302_gestion",
        password=mot_de_passe,
        connect_timeout=5
    ) as connexion:

        secret = demander_secret(
            "Nouveau mot de passe admin : "
        )

        resultat = creer_administrateur(
            connexion, "admin", secret
        )

        resultats.append(("admin", resultat))

        for nom in ("poste-01", "poste-02"):

            secret = demander_secret(
                f"Nouveau secret de {nom} : "
            )

            resultat = creer_agent(
                connexion, nom, secret
            )

            resultats.append((nom, resultat))

    for nom, resultat in resultats:
        if resultat:
            print(f"{nom} : compte créé.")
        else:
            print(f"{nom} : compte déjà existant.")


if __name__ == "__main__":
    main()
