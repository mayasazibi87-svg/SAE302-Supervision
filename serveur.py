import asyncio
import logging

from datetime import datetime, timezone

from protocole import (
    HOTE,
    PORT,
    TAILLE_MAX,
    envoyer,
    recevoir,
    fermer,
    MessageInvalide
)

from stockage import (
    verifier_agent,
    enregistrer_mesure,
    StockageIndisponible
)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("serveur.log", encoding="utf-8")
    ]
)


agents_connectes = set()


def mesures_valides(message):

    for nom in ["cpu", "memoire", "disque"]:

        valeur = message.get(nom)

        if type(valeur) not in (int, float):
            return False

        if not 0 <= valeur <= 100:
            return False

    return True


async def envoyer_erreur(writer, code):

    await envoyer(writer, {"type": "erreur", "code": code})


async def gerer_agent(reader, writer):

    identifiant = None

    logging.info("Nouvelle connexion : %s", writer.get_extra_info("peername"))

    try:

        message = await asyncio.wait_for(recevoir(reader), timeout=10)

        if message is None:
            return

        if message.get("type") != "auth":
            await envoyer_erreur(writer, "AUTH_REQUISE")
            return

        nom = message.get("agent_id")
        secret = message.get("secret")

        if (
            not isinstance(nom, str)
            or not isinstance(secret, str)
            or not 1 <= len(nom) <= 64
            or not 1 <= len(secret) <= 256
        ):
            await envoyer_erreur(writer, "AUTH_REFUSEE")
            return

        autorise = await asyncio.to_thread(verifier_agent, nom, secret)

        if not autorise:
            logging.warning("Authentification refusee")
            await envoyer_erreur(writer, "AUTH_REFUSEE")
            return

        if nom in agents_connectes:
            await envoyer_erreur(writer, "AGENT_DEJA_CONNECTE")
            return

        identifiant = nom
        agents_connectes.add(identifiant)

        logging.info("Agent connecte : %s", identifiant)
        logging.info("Nombre d'agents : %s", len(agents_connectes))

        await envoyer(writer, {"type": "ok", "pour": "auth"})

        while True:

            message = await asyncio.wait_for(recevoir(reader), timeout=60)

            if message is None:
                break

            commande = message.get("type")

            if commande == "quitter":
                await envoyer(writer, {"type": "ok", "pour": "quitter"})
                break

            if commande != "mesure":
                await envoyer_erreur(writer, "COMMANDE_INCONNUE")
                continue

            if not mesures_valides(message):
                await envoyer_erreur(writer, "MESURE_INVALIDE")
                continue

            date = datetime.now(timezone.utc)

            mesures = {
                "cpu": message["cpu"],
                "memoire": message["memoire"],
                "disque": message["disque"]
            }

            await asyncio.to_thread(
                enregistrer_mesure, identifiant, date, mesures
            )

            await envoyer(writer, {"type": "ok", "pour": "mesure"})

    except (
        asyncio.TimeoutError,
        MessageInvalide,
        StockageIndisponible
    ) as erreur:

        if isinstance(erreur, asyncio.TimeoutError):
            code = "DELAI_DEPASSE"

        elif isinstance(erreur, MessageInvalide):
            code = "MESSAGE_INVALIDE"

        else:
            code = "STOCKAGE_INDISPONIBLE"

        logging.warning("Erreur : %s", code)

        try:
            await envoyer_erreur(writer, code)

        except (OSError, asyncio.TimeoutError):
            pass

    except OSError:
        logging.warning("Connexion interrompue")

    finally:

        if identifiant is not None:
            agents_connectes.discard(identifiant)
            logging.info("Agent deconnecte : %s", identifiant)
            logging.info("Nombre d'agents : %s", len(agents_connectes))

        await fermer(writer)


async def main():

    serveur = await asyncio.start_server(
        gerer_agent, HOTE, PORT, limit=TAILLE_MAX
    )

    logging.info("==============================")
    logging.info(" SERVEUR DE SUPERVISION")
    logging.info(" Adresse : %s", HOTE)
    logging.info(" Port : %s", PORT)
    logging.info(" En attente des agents...")
    logging.info("==============================")

    async with serveur:
        await serveur.serve_forever()


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        logging.info("Arret du serveur")
