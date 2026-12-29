# ==========================================
# SAE 302 - Tests des statistiques
# Auteur : Marwan
# ==========================================

from datetime import datetime, timedelta, timezone
from getpass import getpass

import pytest

from database.database import connexion_bdd
from database.statistiques import statistiques_agent


@pytest.fixture(scope="module")
def connexion():

    mdp = getpass("Mot de passe PostgreSQL : ")

    with connexion_bdd(mdp) as bdd:
        yield bdd


def test_statistiques_agent(connexion):

    resultat = statistiques_agent(
        connexion, "poste-01"
    )

    assert resultat is not None
    assert resultat["nom"] == "poste-01"


def test_nombre_mesures(connexion):

    resultat = statistiques_agent(
        connexion, "poste-01"
    )

    assert resultat["nombre_mesures"] >= 3


def test_statistiques_cpu(connexion):

    resultat = statistiques_agent(
        connexion, "poste-01"
    )

    assert resultat["cpu_min"] <= resultat["cpu_moyen"]
    assert resultat["cpu_moyen"] <= resultat["cpu_max"]


def test_statistiques_ram(connexion):

    resultat = statistiques_agent(
        connexion, "poste-02"
    )

    assert resultat["ram_min"] <= resultat["ram_moyenne"]
    assert resultat["ram_moyenne"] <= resultat["ram_max"]


def test_statistiques_disque(connexion):

    resultat = statistiques_agent(
        connexion, "poste-02"
    )

    assert resultat["disque_min"] <= resultat["disque_moyen"]
    assert resultat["disque_moyen"] <= resultat["disque_max"]


def test_agent_inconnu(connexion):

    resultat = statistiques_agent(
        connexion, "poste-inexistant"
    )

    assert resultat is None


def test_periode_invalide(connexion):

    maintenant = datetime.now(timezone.utc)

    with pytest.raises(ValueError):

        statistiques_agent(
            connexion,
            "poste-01",
            maintenant,
            maintenant - timedelta(days=1)
        )


def test_periode_sans_mesure(connexion):

    demain = datetime.now(timezone.utc) + timedelta(days=1)

    resultat = statistiques_agent(
        connexion,
        "poste-01",
        demain,
        demain + timedelta(days=1)
    )

    assert resultat is None
