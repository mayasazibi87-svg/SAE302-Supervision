# ==========================================
# SAE 302 - Détection des alertes
# Auteur : Marwan
# ==========================================

from database.mesures import valider_mesure
from database.seuils import consulter_seuils


def detecter_alertes(mesures, seuils):
    """Compare les mesures aux seuils configurés."""

    alertes = []

    for seuil in seuils:

        metrique = seuil["metrique"]
        limite = float(seuil["valeur"])

        if metrique not in ("cpu", "ram", "disque"):
            raise ValueError("Métrique inconnue")

        if metrique not in mesures:
            raise ValueError("Mesure manquante")

        valeur = mesures[metrique]

        if not valider_mesure(valeur):
            raise ValueError("Mesure invalide")

        if valeur > limite:

            alertes.append({
                "metrique": metrique,
                "valeur": valeur,
                "seuil": limite,
                "depassement": round(valeur - limite, 2)
            })

    return alertes


def verifier_alertes(connexion, nom_agent,
                     cpu, ram, disque):
    """Vérifie les alertes d'un agent enregistré."""

    mesures = {
        "cpu": cpu,
        "ram": ram,
        "disque": disque
    }

    for valeur in mesures.values():

        if not valider_mesure(valeur):
            raise ValueError("Mesure invalide")

    with connexion.cursor() as curseur:

        curseur.execute("""
            SELECT id
            FROM agents
            WHERE nom = %s
        """, (nom_agent,))

        if curseur.fetchone() is None:
            raise ValueError("Agent inconnu")

    seuils = consulter_seuils(connexion, nom_agent)

    return detecter_alertes(mesures, seuils)
