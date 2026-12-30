# ==========================================
# SAE 302 - Tests des seuils
# Auteur : Marwan
# ==========================================

from getpass import getpass

import pytest

from database.database import connexion_bdd
from database.seuils import (
    definir_seuil,
    consulter_seuils,
    supprimer_seuil
)


@pytest.fixture(scope="module")
def connexion():

    mdp = getpass("Mot de passe PostgreSQL : ")

    with connexion_bdd(mdp) as bdd:
        yield bdd


@pytest.fixture
def bdd(connexion):

    with connexion.transaction(force_rollback=True):
        yield connexion


@pytest.fixture
def admin_id(bdd):

    with bdd.cursor() as curseur:

        curseur.execute("""
            SELECT id FROM administrateurs
            WHERE identifiant = %s
        """, ("admin",))

        resultat = curseur.fetchone()

        assert resultat is not None

        return resultat[0]


def test_creation_seuil(bdd, admin_id):

    seuil_id = definir_seuil(
        bdd, "poste-01", "cpu", 80, admin_id
    )

    assert seuil_id > 0

    resultats = consulter_seuils(bdd, "poste-01")

    assert any(
        ligne["metrique"] == "cpu"
        and ligne["valeur"] == 80
        for ligne in resultats
    )


def test_modification_seuil(bdd, admin_id):

    id1 = definir_seuil(
        bdd, "poste-01", "cpu", 80, admin_id
    )

    id2 = definir_seuil(
        bdd, "poste-01", "cpu", 90, admin_id
    )

    assert id1 == id2

    resultats = consulter_seuils(bdd, "poste-01")

    assert any(
        ligne["metrique"] == "cpu"
        and ligne["valeur"] == 90
        for ligne in resultats
    )


def test_consultation_seuils(bdd, admin_id):

    definir_seuil(
        bdd, "poste-01", "cpu", 80, admin_id
    )

    definir_seuil(
        bdd, "poste-01", "ram", 85, admin_id
    )

    resultats = consulter_seuils(bdd, "poste-01")

    assert len(resultats) >= 2


def test_suppression_seuil(bdd, admin_id):

    definir_seuil(
        bdd, "poste-02", "disque", 95, admin_id
    )

    assert supprimer_seuil(
        bdd, "poste-02", "disque"
    )

    resultats = consulter_seuils(bdd, "poste-02")

    assert all(
        ligne["metrique"] != "disque"
        for ligne in resultats
    )


def test_metrique_invalide(bdd, admin_id):

    with pytest.raises(ValueError):

        definir_seuil(
            bdd, "poste-01", "temperature", 80, admin_id
        )


def test_seuil_superieur(bdd, admin_id):

    with pytest.raises(ValueError):

        definir_seuil(
            bdd, "poste-01", "cpu", 150, admin_id
        )


def test_seuil_negatif(bdd, admin_id):

    with pytest.raises(ValueError):

        definir_seuil(
            bdd, "poste-01", "ram", -10, admin_id
        )


def test_agent_inconnu(bdd, admin_id):

    with pytest.raises(ValueError, match="Agent inconnu"):

        definir_seuil(
            bdd, "poste-inexistant", "cpu", 80, admin_id
        )


def test_admin_inconnu(bdd):

    with pytest.raises(
        ValueError, match="Administrateur inconnu"
    ):

        definir_seuil(
            bdd, "poste-01", "cpu", 80, -1
        )
