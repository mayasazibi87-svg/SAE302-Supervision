import asyncio
import psutil

from pathlib import Path
from getpass import getpass

from protocole import (
    HOTE,
    PORT,
    TAILLE_MAX,
    envoyer,
    recevoir,
    fermer,
    MessageInvalide
)


INTERVALLE = 5


def collecter_mesures():

    cpu = psutil.cpu_percent(interval=0.2)
    memoire = psutil.virtual_memory().percent
    disque = psutil.disk_usage(Path.home().anchor).percent

    return {
        "type": "mesure",
        "cpu": cpu,
        "memoire": memoire,
        "disque": disque
    }


async def attendre_reponse(reader):

    reponse = await asyncio.wait_for(recevoir(reader), timeout=10)

    if reponse is None:
        raise ConnectionError("Le serveur a ferme la connexion")

    return reponse


async def lancer_agent(identifiant, secret):

    delai = 1

    while True:

        writer = None
        en_attente = False

        try:

            print("Connexion au serveur...")

            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(HOTE, PORT, limit=TAILLE_MAX),
                timeout=5
            )

            print("Connexion etablie.")

            await envoyer(writer, {
                "type": "auth",
                "agent_id": identifiant,
                "secret": secret
            })

            reponse = await attendre_reponse(reader)

            if reponse.get("code") == "AUTH_REFUSEE":
                print("Identifiant ou secret incorrect.")
                return

            if reponse.get("type") != "ok" or reponse.get("pour") != "auth":
                raise ConnectionError(
                    reponse.get("code", "Authentification impossible")
                )

            print("Authentification acceptee.")
            print("Agent :", identifiant)

            while True:

                debut = asyncio.get_running_loop().time()

                mesures = await asyncio.to_thread(collecter_mesures)

                print("----------------------------")
                print("CPU :", mesures["cpu"], "%")
                print("RAM :", mesures["memoire"], "%")
                print("Disque :", mesures["disque"], "%")

                await envoyer(writer, mesures)

                reponse = await attendre_reponse(reader)

                if reponse.get("type") == "ok" and reponse.get("pour") == "mesure":
                    print("Mesure acceptee par le serveur.")
                    delai = 1

                elif reponse.get("code") == "MESURE_INVALIDE":
                    print("Mesure refusee.")
                    return

                else:
                    raise ConnectionError(
                        reponse.get("code", "Reponse incorrecte")
                    )

                duree = asyncio.get_running_loop().time() - debut

                en_attente = True
                await asyncio.sleep(max(0, INTERVALLE - duree))
                en_attente = False

        except asyncio.CancelledError:

            if writer is not None and en_attente:

                try:
                    await envoyer(writer, {"type": "quitter"})
                    await asyncio.wait_for(attendre_reponse(reader), timeout=1)

                except (OSError, asyncio.TimeoutError, MessageInvalide):
                    pass

            raise

        except (OSError, asyncio.TimeoutError, MessageInvalide) as erreur:

            print("Probleme de connexion :", erreur)
            print(f"Nouvelle tentative dans {delai} secondes.")

        finally:

            if writer is not None:
                await fermer(writer)

        await asyncio.sleep(delai)
        delai = min(delai * 2, 30)


if __name__ == "__main__":

    print("==============================")
    print(" AGENT DE SUPERVISION")
    print("==============================")

    identifiant = input("Identifiant : ").strip()
    secret = getpass("Secret : ")

    try:
        asyncio.run(lancer_agent(identifiant, secret))

    except KeyboardInterrupt:
        print("\nArret de l'agent.")
