# ==========================================# ==========================================
# SAE 302 - Tests de connexion PostgreSQL
# Auteur : Marwan
# ==========================================

from getpass import getpass

import pytest

from database.database import connexion_bdd


@pytest.fixture(scope="session")
def connexion():
    """Ouvre une connexion pour les tests."""

    mot_de_passe = getpass("Mot de passe PostgreSQL : ")

    with connexion_bdd(mot_de_passe) as bdd:
        yield bdd


def test_connexion(connexion):
    """Vérifie que la connexion est ouverte."""

    assert not connexion.closed


def test_identite(connexion):
    """Vérifie la base et le compte utilisés."""

    with connexion.cursor() as curseur:

        curseur.execute(
            "SELECT current_database(), current_user;"
        )

        resultat = curseur.fetchone()

        assert resultat == ("sae302", "sae302_app")


def test_tables(connexion):
    """Vérifie la présence des quatre tables."""

    with connexion.cursor() as curseur:

        curseur.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE';
        """)

        tables = {
            ligne[0] for ligne in curseur.fetchall()
        }

        tables_attendues = {
            "administrateurs",
            "agents",
            "mesures",
            "seuils"
        }

        assert tables_attendues.issubset(tables)

