# ==========================================
# SAE 302 - Authentification
# Auteur : Marwan
# ==========================================

from database.securite import verifier_secret


def authentifier_admin(connexion, identifiant, mot_de_passe):
    """Vérifie les identifiants d'un administrateur."""

    if not identifiant or not mot_de_passe:
        return False

    with connexion.cursor() as curseur:

        curseur.execute("""
            SELECT mot_de_passe_hash
            FROM administrateurs
            WHERE identifiant = %s
        """, (identifiant,))

        resultat = curseur.fetchone()

        if resultat is None:
            return False

        empreinte = resultat[0]

        return verifier_secret(empreinte, mot_de_passe)


def authentifier_agent(connexion, nom, secret):
    """Vérifie les identifiants d'un agent."""

    if not nom or not secret:
        return False

    with connexion.cursor() as curseur:

        curseur.execute("""
            SELECT secret_hash
            FROM agents
            WHERE nom = %s
        """, (nom,))

        resultat = curseur.fetchone()

        if resultat is None:
            return False

        empreinte = resultat[0]

        return verifier_secret(empreinte, secret)
