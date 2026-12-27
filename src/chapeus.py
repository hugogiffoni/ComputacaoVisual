import math
import os

import cv2
import numpy as np

PASTA_CHAPEUS = os.path.join(os.path.dirname(__file__), "..", "assets", "chapeus")

#escala: largura do chapeu em relacao a largura da face
#subida: distancia dos olhos a base do chapeu, em relacao a largura da face
CHAPEUS = [
    {"nome": "cartola", "escala": 1.65, "subida": 0.40},
    {"nome": "coroa", "escala": 1.21, "subida": 0.45},
    {"nome": "cowboy", "escala": 2.09, "subida": 0.35},
    {"nome": "festa", "escala": 0.99, "subida": 0.50}]

#chapeus que so aparecem quando o YOLO encontra um objeto (nome do objeto no COCO)
CHAPEUS_OBJETOS = [
    {"nome": "cozinheiro", "escala": 1.20, "subida": 0.40, "objeto": "cup"},
    {"nome": "pirata", "escala": 1.80, "subida": 0.35, "objeto": "bottle"},
    {"nome": "estudante", "escala": 1.75, "subida": 0.35, "objeto": "book"},
    {"nome": "banana", "escala": 1.45, "subida": 0.30, "objeto": "banana"}]


def carregar_chapeus(lista):
    """Le os PNG de uma lista de chapeus e devolve-a com as imagens
    Lanca FileNotFoundError se faltar algum ficheiro
    """
    chapeus = []
    for dados in lista:
        caminho = os.path.join(PASTA_CHAPEUS, dados["nome"] + ".png")
        #IMREAD_UNCHANGED mantem o canal alfa (a transparencia)
        imagem = cv2.imread(caminho, cv2.IMREAD_UNCHANGED)
        if imagem is None:
            raise FileNotFoundError(f"Erro: chapeu '{caminho}' nao encontrado.")

        #copia os dados do chapeu e junta a imagem
        chapeu = dados.copy()
        chapeu["imagem"] = imagem
        chapeus.append(chapeu)

    return chapeus


def escolher_chapeu_objeto(chapeus_objetos, objetos):
    """Devolve o chapeu do primeiro objeto encontrado, ou None se nao houver nenhum"""
    for chapeu in chapeus_objetos:
        if chapeu["objeto"] in objetos:
            return chapeu
    return None


def rodar(imagem, angulo):
    """Roda uma imagem BGRA em torno do centro, sem cortar os cantos"""
    altura, largura = imagem.shape[:2]

    #a diagonal e o maior tamanho que a imagem pode ocupar depois de rodada
    lado = int(math.hypot(largura, altura)) + 1
    quadro = np.zeros((lado, lado, 4), dtype=np.uint8)
    x = (lado - largura) // 2
    y = (lado - altura) // 2
    quadro[y:y + altura, x:x + largura] = imagem

    #o OpenCV roda ao contrario dos ponteiros do relogio, por isso o sinal menos
    matriz = cv2.getRotationMatrix2D((lado / 2, lado / 2), -angulo, 1.0)
    return cv2.warpAffine(quadro, matriz, (lado, lado))


def sobrepor(frame, imagem, centro_x, centro_y):
    """Desenha uma imagem BGRA no frame, com transparencia
    A parte que fica fora do frame e cortada
    """
    altura, largura = imagem.shape[:2]
    altura_frame, largura_frame = frame.shape[:2]

    x = int(centro_x - largura / 2)
    y = int(centro_y - altura / 2)

    #zona do frame onde a imagem cabe
    x1 = max(x, 0)
    y1 = max(y, 0)
    x2 = min(x + largura, largura_frame)
    y2 = min(y + altura, altura_frame)
    if x1 >= x2 or y1 >= y2:
        return

    recorte = imagem[y1 - y:y2 - y, x1 - x:x2 - x]
    fundo = frame[y1:y2, x1:x2]

    #alpha blending: alfa 1 mostra o chapeu, alfa 0 mostra o fundo
    alfa = recorte[:, :, 3:4] / 255.0
    frame[y1:y2, x1:x2] = recorte[:, :, :3] * alfa + fundo * (1 - alfa)


def efeito_da_pose(pose, agora):
    """Devolve o que a pose faz ao chapeu:
    quanto ele sobe (em larguras da face) e quantos graus roda
    """
    if pose == "bracos_no_ar":
        #o seno anda entre -1 e 1, por isso o chapeu flutua para cima e para baixo
        return 0.6 + 0.15 * math.sin(agora * 5), 0

    if pose == "braco_no_ar":
        #o abs tira os valores negativos, por isso o chapeu da saltinhos, como a cumprimentar
        return 0.4 * abs(math.sin(agora * 6)), 0

    if pose == "pose_t":
        #uma volta completa por segundo
        return 0.2, agora * 360 % 360

    #com o tronco inclinado o chapeu descai para esse lado
    if pose == "inclinado_direita":
        return 0.0, 25
    if pose == "inclinado_esquerda":
        return 0.0, -25

    return 0.0, 0


def desenhar_chapeu(frame, chapeu, face, tamanho=1.0, altura_extra=0.0, rotacao=0):
    """Coloca o chapeu na cabeca, com o tamanho e a inclinacao da face
    tamanho = 1 e o normal, 1.2 e um chapeu 20% maior
    altura_extra = distancia a que o chapeu flutua, em larguras da face
    rotacao = graus que o chapeu roda alem da inclinacao da face
    """
    altura_png, largura_png = chapeu["imagem"].shape[:2]

    largura = max(int(face["largura"] * chapeu["escala"] * tamanho), 1)
    altura = max(int(largura * altura_png / largura_png), 1)
    imagem = cv2.resize(chapeu["imagem"], (largura, altura), interpolation=cv2.INTER_AREA)
    imagem = rodar(imagem, face["angulo"] + rotacao)

    #do meio dos olhos ate ao centro do chapeu, na direcao do topo da cabeca
    distancia = face["largura"] * (chapeu["subida"] + altura_extra) + altura / 2
    angulo = math.radians(face["angulo"])
    centro_x = face["x"] + distancia * math.sin(angulo)
    centro_y = face["y"] - distancia * math.cos(angulo)

    sobrepor(frame, imagem, centro_x, centro_y)
