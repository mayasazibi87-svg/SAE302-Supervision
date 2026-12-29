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

## Démonstration locale

Créer les deux comptes agents :

```powershell
.\.venv\Scripts\python.exe stockage.py
```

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

## Documentation technique

[Documentation du protocole](docs/protocole.md)

## Intégration finale

Le module `stockage.py` provisoire sera remplacé par la couche d'accès à
MariaDB. Les instructions d'installation de MariaDB et de l'interface Web
seront complétées par leurs responsables.
