# ==========================================
# SAE 302 - Tests des mesures
# Auteur : Marwan
# ==========================================

from getpass import getpass

import pytest

from database.database import connexion_bdd
from database.mesures import (
    valider_mesure,
    enregistrer_mesure
)


@pytest.fixture(scope="module")
def connexion():
    """Ouvre la connexion PostgreSQL pour les tests."""

    mdp = getpass("Mot de passe PostgreSQL : ")

    with connexion_bdd(mdp) as bdd:
        yield bdd


@pytest.fixture
def bdd(connexion):
    """Annule les modifications après chaque test."""

    with connexion.transaction(force_rollback=True):
        yield connexion


def test_valeur_correcte():

    assert valider_mesure(45.5)


def test_valeur_negative():

    assert not valider_mesure(-10)


def test_valeur_superieure():

    assert not valider_mesure(150)


def test_valeur_texte():

    assert not valider_mesure("bonjour")


def test_valeur_nulle():

    assert not valider_mesure(None)


def test_enregistrement_mesure(bdd):

    mesure_id = enregistrer_mesure(
        bdd, "poste-01", 45, 65, 80
    )

    with bdd.cursor() as curseur:

        curseur.execute("""
            SELECT a.nom, m.cpu, m.ram, m.disque
            FROM mesures m
            JOIN agents a ON m.agent_id = a.id
            WHERE m.id = %s
        """, (mesure_id,))

        resultat = curseur.fetchone()

        assert resultat == ("poste-01", 45, 65, 80)


def test_agent_inconnu(bdd):

    with pytest.raises(ValueError, match="Agent inconnu"):

        enregistrer_mesure(
            bdd, "poste-inexistant", 40, 50, 60
        )


def test_cpu_invalide(bdd):

    with pytest.raises(ValueError, match="CPU"):

        enregistrer_mesure(
            bdd, "poste-01", 150, 50, 60
        )


def test_ram_invalide(bdd):

    with pytest.raises(ValueError, match="RAM"):

        enregistrer_mesure(
            bdd, "poste-01", 40, -5, 60
        )


def test_disque_invalide(bdd):

    with pytest.raises(ValueError, match="disque"):

        enregistrer_mesure(
            bdd, "poste-02", 40, 50, 110
        )


def test_derniere_activite(bdd):

    mesure_id = enregistrer_mesure(
        bdd, "poste-02", 35, 55, 75
    )

    with bdd.cursor() as curseur:

        curseur.execute("""
            SELECT a.derniere_mesure, m.horodatage
            FROM agents a
            JOIN mesures m ON a.id = m.agent_id
            WHERE m.id = %s
        """, (mesure_id,))

        resultat = curseur.fetchone()

        assert resultat is not None
        assert resultat[0] is not None
        assert resultat[0] == resultat[1]
