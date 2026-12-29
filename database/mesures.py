# ==========================================
# SAE 302 - Gestion des mesures
# Auteur : Marwan
# ==========================================

import math


def valider_mesure(valeur):
    """Vérifie qu'une mesure est comprise entre 0 et 100."""

    if type(valeur) not in (int, float):
        return False

    if not 0 <= valeur <= 100:
        return False

    return math.isfinite(valeur)


def enregistrer_mesure(connexion, nom_agent, cpu, ram, disque):
    """Enregistre les mesures d'un agent dans PostgreSQL."""

    # Vérification du nom de l'agent
    if not isinstance(nom_agent, str) or not nom_agent.strip():
        raise ValueError("Nom d'agent invalide")

    # Vérification des mesures
    if not valider_mesure(cpu):
        raise ValueError("Valeur CPU invalide")

    if not valider_mesure(ram):
        raise ValueError("Valeur RAM invalide")

    if not valider_mesure(disque):
        raise ValueError("Valeur disque invalide")

    # Début de la transaction
    with connexion.transaction():

        with connexion.cursor() as curseur:

            # Actualisation de la dernière activité
            curseur.execute("""
                UPDATE agents
                SET derniere_mesure = clock_timestamp()
                WHERE nom = %s
                RETURNING id, derniere_mesure
            """, (nom_agent,))

            resultat = curseur.fetchone()

            # Vérification de l'existence de l'agent
            if resultat is None:
                raise ValueError("Agent inconnu")

            agent_id, horodatage = resultat

            # Enregistrement des mesures
            curseur.execute("""
                INSERT INTO mesures
                (agent_id, cpu, ram, disque, horodatage)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """, (
                agent_id,
                cpu,
                ram,
                disque,
                horodatage
            ))

            mesure_id = curseur.fetchone()[0]

    return mesure_id
