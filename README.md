# SAÉ 3.02 - Supervision d'un parc informatique

## Présentation

Projet réalisé dans le cadre de la SAÉ 3.02 « Développer des applications
communicantes » du BUT Réseaux et Télécommunications, 2e année.

L'application permet de surveiller plusieurs ordinateurs depuis un serveur
central : des agents relèvent l'utilisation du processeur, de la mémoire et du
disque, les transmettent au serveur, qui les enregistre et les affiche.

## Équipe

| Étudiant | Pseudonyme GitHub | Responsabilité |
|---|---|---|
| Mayas | mayasazibi87-svg | Serveur et protocole |
| Marwan | Marwan2878 | Données et sécurité |
| Elias | 9syke6 | Interface Web |
| Adam Djada | adamdj91 | Agents et alertes |

## Architecture

```text
Agents Python (psutil)
        |
        | TCP / JSON
        v
Serveur asyncio
        |
        v
Module de stockage
        |
        v
PostgreSQL
        |
        v
Interface Web
```

## Technologies

- Python 3.10 minimum
- TCP, messages JSON délimités par `\n`
- asyncio pour les connexions simultanées
- psutil pour la collecte des métriques
- Argon2 pour la vérification des secrets
- PostgreSQL pour la persistance
- Git, GitHub et Trello

## Installation

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Base de données (une seule fois)

Installer PostgreSQL, puis dans `psql`, connecté avec le compte `postgres` depuis
le dossier du projet, en choisissant deux mots de passe :

```sql
\encoding UTF8
CREATE ROLE sae302_app LOGIN PASSWORD 'mot-de-passe-1';
CREATE ROLE sae302_gestion LOGIN PASSWORD 'mot-de-passe-2';
CREATE DATABASE sae302;
\c sae302
\i database/schema.sql
GRANT SELECT, INSERT ON administrateurs, agents TO sae302_gestion;
```

Copier `.env.example` en `.env`, puis créer l'administrateur et les deux agents
(le script demande le mot de passe de `sae302_gestion`) :

```powershell
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m database.creation_comptes
```

## Démonstration locale

Le serveur et l'interface Web demandent le mot de passe de `sae302_app`. Pour ne pas
le retaper, ajouter une ligne `DB_PASSWORD=...` dans `.env`, qui n'est jamais publié.

Lancer le serveur (terminal 1) :

```powershell
.\.venv\Scripts\python.exe serveur.py
```

Lancer le premier agent (terminal 2) :

```powershell
.\.venv\Scripts\python.exe agent.py
```

Identifiant : `poste-01`

Lancer le deuxième agent (terminal 3) :

```powershell
.\.venv\Scripts\python.exe agent.py
```

Identifiant : `poste-02`

Lancer l'interface Web (terminal 4), puis ouvrir <http://127.0.0.1:5000> :

```powershell
.\.venv\Scripts\python.exe -m web.app
```

Les secrets sont saisis au clavier et ne sont jamais publiés dans le dépôt.

## Fonctionnalités réseau

- Collecte du CPU, de la mémoire et du disque avec psutil
- Communication TCP avec messages JSON
- Gestion de plusieurs agents simultanément
- Authentification des agents avec Argon2
- Validation des mesures avant enregistrement
- Gestion propre des déconnexions
- Reconnexion automatique avec délai progressif
- Journalisation dans `serveur.log`

## Interface Web

![Tableau de bord](docs/interface.png)

- Connexion administrateur
- Dernière valeur de chaque agent, rafraîchie toutes les 5 secondes
- Historique et courbes sur 15 min, 1 h, 24 h ou 7 jours
- Réglage des seuils par agent
- Signalement visuel : normal, alerte, silencieux (aucune mesure depuis 30 s)

Pour travailler l'interface sans base ni serveur, avec des données simulées :

```powershell
.\.venv\Scripts\python.exe -m web.demo
```

| Fichier | Rôle |
|---|---|
| `web/app.py` | Pages, sécurité, états et API JSON |
| `web/bdd.py` | Accès aux données, par le module `database` |
| `web/static/` | Cartes, courbes et mise en forme |
| `web/demo.py` | Agents simulés |

Limites : pas de HTTPS, donc le site n'écoute que sur la machine locale ; pas de blocage
après plusieurs mots de passe faux. Courbes : Chart.js 4.4.9 (licence MIT), inclus dans le projet.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_web.py
```

Les autres tests demandent la base : ajouter `-s` pour pouvoir saisir les mots de passe.

## Documentation technique

[Documentation du protocole](docs/protocole.md)
