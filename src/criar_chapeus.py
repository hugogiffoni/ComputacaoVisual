#Desenha os chapeus e guarda-os em assets/chapeus (PNG com transparencia)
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
CINZENTO_CLARO = (215, 210, 210, 255)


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


def desenhar_cozinheiro():
    img = nova_imagem()
    #parte de cima fofa, feita com circulos
    for centro in [(450, 520), (800, 400), (1150, 520), (630, 480), (970, 480)]:
        cv2.circle(img, centro, 260, BRANCO, -1)
    poligono(img, [(400, 650), (1200, 650), (1150, 1200), (450, 1200)], BRANCO)
    #pregas e faixa
    for x in [620, 800, 980]:
        cv2.line(img, (x, 680), (x, 960), CINZENTO_CLARO, 16)
    cv2.rectangle(img, (440, 1000), (1160, 1200), CINZENTO_CLARO, -1)
    return img


def desenhar_pirata():
    img = nova_imagem()
    poligono(img, [(80, 900), (330, 560), (800, 220), (1270, 560), (1520, 900),
                   (1250, 1120), (800, 1200), (350, 1120)], PRETO)
    #borda dourada
    cv2.polylines(img, [np.array([(80, 900), (350, 1120), (800, 1200), (1250, 1120), (1520, 900)],
                                 dtype=np.int32)], False, DOURADO, 45)
    #caveira com os ossos cruzados
    cv2.line(img, (590, 880), (1010, 1040), BRANCO, 45)
    cv2.line(img, (1010, 880), (590, 1040), BRANCO, 45)
    cv2.circle(img, (800, 740), 170, BRANCO, -1)
    cv2.rectangle(img, (710, 840), (890, 960), BRANCO, -1)
    cv2.circle(img, (735, 740), 45, PRETO, -1)
    cv2.circle(img, (865, 740), 45, PRETO, -1)
    return img


def desenhar_estudante():
    img = nova_imagem()
    #parte que encaixa na cabeca
    poligono(img, [(450, 700), (1150, 700), (1150, 1100), (450, 1100)], CINZENTO)
    cv2.ellipse(img, (800, 1100), (350, 70), 0, 0, 360, CINZENTO, -1)
    #tabuleiro
    poligono(img, [(800, 330), (1530, 620), (800, 910), (70, 620)], PRETO)
    #cordao com a borla
    cv2.line(img, (800, 620), (1330, 700), AMARELO, 25)
    cv2.line(img, (1330, 700), (1330, 1000), AMARELO, 25)
    poligono(img, [(1290, 980), (1370, 980), (1400, 1180), (1260, 1180)], DOURADO)
    return img


def desenhar_banana():
    img = nova_imagem()
    #cascas a cair para os lados
    poligono(img, [(800, 380), (420, 560), (180, 1150), (330, 1200), (620, 850), (800, 760)], AMARELO)
    poligono(img, [(800, 380), (1180, 560), (1420, 1150), (1270, 1200), (980, 850), (800, 760)], AMARELO)
    poligono(img, [(800, 380), (560, 700), (640, 1200), (800, 1280), (960, 1200), (1040, 700)], DOURADO)
    #pe da banana
    poligono(img, [(740, 180), (860, 180), (880, 480), (720, 480)], AMARELO)
    cv2.rectangle(img, (735, 130), (865, 210), CASTANHO_ESCURO, -1)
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
        "festa": desenhar_festa(),
        "cozinheiro": desenhar_cozinheiro(),
        "pirata": desenhar_pirata(),
        "estudante": desenhar_estudante(),
        "banana": desenhar_banana()}

    for nome in desenhos:
        chapeu = recortar(desenhos[nome])
        #desenha em grande e reduz no fim, para as linhas ficarem suaves
        chapeu = cv2.resize(chapeu, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(PASTA_CHAPEUS, nome + ".png"), chapeu)
        print(f"Chapeu guardado: {nome}.png")


if __name__ == "__main__":
    main()
