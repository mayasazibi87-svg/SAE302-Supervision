# ==========================================
# SAE 302 - Tests de sécurité Argon2
# Auteur : Marwan
# ==========================================

import secrets

import pytest

from database.securite import (
    hacher_secret,
    verifier_secret
)


def test_hachage():
    """Vérifie que le secret est haché."""

    secret = secrets.token_urlsafe(24)
    empreinte = hacher_secret(secret)

    assert empreinte != secret
    assert empreinte.startswith("$argon2id$")


def test_secret_correct():
    """Vérifie qu'un bon secret est accepté."""

    secret = secrets.token_urlsafe(24)
    empreinte = hacher_secret(secret)

    assert verifier_secret(empreinte, secret)


def test_secret_incorrect():
    """Vérifie qu'un mauvais secret est refusé."""

    secret = secrets.token_urlsafe(24)
    empreinte = hacher_secret(secret)

    mauvais_secret = secret + "X"

    assert not verifier_secret(empreinte, mauvais_secret)


def test_salage():
    """Vérifie que deux hachages sont différents."""

    secret = secrets.token_urlsafe(24)

    empreinte1 = hacher_secret(secret)
    empreinte2 = hacher_secret(secret)

    assert empreinte1 != empreinte2


def test_secret_vide():
    """Vérifie le refus d'un secret vide."""

    with pytest.raises(ValueError):
        hacher_secret("")


def test_empreinte_invalide():
    """Vérifie la gestion d'une empreinte invalide."""

    secret = secrets.token_urlsafe(24)

    assert not verifier_secret("empreinte_invalide", secret)
