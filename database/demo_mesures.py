# ==========================================
# SAE 302 - Démonstration des mesures
# Auteur : Marwan
# ==========================================

from getpass import getpass
import time

from database.database import connexion_bdd
from database.mesures import enregistrer_mesure


def main():

    mdp = getpass("Mot de passe PostgreSQL : ")

    mesures = [
        ("poste-01", 35, 60, 45),
        ("poste-02", 75, 80, 55),
        ("poste-01", 42, 65, 46),
        ("poste-02", 92, 85, 56),
        ("poste-01", 55, 70, 47),
        ("poste-02", 88, 90, 57)
    ]

    with connexion_bdd(mdp) as connexion:

        for nom, cpu, ram, disque in mesures:

            mesure_id = enregistrer_mesure(
                connexion, nom, cpu, ram, disque
            )

            print(
                f"Mesure {mesure_id} | {nom} | "
                f"CPU : {cpu}% | RAM : {ram}% | "
                f"Disque : {disque}%"
            )

            time.sleep(2)

    print("Enregistrement terminé.")


if __name__ == "__main__":
    main()
