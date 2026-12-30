# ==========================================
# SAE 302 - Tests de la politique de rétention
# Auteur : Marwan
# ==========================================

from getpass import getpass

import pytest

from database.database import connexion_bdd
from database.purge import (
    valider_duree,
    compter_mesures_anciennes,
    simuler_purge
)


@pytest.fixture(scope="module")
def connexion():

    mdp = getpass("Mot de passe PostgreSQL : ")

    with connexion_bdd(mdp) as bdd:
        yield bdd


def test_duree_valide():

    assert valider_duree(30) is None


def test_duree_negative():

    with pytest.raises(ValueError):
        valider_duree(-10)


def test_duree_nulle():

    with pytest.raises(ValueError):
        valider_duree(0)


def test_duree_texte():

    with pytest.raises(ValueError):
        valider_duree("30")


def test_duree_decimale():

    with pytest.raises(ValueError):
        valider_duree(2.5)


def test_comptage(connexion):

    nombre = compter_mesures_anciennes(
        connexion, 30
    )

    assert isinstance(nombre, int)
    assert nombre >= 0


def test_mesure_ancienne(connexion):

    with connexion.transaction(force_rollback=True):

        avant = compter_mesures_anciennes(
            connexion, 30
        )

        with connexion.cursor() as curseur:

            curseur.execute("""
                INSERT INTO mesures
                (agent_id, cpu, ram, disque, horodatage)

                SELECT id, 40, 50, 60,
                       NOW() - INTERVAL '45 days'

                FROM agents
                WHERE nom = 'poste-01'
            """)

        apres = compter_mesures_anciennes(
            connexion, 30
        )

        assert apres == avant + 1


def test_simulation_sans_suppression(connexion):

    with connexion.cursor() as curseur:

        curseur.execute("SELECT COUNT(*) FROM mesures")
        avant = curseur.fetchone()[0]

        simuler_purge(connexion, 30)

        curseur.execute("SELECT COUNT(*) FROM mesures")
        apres = curseur.fetchone()[0]

        assert avant == apres
