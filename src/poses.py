import math

from mediapipe.tasks import python
from mediapipe.tasks.python import vision

VISIBILIDADE_MINIMA = 0.5

#graus que os ombros tem de inclinar para contar como tronco inclinado
INCLINACAO_MINIMA = 15

#as poses mudam devagar, por isso o modelo so corre de 3 em 3 frames
FRAMES_ENTRE_POSES = 3

#numeros dos pontos do corpo no Pose Landmarker (ao todo sao 33)
NARIZ = 0
OMBROS = (11, 12)
PULSOS = (15, 16)

#texto que aparece no ecra para cada pose
NOMES_POSES = {
    "bracos_no_ar": "bracos no ar",
    "braco_no_ar": "um braco no ar",
    "mao_na_cabeca": "mao na cabeca",
    "pose_t": "bracos em T",
    "inclinado_esquerda": "inclinado para a esquerda",
    "inclinado_direita": "inclinado para a direita"}


def criar_detetor_pose(caminho_modelo):
    """Cria o Pose Landmarker do MediaPipe (API Tasks) em modo de video"""
    with open(caminho_modelo, "rb") as ficheiro:
        modelo = ficheiro.read()

    opcoes = vision.PoseLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_buffer=modelo),
        running_mode=vision.RunningMode.VIDEO)

    return vision.PoseLandmarker.create_from_options(opcoes)


def detetar_pontos(detetor, imagem_mp, tempo_ms):
    """Devolve os 33 pontos do corpo em pixeis, cada um com x, y e visibilidade
    Devolve None se nao houver ninguem na imagem
    """
    resultado = detetor.detect_for_video(imagem_mp, tempo_ms)
    if not resultado.pose_landmarks:
        return None

    pontos = []
    for ponto in resultado.pose_landmarks[0]:
        pontos.append({
            "x": ponto.x * imagem_mp.width,
            "y": ponto.y * imagem_mp.height,
            "visibilidade": ponto.visibility})
    return pontos


def distancia(a, b):
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


def descobrir_pose(pontos):
    """Compara a posicao dos pontos do corpo e devolve o nome da pose, ou None
    As distancias comparam-se com a largura dos ombros, para dar o mesmo
    resultado com a pessoa perto ou longe da camara
    """
    if pontos is None:
        return None

    nariz = pontos[NARIZ]
    ombro1 = pontos[OMBROS[0]]
    ombro2 = pontos[OMBROS[1]]
    if min(ombro1["visibilidade"], ombro2["visibilidade"]) < VISIBILIDADE_MINIMA:
        return None

    ombros = distancia(ombro1, ombro2)

    #so contam os pulsos que se veem mesmo
    pulsos = []
    for numero in PULSOS:
        if pontos[numero]["visibilidade"] >= VISIBILIDADE_MINIMA:
            pulsos.append(pontos[numero])

    #na imagem o y cresce para baixo, por isso "acima" e ter um y menor
    levantados = 0
    for pulso in pulsos:
        if pulso["y"] < nariz["y"] - ombros * 0.7:
            levantados += 1

    if levantados == 2:
        return "bracos_no_ar"
    if levantados == 1:
        return "braco_no_ar"

    #mao na cabeca: um pulso acima do nariz e perto dele
    for pulso in pulsos:
        if pulso["y"] < nariz["y"] and distancia(pulso, nariz) < ombros * 0.8:
            return "mao_na_cabeca"

    #pose T: os dois pulsos a altura dos ombros e muito afastados um do outro
    if len(pulsos) == 2:
        altura_ombros = (ombro1["y"] + ombro2["y"]) / 2
        a_altura = 0
        for pulso in pulsos:
            if abs(pulso["y"] - altura_ombros) < ombros * 0.4:
                a_altura += 1

        if a_altura == 2 and distancia(pulsos[0], pulsos[1]) > ombros * 2.2:
            return "pose_t"

    #tronco inclinado: a linha dos ombros deixa de estar na horizontal
    esquerdo = ombro1
    direito = ombro2
    if ombro1["x"] > ombro2["x"]:
        esquerdo = ombro2
        direito = ombro1
    inclinacao = math.degrees(math.atan2(direito["y"] - esquerdo["y"], direito["x"] - esquerdo["x"]))
    if inclinacao > INCLINACAO_MINIMA:
        return "inclinado_direita"
    if inclinacao < -INCLINACAO_MINIMA:
        return "inclinado_esquerda"

    return None
