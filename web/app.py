"""Interface Web de supervision : pages et API JSON.
Lancement, depuis la racine du projet : python -m web.app"""
import secrets
import sys
from datetime import datetime, timedelta, timezone
from functools import wraps

import psycopg
from flask import (Flask, abort, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)

from database.alertes import detecter_alertes
from database.mesures import valider_mesure
from web import bdd

METRIQUES = {"cpu": "Processeur", "ram": "Mémoire", "disque": "Disque"}
PERIODES = {"15min": timedelta(minutes=15), "1h": timedelta(hours=1), "24h": timedelta(hours=24), "7j": timedelta(days=7)}
DELAI_SILENCE = 30     # secondes sans mesure avant d'afficher "silencieux"
POINTS_MAX = 240       # points par courbe
LIGNES_PAR_PAGE = 25

app = Flask(__name__)
app.config.update(
    SECRET_KEY=secrets.token_hex(32),  # signe le cookie ; redémarrer le site déconnecte tout le monde
    SESSION_COOKIE_HTTPONLY=True,      # cookie illisible depuis JavaScript
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
)


# ---------- Base de données : une connexion par requête web ----------

def base():
    if "base" not in g:
        g.base = bdd.ouvrir()
    return g.base


@app.teardown_appcontext
def fermer_base(_erreur):
    if "base" in g:
        g.pop("base").close()


# ---------- Sécurité ----------

def connexion_requise(vue):
    """À placer sur chaque page protégée."""
    @wraps(vue)
    def protegee(*args, **kwargs):
        if "admin" not in session:
            if request.path.startswith("/api/"):
                return jsonify(erreur="non connecté"), 401
            return redirect(url_for("connexion"))
        return vue(*args, **kwargs)
    return protegee


@app.before_request
def verifier_jeton():
    """Anti-CSRF : un formulaire n'est accepté que s'il contient le jeton de la session."""
    if request.method == "POST":
        attendu = session.get("jeton", "")
        recu = request.form.get("jeton", "")
        if not attendu or not secrets.compare_digest(attendu.encode(), recu.encode()):
            abort(400)


@app.after_request
def entetes(reponse):
    # Le navigateur refuse tout script qui ne vient pas de notre site.
    reponse.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
    return reponse


@app.context_processor
def variables_communes():
    if "jeton" not in session:
        session["jeton"] = secrets.token_hex(16)
    return {"jeton": session["jeton"], "METRIQUES": METRIQUES}


@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(psycopg.Error)
def erreur(exception):
    code = getattr(exception, "code", None) or 503
    texte = {400: "Formulaire expiré. Recharge la page et recommence.",
             404: "Cette page n'existe pas."}.get(code, "La base de données ne répond pas.")
    return render_template("erreur.html", texte=texte), code


# ---------- États ----------

def en_alerte(valeurs, seuils):
    """Mesures au-dessus de leur seuil. La règle est celle du module database, commune à l'équipe."""
    return {alerte["metrique"] for alerte in detecter_alertes(valeurs, seuils)}


def par_metrique(seuils):
    return {s["metrique"]: float(s["valeur"]) for s in seuils}


def decrire_agent(ligne, seuils, maintenant):
    """Transforme une ligne de la base en données prêtes à afficher."""
    agent = {"id": ligne["agent_id"], "nom": ligne["nom"], "etat": "silencieux", "age": None, "valeurs": {}}
    if ligne["horodatage"] is None:            # agent créé mais jamais connecté
        return agent
    valeurs = {m: float(ligne[m]) for m in METRIQUES}
    alertes, limites = en_alerte(valeurs, seuils), par_metrique(seuils)
    agent["age"] = max(0, int((maintenant - ligne["horodatage"]).total_seconds()))
    agent["valeurs"] = {m: {"valeur": round(v, 1), "seuil": limites.get(m), "alerte": m in alertes}
                        for m, v in valeurs.items()}
    if agent["age"] <= DELAI_SILENCE:
        agent["etat"] = "alerte" if alertes else "normal"
    return agent


