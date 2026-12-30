"""Lance le site avec quatre agents SIMULÉS, sans PostgreSQL ni serveur TCP.
Utile pour travailler l'interface seul, pas pour la démonstration finale.
Lancement, depuis la racine du projet : python -m web.demo"""
import math
import random
import threading
import time
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone

from database.securite import hacher_secret, verifier_secret
from web import bdd
from web.app import METRIQUES, app

COMPTE, MOT_DE_PASSE = "admin", "demo-sae302-local"
EMPREINTE = hacher_secret(MOT_DE_PASSE)

# Les "tables", en mémoire
AGENTS, MESURES, SEUILS = {}, {}, {}

#    nom, moyennes cpu / ram / disque, seuils
PARC = [
    ("demo-01", (22, 48, 55), {"cpu": 80, "ram": 80, "disque": 90}),
    ("demo-02", (62, 78, 61), {"cpu": 85, "ram": 72, "disque": 90}),
    ("demo-03", (15, 41, 93), {"disque": 90}),
    ("demo-04", (30, 52, 47), {}),                      # s'arrête : agent silencieux
]


# ---------- Mêmes fonctions que bdd.py, sur les données en mémoire ----------

class ouvrir:
    def close(self): pass
    def transaction(self): return nullcontext()


def authentifier_admin(_c, identifiant, mot_de_passe):
    return identifiant == COMPTE and verifier_secret(EMPREINTE, mot_de_passe)


def id_admin(_c, _identifiant):
    return 1


def lire_agent(_c, agent_id):
    return {"id": agent_id, "nom": AGENTS[agent_id], "adresse_ip": None} if agent_id in AGENTS else None


def dernieres_mesures(_c):
    vide = {"horodatage": None, **{m: None for m in METRIQUES}}
    return [{"agent_id": i, "nom": nom, **(MESURES[i][-1] if MESURES[i] else vide)} for i, nom in AGENTS.items()]


def mesures_depuis(_c, agent_id, debut):
    return [m for m in MESURES[agent_id] if m["horodatage"] >= debut]


def page_mesures(_c, agent_id, page, taille):
    lignes = MESURES[agent_id][::-1][(page - 1) * taille:page * taille + 1]
    return [dict(ligne) for ligne in lignes[:taille]], len(lignes) > taille


def consulter_seuils(_c, nom):
    return [{"nom": nom, "metrique": m, "valeur": v} for m, v in SEUILS.get(nom, {}).items()]


def definir_seuil(_c, nom, metrique, valeur, _admin_id):
    SEUILS.setdefault(nom, {})[metrique] = valeur


def supprimer_seuil(_c, nom, metrique):
    return SEUILS.get(nom, {}).pop(metrique, None) is not None


def installer():
    """Remplace l'accès à PostgreSQL par les fonctions ci-dessus."""
    for fonction in (ouvrir, authentifier_admin, id_admin, lire_agent, dernieres_mesures, mesures_depuis,
                     page_mesures, consulter_seuils, definir_seuil, supprimer_seuil):
        setattr(bdd, fonction.__name__, fonction)


# ---------- Données simulées ----------

def ajouter(agent_id, instant, cpu, ram, disque):
    MESURES[agent_id].append({"horodatage": instant, "cpu": cpu, "ram": ram, "disque": disque})


def simuler(agent_id, instant):
    cpu, ram, disque = PARC[agent_id - 1][1]
    vague = 12 * math.sin(instant.timestamp() / 900)
    pic = 25 if random.random() < 0.03 else 0
    valeurs = cpu + vague + pic + random.gauss(0, 3), ram + vague / 4 + random.gauss(0, 1), disque + random.gauss(0, 0.1)
    ajouter(agent_id, instant, *(round(min(100, max(0, v)), 1) for v in valeurs))


def preparer():
    """7 jours d'historique : une mesure par minute, puis toutes les 5 s sur les 70 dernières minutes."""
    maintenant = datetime.now(timezone.utc)
    for i, (nom, _, seuils) in enumerate(PARC, start=1):
        AGENTS[i], MESURES[i], SEUILS[nom] = nom, [], dict(seuils)
        for secondes in [*range(7 * 86400, 4200, -60), *range(4200, -1, -5)]:
            arrete = (i == 4 and secondes < 720) or (i == 1 and 1500 <= secondes <= 2000)
            if not arrete:
                simuler(i, maintenant - timedelta(seconds=secondes))


def continuer():
    while True:
        time.sleep(5)
        for i in (1, 2, 3):
            simuler(i, datetime.now(timezone.utc))


if __name__ == "__main__":
    installer()
    preparer()
    threading.Thread(target=continuer, daemon=True).start()
    print(f"Ouvre http://127.0.0.1:5000  (identifiant : {COMPTE}, mot de passe : {MOT_DE_PASSE})")
    app.run(host="127.0.0.1", port=5000)
