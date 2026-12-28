import asyncio
import json


HOTE = "127.0.0.1"
PORT = 9000

TAILLE_MAX = 4096


class MessageInvalide(ValueError):
    pass


async def envoyer(writer, message):

    donnees = json.dumps(message, allow_nan=False)
    donnees = (donnees + "\n").encode("utf-8")

    if len(donnees) > TAILLE_MAX:
        raise MessageInvalide("Message trop long")

    writer.write(donnees)
    await asyncio.wait_for(writer.drain(), timeout=5)


async def recevoir(reader):

    try:
        ligne = await reader.readline()

    except ValueError as erreur:
        raise MessageInvalide("Message trop long") from erreur

    if not ligne:
        return None

    if len(ligne) > TAILLE_MAX or not ligne.endswith(b"\n"):
        raise MessageInvalide("Message incomplet")

    try:
        message = json.loads(ligne.decode("utf-8"))

    except (ValueError, RecursionError) as erreur:
        raise MessageInvalide("JSON incorrect") from erreur

    if not isinstance(message, dict):
        raise MessageInvalide("Objet JSON attendu")

    return message


async def fermer(writer):

    writer.close()

    try:
        await asyncio.wait_for(writer.wait_closed(), timeout=2)

    except (OSError, asyncio.TimeoutError):
        writer.transport.abort() 