# ==========================================
# SAE 302 - Gestion des seuils
# Auteur : Marwan
# ==========================================

from psycopg.rows import dict_row

from database.mesures import valider_mesure


def definir_seuil(connexion, nom_agent,
                  metrique, valeur, admin_id):
    """Crée ou modifie un seuil d'alerte."""

    if metrique not in ("cpu", "ram", "disque"):
        raise ValueError("Métrique invalide")

    if not valider_mesure(valeur):
        raise ValueError("Seuil invalide")

    with connexion.transaction():

        with connexion.cursor() as curseur:

            # Recherche de l'agent
            curseur.execute("""
                SELECT id
                FROM agents
                WHERE nom = %s
            """, (nom_agent,))

            agent = curseur.fetchone()

            if agent is None:
                raise ValueError("Agent inconnu")

            agent_id = agent[0]

            # Vérification de l'administrateur
            curseur.execute("""
                SELECT id
                FROM administrateurs
                WHERE id = %s
            """, (admin_id,))

            if curseur.fetchone() is None:
                raise ValueError("Administrateur inconnu")

            # Création ou modification du seuil
            curseur.execute("""
                INSERT INTO seuils
                (agent_id, administrateur_id,
                 metrique, valeur)
                VALUES (%s, %s, %s, %s)

                ON CONFLICT (agent_id, metrique)
                DO UPDATE SET
                    valeur = EXCLUDED.valeur,
                    administrateur_id =
                        EXCLUDED.administrateur_id

                RETURNING id
            """, (
                agent_id,
                admin_id,
                metrique,
                valeur
            ))

            return curseur.fetchone()[0]


def consulter_seuils(connexion, nom_agent):
    """Récupère les seuils d'un agent."""

    with connexion.cursor(row_factory=dict_row) as curseur:

        curseur.execute("""
            SELECT
                a.nom,
                s.metrique,
                s.valeur
            FROM seuils s
            JOIN agents a
                ON s.agent_id = a.id
            WHERE a.nom = %s
            ORDER BY s.metrique
        """, (nom_agent,))

        return curseur.fetchall()


def supprimer_seuil(connexion, nom_agent, metrique):
    """Supprime un seuil d'alerte."""

    if metrique not in ("cpu", "ram", "disque"):
        raise ValueError("Métrique invalide")

    with connexion.transaction():

        with connexion.cursor() as curseur:

            curseur.execute("""
                DELETE FROM seuils
                WHERE agent_id = (
                    SELECT id
                    FROM agents
                    WHERE nom = %s
                )
                AND metrique = %s
            """, (nom_agent, metrique))

            return curseur.rowcount > 0
