from mediapipe.tasks import python
from mediapipe.tasks.python import vision

CONFIANCA_MINIMA = 0.5

#segundos seguidos que cada gesto tem de durar para contar (evita falsos gestos)
#o punho demora mais, porque a mao a levantar pode parecer um punho
TEMPO_MINIMO = {"Closed_Fist": 0.8}
TEMPO_MINIMO_NORMAL = 0.15

#segundos entre dois disparos do mesmo gesto
INTERVALO = 1.0


def criar_reconhecedor(caminho_modelo):
    """Cria o Gesture Recognizer do MediaPipe (API Tasks) em modo de video"""
    with open(caminho_modelo, "rb") as ficheiro:
        modelo = ficheiro.read()

    opcoes = vision.GestureRecognizerOptions(
        base_options=python.BaseOptions(model_asset_buffer=modelo),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=2)

    return vision.GestureRecognizer.create_from_options(opcoes)


def reconhecer_gesto(reconhecedor, imagem_mp, tempo_ms):
    """Devolve o nome do gesto feito com uma das maos (por exemplo "Open_Palm")
    Devolve None se nao houver mao ou se o gesto nao for conhecido
    """
    resultado = reconhecedor.recognize_for_video(imagem_mp, tempo_ms)

    #uma mao parada pode nao fazer nenhum gesto, por isso ve-se tambem a outra
    for mao in resultado.gestures:
        #o primeiro gesto de cada mao e o que tem mais confianca
        gesto = mao[0]
        if gesto.category_name not in ("", "None") and gesto.score >= CONFIANCA_MINIMA:
            return gesto.category_name

    return None


def criar_controlo():
    """Guarda o que e preciso lembrar de um frame para o outro"""
    controlo = {
        "gesto": None,
        "candidato": None,
        "desde": 0.0,
        "ultimo_disparo": {}}
    return controlo


def gesto_comecou(controlo, gesto, agora):
    """Devolve o gesto so no momento em que ele comeca, senao devolve None
    Assim a palma aberta parada em frente a camara troca o chapeu uma unica vez
    """
    #guardar o momento em que este gesto apareceu
    if gesto != controlo["candidato"]:
        controlo["candidato"] = gesto
        controlo["desde"] = agora

    if gesto == controlo["gesto"]:
        return None

    #ainda nao durou o suficiente
    if agora - controlo["desde"] < TEMPO_MINIMO.get(gesto, TEMPO_MINIMO_NORMAL):
        return None

    #o gesto mudou mesmo (None quer dizer que a mao saiu)
    controlo["gesto"] = gesto
    if gesto is None:
        return None

    ultimos = controlo["ultimo_disparo"]
    if gesto in ultimos and agora - ultimos[gesto] < INTERVALO:
        return None

    ultimos[gesto] = agora
    return gesto
