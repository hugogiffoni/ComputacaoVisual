from ultralytics import YOLO

CONFIANCA_MINIMA = 0.4

#o YOLO e o modelo mais pesado, por isso so corre de 5 em 5 frames
FRAMES_ENTRE_DETECOES = 5

#nome do objeto no COCO (as classes que o YOLO11n conhece)
TELEMOVEL = "cell phone"


def criar_detetor_objetos(caminho_modelo):
    """Carrega o YOLO11n, ja treinado com as 80 classes do COCO
    Lanca FileNotFoundError se o ficheiro do modelo nao existir
    """
    #abrir o ficheiro serve so para confirmar que existe
    with open(caminho_modelo, "rb"):
        pass

    return YOLO(caminho_modelo)


def detetar_objetos(detetor, frame):
    """Devolve uma lista com os nomes dos objetos encontrados no frame"""
    resultado = detetor(frame, conf=CONFIANCA_MINIMA, verbose=False)[0]

    nomes = []
    for classe in resultado.boxes.cls:
        nomes.append(resultado.names[int(classe)])
    return nomes
