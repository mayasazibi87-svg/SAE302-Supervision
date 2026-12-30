# ==========================================
# SAE 302 - Tests de l'historique
# Auteur : Marwan
# ==========================================

from getpass import getpass

import pytest

from database.database import connexion_bdd
from database.historique import (
    dernieres_mesures,
    historique_agent
)


@pytest.fixture(scope="module")
def connexion():

    mdp = getpass("Mot de passe PostgreSQL : ")

    with connexion_bdd(mdp) as bdd:
        yield bdd


def test_derniers_agents(connexion):

    resultats = dernieres_mesures(connexion)

    noms = {ligne["nom"] for ligne in resultats}

    assert "poste-01" in noms
    assert "poste-02" in noms


def test_une_mesure_par_agent(connexion):

    resultats = dernieres_mesures(connexion)

    noms = [ligne["nom"] for ligne in resultats]

    assert len(noms) == len(set(noms))


def test_historique_agent(connexion):

    resultats = historique_agent(
        connexion, "poste-01"
    )

    assert len(resultats) >= 3

    assert all(
        ligne["nom"] == "poste-01"
        for ligne in resultats
    )


def test_limite(connexion):

    resultats = historique_agent(
        connexion, "poste-02", 2
    )

    assert len(resultats) == 2


def test_ordre_chronologique(connexion):

    resultats = historique_agent(
        connexion, "poste-01"
    )

    dates = [
        ligne["horodatage"]
        for ligne in resultats
    ]

    assert dates == sorted(dates, reverse=True)


def test_agent_inconnu(connexion):

    resultats = historique_agent(
        connexion, "poste-inexistant"
    )

    assert resultats == []


def test_limite_invalide(connexion):

    with pytest.raises(ValueError):

        historique_agent(
            connexion, "poste-01", -5
        )
