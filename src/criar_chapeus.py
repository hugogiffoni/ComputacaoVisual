#Desenha os 4 chapeus e guarda-os em assets/chapeus (PNG com transparencia)
#So e preciso correr outra vez se quisermos mudar os desenhos
import os

import cv2
import numpy as np

PASTA_CHAPEUS = os.path.join(os.path.dirname(__file__), "..", "assets", "chapeus")

LARGURA = 1600
ALTURA = 1400

#cores em BGRA (o ultimo valor e a opacidade: 255 = opaco)
PRETO = (35, 30, 30, 255)
CINZENTO = (75, 65, 65, 255)
VERMELHO = (50, 40, 200, 255)
AMARELO = (40, 200, 250, 255)
DOURADO = (30, 160, 225, 255)
AZUL = (200, 110, 40, 255)
VERDE = (90, 180, 60, 255)
CASTANHO = (45, 85, 140, 255)
CASTANHO_ESCURO = (25, 50, 90, 255)
ROSA = (170, 90, 235, 255)
BRANCO = (255, 255, 255, 255)


def nova_imagem():
    """Devolve uma imagem toda transparente (4 canais: azul, verde, vermelho e alfa)"""
    return np.zeros((ALTURA, LARGURA, 4), dtype=np.uint8)


def poligono(imagem, pontos, cor):
    """Desenha um poligono preenchido"""
    cv2.fillPoly(imagem, [np.array(pontos, dtype=np.int32)], cor)


def desenhar_cartola():
    img = nova_imagem()
    cv2.ellipse(img, (800, 1150), (700, 130), 0, 0, 360, PRETO, -1)
    poligono(img, [(400, 200), (1200, 200), (1130, 1130), (470, 1130)], PRETO)
    cv2.ellipse(img, (800, 1130), (330, 60), 0, 0, 360, PRETO, -1)
    cv2.ellipse(img, (800, 200), (400, 70), 0, 0, 360, CINZENTO, -1)
    #fita vermelha
    poligono(img, [(453, 900), (1147, 900), (1131, 1110), (469, 1110)], VERMELHO)
    return img


def desenhar_coroa():
    img = nova_imagem()
    pontas = [(250, 350), (525, 200), (800, 120), (1075, 200), (1350, 350)]
    poligono(img, [(300, 1200), pontas[0], (450, 750), pontas[1], (670, 700), pontas[2],
                   (930, 700), pontas[3], (1150, 750), pontas[4], (1300, 1200)], AMARELO)
    for ponta in pontas:
        cv2.circle(img, ponta, 60, DOURADO, -1)
    cv2.rectangle(img, (300, 1000), (1300, 1200), DOURADO, -1)
    #joias
    cv2.circle(img, (450, 1100), 55, VERMELHO, -1)
    cv2.circle(img, (800, 1100), 70, AZUL, -1)
    cv2.circle(img, (1150, 1100), 55, VERDE, -1)
    return img


def desenhar_cowboy():
    img = nova_imagem()
    #aba com as pontas viradas para cima
    poligono(img, [(60, 760), (300, 960), (800, 1010), (1300, 960), (1540, 760),
                   (1440, 1080), (1120, 1230), (800, 1260), (480, 1230), (160, 1080)], CASTANHO)
    #copa com a dobra no meio
    poligono(img, [(420, 1080), (500, 420), (620, 300), (800, 390), (980, 300),
                   (1100, 420), (1180, 1080)], CASTANHO)
    poligono(img, [(440, 910), (1160, 910), (1180, 1080), (420, 1080)], CASTANHO_ESCURO)
    cv2.circle(img, (800, 995), 60, AMARELO, -1)
    return img


def desenhar_festa():
    img = nova_imagem()
    poligono(img, [(800, 150), (1200, 1200), (400, 1200)], ROSA)
    #riscas do cone
    poligono(img, [(686, 450), (914, 450), (971, 600), (629, 600)], AMARELO)
    poligono(img, [(571, 750), (1029, 750), (1086, 900), (514, 900)], AZUL)
    cv2.ellipse(img, (800, 1200), (400, 70), 0, 0, 360, VERDE, -1)
    cv2.circle(img, (800, 160), 110, BRANCO, -1)
    return img


def recortar(imagem):
    """Tira as margens transparentes, para a base do chapeu ficar no fundo da imagem"""
    x, y, w, h = cv2.boundingRect(imagem[:, :, 3])
    return imagem[y:y + h, x:x + w]


def main():
    os.makedirs(PASTA_CHAPEUS, exist_ok=True)

    desenhos = {
        "cartola": desenhar_cartola(),
        "coroa": desenhar_coroa(),
        "cowboy": desenhar_cowboy(),
        "festa": desenhar_festa()}

    for nome in desenhos:
        chapeu = recortar(desenhos[nome])
        #desenha em grande e reduz no fim, para as linhas ficarem suaves
        chapeu = cv2.resize(chapeu, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(PASTA_CHAPEUS, nome + ".png"), chapeu)
        print(f"Chapeu guardado: {nome}.png")


if __name__ == "__main__":
    main()
