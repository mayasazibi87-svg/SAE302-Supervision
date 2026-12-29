# ==========================================
# SAE 302 - Consultation des mesures
# Auteur : Marwan
# ==========================================

from psycopg.rows import dict_row


def dernieres_mesures(connexion):
    """Retourne la dernière mesure de chaque agent."""

    with connexion.cursor(row_factory=dict_row) as curseur:

        curseur.execute("""
            SELECT DISTINCT ON (a.id)
                a.id AS agent_id,
                a.nom,
                m.cpu,
                m.ram,
                m.disque,
                m.horodatage
            FROM agents a
            LEFT JOIN mesures m
                ON a.id = m.agent_id
            ORDER BY
                a.id,
                m.horodatage DESC,
                m.id DESC
        """)

        return curseur.fetchall()


def historique_agent(connexion, nom_agent, limite=50):
    """Retourne les dernières mesures d'un agent."""

    if type(limite) is not int or not 1 <= limite <= 1000:
        raise ValueError("Limite invalide")

    with connexion.cursor(row_factory=dict_row) as curseur:

        curseur.execute("""
            SELECT
                a.nom,
                m.cpu,
                m.ram,
                m.disque,
                m.horodatage
            FROM mesures m
            JOIN agents a
                ON m.agent_id = a.id
            WHERE a.nom = %s
            ORDER BY m.horodatage DESC, m.id DESC
            LIMIT %s
        """, (nom_agent, limite))

        return curseur.fetchall()
