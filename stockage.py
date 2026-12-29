import json
import logging

from getpass import getpass
from pathlib import Path

from argon2 import PasswordHasher
from argon2.exceptions import (
    VerificationError,
    InvalidHashError
)


FICHIER = Path(__file__).with_name("agents_demo.json")

hachage = PasswordHasher()


class StockageIndisponible(Exception):
    pass


def creer_agents():

    comptes = {}

    for identifiant in ["poste-01", "poste-02"]:

        print("==============================")
        print("Creation de :", identifiant)

        secret = getpass("Choisis un secret : ")

        confirmation = getpass("Confirme ton secret : ")

        if secret != confirmation:

            print("Erreur : les secrets sont differents.")
            return

        if not 12 <= len(secret) <= 256:

            print("Le secret doit contenir entre 12 et 256 caracteres.")
            return

        comptes[identifiant] = hachage.hash(secret)

        print("Agent configure avec succes.")

    FICHIER.write_text(
        json.dumps(comptes, indent=4),
        encoding="utf-8"
    )

    print("==============================")
    print("Les deux agents ont ete crees.")
    print("==============================")


def verifier_agent(identifiant, secret):

    try:

        comptes = json.loads(
            FICHIER.read_text(encoding="utf-8")
        )

    except (OSError, ValueError) as erreur:

        raise StockageIndisponible() from erreur

    if not isinstance(comptes, dict):

        raise StockageIndisponible()

    if identifiant not in comptes:

        return False

    try:

        return hachage.verify(
            comptes[identifiant],
            secret
        )

    except (VerificationError, InvalidHashError):

        return False


def enregistrer_mesure(identifiant, date, mesures):

    logging.info(
        "%s | %s | CPU: %s%% | RAM: %s%% | Disque: %s%%",
        identifiant,
        date.isoformat(),
        mesures["cpu"],
        mesures["memoire"],
        mesures["disque"]
    )


if __name__ == "__main__":

    creer_agents()
