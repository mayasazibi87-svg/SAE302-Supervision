# ==========================================
# SAE 302 - Gestion de la rétention des données
# Auteur : Marwan
# ==========================================

from getpass import getpass

from database.database import connexion_bdd


def valider_duree(jours):
    """Vérifie la durée de conservation."""

    if type(jours) is not int or jours <= 0:
        raise ValueError("Durée de conservation invalide")


def compter_mesures_anciennes(connexion, jours=30):
    """Compte les mesures dépassant la durée de conservation."""

    valider_duree(jours)

    with connexion.cursor() as curseur:

        curseur.execute("""
            SELECT COUNT(*)
            FROM mesures
            WHERE horodatage <
                NOW() - (%s * INTERVAL '1 day')
        """, (jours,))

        return curseur.fetchone()[0]


def simuler_purge(connexion, jours=30):
    """Simule une purge sans supprimer les données."""

    nombre = compter_mesures_anciennes(
        connexion, jours
    )

    print("=== SIMULATION DE PURGE ===")
    print(f"Conservation : {jours} jours")
    print(f"Mesures concernées : {nombre}")
    print("Aucune donnée supprimée.")

    return nombre


def main():

    mdp = getpass("Mot de passe PostgreSQL : ")

    with connexion_bdd(mdp) as connexion:

        simuler_purge(connexion, 30)


if __name__ == "__main__":
    main()
