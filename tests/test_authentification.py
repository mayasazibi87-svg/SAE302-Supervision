# ==========================================
# SAE 302 - Tests d'authentification
# Auteur : Marwan
# ==========================================

import secrets

from getpass import getpass

import pytest

from database.database import connexion_bdd

from database.authentification import (
    authentifier_admin,
    authentifier_agent
)


@pytest.fixture(scope="session")
def connexion():

    mdp = getpass("Mot de passe PostgreSQL : ")

    with connexion_bdd(mdp) as bdd:
        yield bdd


def test_admin_correct(connexion):

    mdp = getpass("Mot de passe admin : ")

    assert authentifier_admin(
        connexion, "admin", mdp
    )


def test_admin_incorrect(connexion):

    mauvais_mdp = secrets.token_urlsafe(32)

    assert not authentifier_admin(
        connexion, "admin", mauvais_mdp
    )


def test_admin_inconnu(connexion):

    assert not authentifier_admin(
        connexion,
        "utilisateur_inexistant",
        secrets.token_urlsafe(32)
    )


def test_agent_01(connexion):

    secret = getpass("Secret poste-01 : ")

    assert authentifier_agent(
        connexion, "poste-01", secret
    )


def test_agent_02(connexion):

    secret = getpass("Secret poste-02 : ")

    assert authentifier_agent(
        connexion, "poste-02", secret
    )


def test_agent_incorrect(connexion):

    mauvais_secret = secrets.token_urlsafe(32)

    assert not authentifier_agent(
        connexion, "poste-01", mauvais_secret
    )


def test_agent_inconnu(connexion):

    assert not authentifier_agent(
        connexion,
        "poste-inexistant",
        secrets.token_urlsafe(32)
    )


def test_identifiants_vides(connexion):

    assert not authentifier_admin(
        connexion, "", ""
    )

    assert not authentifier_agent(
        connexion, "", ""
    )
