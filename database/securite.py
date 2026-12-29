# ==========================================
# SAE 302 - Sécurité des mots de passe
# Auteur : Marwan
# ==========================================

from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError
)


# Initialisation du gestionnaire Argon2id
ph = PasswordHasher()


def hacher_secret(secret: str) -> str:
    """Hache un mot de passe ou un secret d'agent."""

    if not secret:
        raise ValueError("Le secret ne peut pas être vide")

    return ph.hash(secret)


def verifier_secret(empreinte: str, secret: str) -> bool:
    """Vérifie si un secret correspond à son empreinte."""

    try:
        return ph.verify(empreinte, secret)

    except VerifyMismatchError:
        return False

    except (VerificationError, InvalidHashError):
        return False
