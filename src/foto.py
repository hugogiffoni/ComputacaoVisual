import os
import time

import cv2

PASTA_FOTOS = os.path.join(os.path.dirname(__file__), "..", "fotos")


def guardar_foto(frame):
    """Guarda o frame na pasta fotos, com a data e a hora no nome
    Devolve o nome do ficheiro ou None se nao conseguir gravar
    """
    nome = time.strftime("foto_%Y-%m-%d_%H-%M-%S.png")

    try:
        os.makedirs(PASTA_FOTOS, exist_ok=True)
        if cv2.imwrite(os.path.join(PASTA_FOTOS, nome), frame):
            return nome
    except (OSError, cv2.error) as erro:
        print(f"Erro ao guardar a foto: {erro}")

    return None
