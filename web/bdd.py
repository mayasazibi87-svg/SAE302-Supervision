"""Données du site. Presque tout vient du module database ; seules trois lectures
propres à l'interface (fiche, période, pages) sont écrites ici."""
import os
from getpass import getpass

from psycopg.rows import dict_row

# Fonctions du module database, utilisées telles quelles par app.py
from database.authentification import authentifier_admin  # noqa: F401
from database.database import connexion_bdd
from database.historique import dernieres_mesures  # noqa: F401
from database.seuils import consulter_seuils, definir_seuil, supprimer_seuil  # noqa: F401

_mot_de_passe = None


def demander_mot_de_passe():
    """Lu dans DB_PASSWORD (variable ou fichier .env), sinon saisi au clavier."""
    global _mot_de_passe
    _mot_de_passe = os.environ.get("DB_PASSWORD") or getpass("Mot de passe PostgreSQL : ")


def ouvrir():
    connexion = connexion_bdd(_mot_de_passe)
    # Sans cela, une simple lecture ouvre une transaction et les seuils ne seraient jamais validés.
    connexion.autocommit = True
    return connexion


def _lire(connexion, sql, valeurs):
    """Requête préparée : les valeurs sont envoyées à part, jamais collées dans le texte SQL."""
    with connexion.cursor(row_factory=dict_row) as curseur:
        return curseur.execute(sql, valeurs).fetchall()


def id_admin(connexion, identifiant):
    return _lire(connexion, "SELECT id FROM administrateurs WHERE identifiant = %s", (identifiant,))[0]["id"]


def lire_agent(connexion, agent_id):
    lignes = _lire(connexion, "SELECT id, nom, host(adresse_ip) AS adresse_ip FROM agents WHERE id = %s",
                   (agent_id,))
    return lignes[0] if lignes else None


def mesures_depuis(connexion, agent_id, debut):
    return _lire(connexion, """
        SELECT horodatage, cpu::float8 AS cpu, ram::float8 AS ram, disque::float8 AS disque
        FROM mesures WHERE agent_id = %s AND horodatage >= %s ORDER BY horodatage""", (agent_id, debut))


def page_mesures(connexion, agent_id, page, taille):
    """Les plus récentes d'abord. On lit une ligne de plus pour savoir s'il reste une page."""
    lignes = _lire(connexion, """
        SELECT horodatage, cpu::float8 AS cpu, ram::float8 AS ram, disque::float8 AS disque
        FROM mesures WHERE agent_id = %s ORDER BY horodatage DESC, id DESC LIMIT %s OFFSET %s""",
        (agent_id, taille + 1, (page - 1) * taille))
    return lignes[:taille], len(lignes) > taille
