import cv2
import numpy as np

#linhas do painel de ajuda, que abre e fecha com a tecla H
AJUDA = [
    "Palma aberta: chapeu seguinte",
    "V: chapeu anterior",
    "Polegar cima/baixo: tamanho",
    "Indicador: esconder/mostrar",
    "Punho fechado: foto",
    "Copo, garrafa, livro, banana: chapeu especial",
    "Bracos no ar, em T ou mao na cabeca: truques",
    "ESC: sair"]

#segundos que dura o flash
TEMPO_FLASH = 0.4


def escrever(frame, texto, x, y):
    """Escreve texto branco sobre uma faixa preta, para se ler em qualquer fundo"""
    (largura, altura), base = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    cv2.rectangle(frame, (x - 5, y - altura - 5), (x + largura + 5, y + base + 2), (0, 0, 0), -1)
    cv2.putText(frame, texto, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)


def escrever_ajuda(frame):
    """Escreve a lista de comandos, uma linha por baixo da outra"""
    y = 140
    for linha in AJUDA:
        escrever(frame, linha, 10, y)
        y += 35


def escrever_contagem(frame, segundos):
    """Mostra o numero da contagem decrescente em grande, no centro da imagem"""
    altura, largura = frame.shape[:2]
    texto = str(segundos)
    (largura_texto, altura_texto), _ = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, 6, 12)
    x = (largura - largura_texto) // 2
    y = (altura + altura_texto) // 2
    cv2.putText(frame, texto, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 6, (0, 255, 255), 12)


def desenhar_flash(frame, passou):
    """Clareia a imagem depois da foto: comeca branca e volta ao normal aos poucos"""
    if passou < TEMPO_FLASH:
        forca = 1 - passou / TEMPO_FLASH
        branco = np.full_like(frame, 255)
        #addWeighted mistura as duas imagens e escreve o resultado no proprio frame
        cv2.addWeighted(branco, forca, frame, 1 - forca, 0, frame)


def escrever_aviso(frame, agora):
    """Mostra o aviso do telemovel a piscar: metade do segundo visivel, metade escondido"""
    if agora % 1 < 0.5:
        altura, largura = frame.shape[:2]
        texto = "LARGA O TELEMÓVEL!"
        (largura_texto, altura_texto), _ = cv2.getTextSize(texto, cv2.FONT_HERSHEY_SIMPLEX, 1.3, 3)
        x = (largura - largura_texto) // 2
        y = altura - 30
        cv2.rectangle(frame, (x - 15, y - altura_texto - 15), (x + largura_texto + 15, y + 15), (0, 0, 255), -1)
        cv2.putText(frame, texto, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 3)
