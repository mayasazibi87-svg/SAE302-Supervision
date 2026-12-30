"""Tests de l'interface Web, sur des données en mémoire (aucune base nécessaire)."""
import re
from datetime import datetime, timedelta, timezone

import pytest

from web import demo
from web.app import app


@pytest.fixture
def client():
    demo.installer()
    for table in (demo.AGENTS, demo.MESURES, demo.SEUILS):
        table.clear()
    return app.test_client()


def agent(numero, *mesures, **seuils):
    """Ajoute un agent. Une mesure = (âge en secondes, cpu, ram, disque)."""
    nom = f"poste-0{numero}"
    demo.AGENTS[numero], demo.MESURES[numero], demo.SEUILS[nom] = nom, [], seuils
    for age, *valeurs in mesures:
        demo.ajouter(numero, datetime.now(timezone.utc) - timedelta(seconds=age), *valeurs)


def jeton(client, page="/connexion"):
    return re.search(r'name="jeton" value="(\w+)"', client.get(page).text).group(1)


def se_connecter(client, mot_de_passe=demo.MOT_DE_PASSE, identifiant=demo.COMPTE):
    return client.post("/connexion", data={"jeton": jeton(client), "identifiant": identifiant,
                                           "mot_de_passe": mot_de_passe})


@pytest.mark.parametrize("page", ["/", "/seuils", "/agents/1"])
def test_page_protegee(client, page):
    assert client.get(page).headers["Location"] == "/connexion"


@pytest.mark.parametrize("page", ["/api/agents", "/api/agents/1/historique"])
def test_api_protegee(client, page):
    assert client.get(page).status_code == 401


def test_connexion_puis_deconnexion(client):
    assert se_connecter(client, "faux").status_code == 401
    assert client.get("/").status_code == 302
    assert se_connecter(client).status_code == 302
    assert client.get("/").status_code == 200
    agent(1)
    client.post("/deconnexion", data={"jeton": jeton(client, "/seuils")})
    assert client.get("/").status_code == 302


def test_formulaire_sans_jeton(client):
    se_connecter(client)
    assert client.post("/seuils", data={"1-cpu": 1}).status_code == 400


def test_etats(client):
    agent(1, (500, 99, 20, 30), (0, 10, 20, 30), cpu=80)     # l'ancienne mesure ne compte pas
    agent(2, (0, 80, 20, 30), cpu=80)                        # pile sur le seuil : pas encore d'alerte
    agent(3, (0, 80.1, 20, 30), cpu=80)
    agent(4, (60, 99, 20, 30), cpu=80)                       # trop vieux : silencieux
    agent(5)                                                 # jamais connecté
    agent(6, (0, 99, 99, 99))                                # aucun seuil réglé
    se_connecter(client)
    agents = client.get("/api/agents").json
    assert [a["etat"] for a in agents] == ["normal", "normal", "alerte", "silencieux", "silencieux", "normal"]
    assert agents[4]["age"] is None


def test_modifier_puis_effacer_un_seuil(client):
    agent(1, (0, 50, 20, 30))
    se_connecter(client)
    champs = {"1-cpu": "40,5", "1-ram": "", "1-disque": "90", "jeton": jeton(client, "/seuils")}
    assert client.post("/seuils", data=champs).status_code == 302
    assert demo.SEUILS["poste-01"] == {"cpu": 40.5, "disque": 90}
    assert client.get("/api/agents").json[0]["etat"] == "alerte"
    client.post("/seuils", data={**champs, "1-cpu": ""})
    assert client.get("/api/agents").json[0]["etat"] == "normal"


@pytest.mark.parametrize("valeur", ["-1", "101", "abc", "nan", "inf"])
def test_seuil_refuse(client, valeur):
    agent(1, cpu=80)
    se_connecter(client)
    champs = {"1-cpu": valeur, "1-ram": "50", "1-disque": "", "jeton": jeton(client, "/seuils")}
    assert client.post("/seuils", data=champs).status_code == 400
    assert demo.SEUILS["poste-01"] == {"cpu": 80}            # rien n'a été enregistré


def test_historique(client):
    # Une mesure hors période, puis un trou entre 590 et 100 secondes
    agent(1, (7200, 99, 1, 1), (600, 60, 1, 1), (590, 59, 1, 1), (100, 10, 1, 1), (90, 9, 1, 1), cpu=80)
    se_connecter(client)
    reponse = client.get("/api/agents/1/historique?periode=1h").json
    valeurs = [p["cpu"] for p in reponse["points"]]
    assert max(v for v in valeurs if v is not None) == 60
    assert valeurs.count(None) == 1
    assert reponse["seuils"] == {"cpu": 80}
    assert client.get("/api/agents/1/historique?periode=2ans").status_code == 400
    assert client.get("/api/agents/99/historique").status_code == 404


def test_pages_de_l_historique(client):
    agent(1, *[(30 - i, 10, 20, 30) for i in range(30)])
    se_connecter(client)
    page = client.get("/agents/1").text
    assert page.count("<tr>") == 26                          # 25 mesures et l'en-tête
    assert datetime.now().strftime("%d/%m/%Y") in page       # heure locale, pas UTC
    assert client.get("/agents/1?page=2").text.count("<tr>") == 6
    assert client.get("/agents/99").status_code == 404
