# ==========================================
# SAE 302 - Statistiques des mesures
# Auteur : Marwan
# ==========================================

from psycopg.rows import dict_row


def statistiques_agent(connexion, nom_agent,
                       debut=None, fin=None):
    """Calcule les statistiques d'un agent."""

    if debut is not None and fin is not None:

        if debut >= fin:
            raise ValueError("Période invalide")

    requete = """
        SELECT
            a.nom,
            COUNT(m.id) AS nombre_mesures,

            MIN(m.cpu) AS cpu_min,
            ROUND(AVG(m.cpu), 2) AS cpu_moyen,
            MAX(m.cpu) AS cpu_max,

            MIN(m.ram) AS ram_min,
            ROUND(AVG(m.ram), 2) AS ram_moyenne,
            MAX(m.ram) AS ram_max,

            MIN(m.disque) AS disque_min,
            ROUND(AVG(m.disque), 2) AS disque_moyen,
            MAX(m.disque) AS disque_max

        FROM mesures m

        JOIN agents a
            ON m.agent_id = a.id

        WHERE a.nom = %s
    """

    parametres = [nom_agent]

    if debut is not None:
        requete += " AND m.horodatage >= %s"
        parametres.append(debut)

    if fin is not None:
        requete += " AND m.horodatage < %s"
        parametres.append(fin)

    requete += " GROUP BY a.nom"

    with connexion.cursor(row_factory=dict_row) as curseur:

        curseur.execute(requete, parametres)

        return curseur.fetchone()
