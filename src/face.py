import math

import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

CONFIANCA_MINIMA = 0.6


def criar_detetor(caminho_modelo):
    """Cria o Face Detector do MediaPipe (API Tasks) em modo de video"""
    with open(caminho_modelo, "rb") as ficheiro:
        modelo = ficheiro.read()

    opcoes = vision.FaceDetectorOptions(
        base_options=python.BaseOptions(model_asset_buffer=modelo),
        running_mode=vision.RunningMode.VIDEO,
        min_detection_confidence=CONFIANCA_MINIMA)

    return vision.FaceDetector.create_from_options(opcoes)


def detetar_face(detetor, imagem_mp, tempo_ms):
    """Procura faces e devolve os dados da maior (a pessoa mais perto da camara)
    Devolve None se nao houver nenhuma face
    """
    resultado = detetor.detect_for_video(imagem_mp, tempo_ms)

    maior = None
    maior_largura = 0
    for detecao in resultado.detections:
        if detecao.bounding_box.width > maior_largura:
            maior_largura = detecao.bounding_box.width
            maior = detecao

    if maior is None:
        return None

    #os pontos vem entre 0 e 1, por isso multiplicam-se pelo tamanho da imagem
    #ponto 0 = olho do lado esquerdo da imagem, ponto 1 = olho do lado direito
    olho1 = maior.keypoints[0]
    olho2 = maior.keypoints[1]
    x1 = olho1.x * imagem_mp.width
    y1 = olho1.y * imagem_mp.height
    x2 = olho2.x * imagem_mp.width
    y2 = olho2.y * imagem_mp.height

    face = {
        "x": (x1 + x2) / 2,
        "y": (y1 + y2) / 2,
        "largura": maior_largura,
        "angulo": math.degrees(math.atan2(y2 - y1, x2 - x1))}

    return face


def suavizar(anterior, atual, peso=0.5):
    """Mistura a face anterior com a atual, para o chapeu nao tremer
    peso = importancia da face atual (1 = sem suavizacao)
    """
    if anterior is None or atual is None:
        return atual

    suave = {}
    for campo in atual:
        suave[campo] = anterior[campo] * (1 - peso) + atual[campo] * peso
    return suave
