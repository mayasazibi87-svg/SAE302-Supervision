# ==========================================
# SAE 302 - Supervision d'un parc informatique
# Auteur : Marwan
# Connexion à PostgreSQL
# ==========================================

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Localisation du dossier principal du projet
RACINE = Path(__file__).resolve().parents[1]

# Chargement des paramètres de connexion
load_dotenv(RACINE / ".env")


def connexion_bdd(mot_de_passe):
    """Établit une connexion à PostgreSQL."""

    connexion = psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=mot_de_passe,
        connect_timeout=5
    )

    return connexion
