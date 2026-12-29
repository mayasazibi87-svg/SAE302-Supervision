# Documentation du protocole réseau

## 1. Objectif

Ce protocole permet aux agents de supervision de transmettre
les métriques de leurs machines au serveur central.

## 2. Technologies

- Langage : Python 3.10 minimum
- Transport : TCP
- Adresse de démonstration : 127.0.0.1
- Port : 9000
- Encodage : UTF-8
- Format : JSON
- Délimiteur : retour à la ligne \n
- Taille maximale : 4096 octets par message
- Intervalle de collecte : 5 secondes

## 3. Justification du choix de TCP

TCP garantit un flux d'octets ordonné et retransmet les
segments perdus. UDP aurait été envisageable, car la perte
d'une mesure est acceptable, mais TCP simplifie
l'authentification et la confirmation de réception.
TCP ne garantit pas l'enregistrement en base.

## 4. Authentification

L'agent envoie son identifiant et son secret.

{"type":"auth","agent_id":"poste-01","secret":"EXEMPLE_NON_VALIDE"}

Réponses possibles :

{"type":"ok","pour":"auth"}
{"type":"erreur","code":"AUTH_REFUSEE"}

Les secrets sont vérifiés avec Argon2.

## 5. Envoi des mesures

{"type":"mesure","cpu":25.4,"memoire":64.2,"disque":72.5}

Chaque valeur est comprise entre 0 et 100. Le serveur associe
la mesure à l'identifiant de la session authentifiée et
horodate en UTC.

Réponse : {"type":"ok","pour":"mesure"}

## 6. Déconnexion

{"type":"quitter"} puis {"type":"ok","pour":"quitter"}

## 7. Codes d'erreur

| Code | Signification |
|---|---|
| AUTH_REQUISE | Authentification obligatoire |
| AUTH_REFUSEE | Identifiant ou secret incorrect |
| AGENT_DEJA_CONNECTE | Agent déjà connecté |
| MESSAGE_INVALIDE | Message JSON incorrect |
| MESURE_INVALIDE | Mesure incorrecte |
| COMMANDE_INCONNUE | Commande non reconnue |
| DELAI_DEPASSE | Délai de réception dépassé |
| STOCKAGE_INDISPONIBLE | Service de stockage indisponible |

## 8. Connexions et reconnexion

Le serveur utilise asyncio pour gérer plusieurs agents
simultanément. Délai d'authentification : 10 secondes.
Délai d'attente d'un message : 60 secondes.
En cas de panne, l'agent réessaie après 1, 2, 4, 8, 16
puis 30 secondes au maximum. Les anciennes mesures ne sont
pas rejouées.

## 9. Sécurité et limites

Les secrets ne sont jamais stockés en clair. Les entrées
reçues sont contrôlées avant traitement. Les journaux ne
contiennent pas les secrets. La démonstration locale utilise
la boucle locale ; un déploiement réseau nécessiterait TLS
avec vérification du certificat.
