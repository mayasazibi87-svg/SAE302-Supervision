# ==========================================
# SAE 302 - Tests des alertes
# Auteur : Marwan
# ==========================================

import pytest

from database.alertes import detecter_alertes


def test_aucune_alerte():

    mesures = {"cpu": 50, "ram": 60, "disque": 40}

    seuils = [
        {"metrique": "cpu", "valeur": 80},
        {"metrique": "ram", "valeur": 85}
    ]

    assert detecter_alertes(mesures, seuils) == []


def test_alerte_cpu():

    mesures = {"cpu": 95}

    seuils = [
        {"metrique": "cpu", "valeur": 80}
    ]

    alertes = detecter_alertes(mesures, seuils)

    assert len(alertes) == 1
    assert alertes[0]["metrique"] == "cpu"
    assert alertes[0]["depassement"] == 15


def test_alerte_ram():

    mesures = {"ram": 90}

    seuils = [
        {"metrique": "ram", "valeur": 85}
    ]

    alertes = detecter_alertes(mesures, seuils)

    assert len(alertes) == 1
    assert alertes[0]["metrique"] == "ram"


def test_alerte_disque():

    mesures = {"disque": 98}

    seuils = [
        {"metrique": "disque", "valeur": 90}
    ]

    alertes = detecter_alertes(mesures, seuils)

    assert len(alertes) == 1
    assert alertes[0]["metrique"] == "disque"


def test_alertes_multiples():

    mesures = {"cpu": 95, "ram": 90, "disque": 99}

    seuils = [
        {"metrique": "cpu", "valeur": 80},
        {"metrique": "ram", "valeur": 85},
        {"metrique": "disque", "valeur": 90}
    ]

    alertes = detecter_alertes(mesures, seuils)

    assert len(alertes) == 3


def test_seuil_egal():

    mesures = {"cpu": 80}

    seuils = [
        {"metrique": "cpu", "valeur": 80}
    ]

    assert detecter_alertes(mesures, seuils) == []


def test_aucun_seuil():

    mesures = {"cpu": 95}

    assert detecter_alertes(mesures, []) == []


def test_mesure_invalide():

    mesures = {"cpu": 150}

    seuils = [
        {"metrique": "cpu", "valeur": 80}
    ]

    with pytest.raises(ValueError):

        detecter_alertes(mesures, seuils)


def test_mesure_manquante():

    mesures = {"ram": 60}

    seuils = [
        {"metrique": "cpu", "valeur": 80}
    ]

    with pytest.raises(ValueError):

        detecter_alertes(mesures, seuils)


def test_metrique_inconnue():

    mesures = {"temperature": 50}

    seuils = [
        {"metrique": "temperature", "valeur": 40}
    ]

    with pytest.raises(ValueError):

        detecter_alertes(mesures, seuils)