def reduire(mesures, debut, duree):
    """Découpe la période en tranches et garde le maximum de chacune, pour ne cacher aucun pic.
    Un trou trop long devient un point vide : la courbe s'interrompt."""
    pas = duree.total_seconds() / POINTS_MAX
    tranches = {}
    for mesure in mesures:
        numero = int((mesure["horodatage"] - debut).total_seconds() // pas)
        tranche = tranches.setdefault(numero, dict(mesure))
        for m in METRIQUES:
            tranche[m] = max(tranche[m], mesure[m])

    points, precedent = [], None
    trou = max(DELAI_SILENCE, 2 * pas)
    for _, tranche in sorted(tranches.items()):
        instant = tranche["horodatage"].timestamp()
        if precedent is not None and instant - precedent > trou:
            points.append({"t": int((precedent + 1) * 1000), **{m: None for m in METRIQUES}})
        points.append({"t": int(instant * 1000), **{m: round(tranche[m], 1) for m in METRIQUES}})
        precedent = instant
    return points


# ---------- Pages ----------

@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    if request.method == "POST":
        identifiant = request.form.get("identifiant", "").strip()
        if bdd.authentifier_admin(base(), identifiant, request.form.get("mot_de_passe", "")):
            session.clear()
            session.permanent = True
            session["admin"] = identifiant
            session["admin_id"] = bdd.id_admin(base(), identifiant)
            return redirect(url_for("tableau"))
        # Même message dans les deux cas : on ne révèle pas si le compte existe.
        flash("Identifiant ou mot de passe incorrect.", "erreur")
        return render_template("connexion.html", identifiant=identifiant), 401
    return render_template("connexion.html", identifiant="")


@app.post("/deconnexion")
@connexion_requise
def deconnexion():
    session.clear()
    return redirect(url_for("connexion"))


@app.get("/")
@connexion_requise
def tableau():
    return render_template("tableau.html")


@app.get("/agents/<int:agent_id>")
@connexion_requise
def agent(agent_id):
    fiche = bdd.lire_agent(base(), agent_id) or abort(404)
    page = min(max(1, request.args.get("page", 1, type=int)), 100000)
    mesures, suite = bdd.page_mesures(base(), agent_id, page, LIGNES_PAR_PAGE)
    seuils_agent = bdd.consulter_seuils(base(), fiche["nom"])
    for mesure in mesures:
        mesure["alertes"] = en_alerte({m: mesure[m] for m in METRIQUES}, seuils_agent)
        mesure["horodatage"] = mesure["horodatage"].astimezone()      # heure locale
    return render_template("agent.html", agent=fiche, mesures=mesures, page=page, suite=suite,
                           periodes=PERIODES)


def seuil_valide(texte):
    try:
        return valider_mesure(float(texte))
    except ValueError:
        return False


@app.route("/seuils", methods=["GET", "POST"])
@connexion_requise
def seuils():
    agents = sorted(bdd.dernieres_mesures(base()), key=lambda a: a["nom"])
    actuels = {a["nom"]: {m: f"{v:g}" for m, v in par_metrique(bdd.consulter_seuils(base(), a["nom"])).items()}
               for a in agents}
    if request.method == "GET":
        return render_template("seuils.html", agents=agents, valeurs=actuels)

    saisis, erreurs = {a["nom"]: dict(actuels[a["nom"]]) for a in agents}, []
    for a in agents:
        for m, libelle in METRIQUES.items():
            champ = f"{a['agent_id']}-{m}"
            if champ in request.form:
                texte = saisis[a["nom"]][m] = request.form[champ].strip().replace(",", ".")
                if texte and not seuil_valide(texte):
                    erreurs.append(f"{a['nom']}, {libelle} : il faut un nombre entre 0 et 100, ou un champ vide.")
    if erreurs:                           # une seule erreur : on n'enregistre rien
        for message in erreurs:
            flash(message, "erreur")
        return render_template("seuils.html", agents=agents, valeurs=saisis), 400

    with base().transaction():            # tout est enregistré, ou rien
        for nom, champs in saisis.items():
            for m, texte in champs.items():
                if texte == actuels[nom].get(m, ""):
                    continue
                if texte:
                    bdd.definir_seuil(base(), nom, m, float(texte), session["admin_id"])
                else:
                    bdd.supprimer_seuil(base(), nom, m)
    flash("Seuils enregistrés.", "succes")
    return redirect(url_for("seuils"))


# ---------- API JSON, appelée par JavaScript ----------

@app.get("/api/agents")
@connexion_requise
def api_agents():
    maintenant = datetime.now(timezone.utc)
    agents = [decrire_agent(ligne, bdd.consulter_seuils(base(), ligne["nom"]), maintenant)
              for ligne in bdd.dernieres_mesures(base())]
    return jsonify(sorted(agents, key=lambda a: a["nom"]))


@app.get("/api/agents/<int:agent_id>/historique")
@connexion_requise
def api_historique(agent_id):
    fiche = bdd.lire_agent(base(), agent_id)
    if not fiche:
        return jsonify(erreur="agent inconnu"), 404
    duree = PERIODES.get(request.args.get("periode", "1h"))
    if duree is None:
        return jsonify(erreur="période inconnue"), 400
    fin = datetime.now(timezone.utc)
    debut = fin - duree
    return jsonify(debut=int(debut.timestamp() * 1000), fin=int(fin.timestamp() * 1000),
                   seuils=par_metrique(bdd.consulter_seuils(base(), fiche["nom"])),
                   points=reduire(bdd.mesures_depuis(base(), agent_id, debut), debut, duree))


if __name__ == "__main__":
    bdd.demander_mot_de_passe()
    try:
        bdd.ouvrir().close()
    except KeyError:
        sys.exit("Fichier .env absent ou incomplet : copier .env.example en .env.")
    except psycopg.OperationalError as probleme:
        sys.exit(f"Connexion à PostgreSQL impossible : {probleme}")
    app.run(host="127.0.0.1", port=5000)
