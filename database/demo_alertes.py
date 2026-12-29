# ==========================================
# SAE 302 - Démonstration des alertes
# Auteur : Marwan
# ==========================================

from getpass import getpass

from database.database import connexion_bdd
from database.authentification import authentifier_admin
from database.historique import dernieres_mesures
from database.seuils import definir_seuil
from database.alertes import verifier_alertes


def main():

    mdp_bdd = getpass("Mot de passe PostgreSQL : ")
    mdp_admin = getpass("Mot de passe admin : ")

    with connexion_bdd(mdp_bdd) as connexion:

        # Authentification de l'administrateur
        if not authentifier_admin(
            connexion, "admin", mdp_admin
        ):
            print("Authentification refusée")
            return

        print("Authentification réussie")

        # Récupération de l'identifiant administrateur
        with connexion.cursor() as curseur:

            curseur.execute("""
                SELECT id
                FROM administrateurs
                WHERE identifiant = %s
            """, ("admin",))

            admin_id = curseur.fetchone()[0]

        # Seuils de démonstration
        configuration = {
            "poste-01": {
                "cpu": 80,
                "ram": 85,
                "disque": 90
            },
            "poste-02": {
                "cpu": 85,
                "ram": 80,
                "disque": 95
            }
        }

        # Transaction temporaire de démonstration
        with connexion.transaction(force_rollback=True):

            for nom, seuils in configuration.items():

                for metrique, valeur in seuils.items():

                    definir_seuil(
                        connexion,
                        nom,
                        metrique,
                        valeur,
                        admin_id
                    )

            print("Seuils de démonstration configurés")

            # Récupération des dernières mesures
            mesures = dernieres_mesures(connexion)

            for mesure in mesures:

                nom = mesure["nom"]

                if nom not in configuration:
                    continue

                print(f"\nMachine : {nom}")

                if mesure["horodatage"] is None:
                    print("Aucune mesure disponible")
                    continue

                cpu = float(mesure["cpu"])
                ram = float(mesure["ram"])
                disque = float(mesure["disque"])

                print(f"CPU : {cpu}%")
                print(f"RAM : {ram}%")
                print(f"Disque : {disque}%")

                alertes = verifier_alertes(
                    connexion,
                    nom,
                    cpu,
                    ram,
                    disque
                )

                if not alertes:
                    print("ETAT : NORMAL")

                else:
                    print("ETAT : ALERTE")

                    for alerte in alertes:

                        print(
                            f"- {alerte['metrique'].upper()} : "
                            f"{alerte['valeur']}% "
                            f"(seuil : {alerte['seuil']}%)"
                        )

    print("Démonstration terminée")


if __name__ == "__main__":
    main()
