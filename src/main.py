#Correr na pasta do projeto com:  python src/main.py
import math
import os
import time

import cv2
import mediapipe as mp
import numpy as np

from chapeus import CHAPEUS, CHAPEUS_OBJETOS, carregar_chapeus, desenhar_chapeu, escolher_chapeu_objeto
from face import criar_detetor, detetar_face, suavizar
from foto import guardar_foto
from gestos import criar_controlo, criar_reconhecedor, gesto_comecou, reconhecer_gesto
from objetos import FRAMES_ENTRE_DETECOES, TELEMOVEL, criar_detetor_objetos, detetar_objetos

PASTA_MODELOS = os.path.join(os.path.dirname(__file__), "..", "models")
MODELO_FACE = os.path.join(PASTA_MODELOS, "blaze_face_short_range.tflite")
MODELO_GESTOS = os.path.join(PASTA_MODELOS, "gesture_recognizer.task")
MODELO_OBJETOS = os.path.join(PASTA_MODELOS, "yolo11n.pt")

JANELA = "Chapeu Maluco"
TECLA_ESC = 27

#linhas do painel de ajuda, que abre e fecha com a tecla H
AJUDA = [
    "Palma aberta: chapeu seguinte",
    "V: chapeu anterior",
    "Polegar cima/baixo: tamanho",
    "Indicador: esconder/mostrar",
    "Punho fechado: foto",
    "Copo, garrafa, livro, banana: chapeu especial",
    "ESC: sair"]

#frames seguidos que a webcam pode falhar antes de a aplicacao desistir
MAXIMO_FALHAS = 30

#segundos que o chapeu fica no sitio se a face deixar de ser detetada
TEMPO_FACE = 0.3

#segundos entre o punho fechado e a foto
TEMPO_CONTAGEM = 3

#o polegar muda o tamanho do chapeu 20% de cada vez, dentro destes limites
PASSO_TAMANHO = 0.2
TAMANHO_MINIMO = 0.6
TAMANHO_MAXIMO = 1.6

#segundos que o chapeu do objeto fica depois de o YOLO deixar de ver o objeto
TEMPO_OBJETO = 1.0

#segundos que dura o flash e segundos em que se ve a mensagem da foto
TEMPO_FLASH = 0.4
TEMPO_MENSAGEM = 2


def abrir_camera():
    """Abre a webcam em 640x480 (mais pequeno = mais rapido)"""
    camera = cv2.VideoCapture(0)
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera


def converter_para_mediapipe(frame):
    """O OpenCV usa BGR e o MediaPipe usa RGB"""
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    return mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)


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


def calcular_fps(fps, duracao):
    """Devolve os frames por segundo, misturados com o valor anterior
    Sem esta mistura o numero mudava tao depressa que nao se conseguia ler
    """
    if duracao <= 0:
        return fps
    return fps * 0.9 + (1 / duracao) * 0.1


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


def main():
    try:
        chapeus = carregar_chapeus(CHAPEUS)
        chapeus_objetos = carregar_chapeus(CHAPEUS_OBJETOS)
        detetor_face = criar_detetor(MODELO_FACE)
        reconhecedor = criar_reconhecedor(MODELO_GESTOS)
        detetor_objetos = criar_detetor_objetos(MODELO_OBJETOS)
    except FileNotFoundError as erro:
        print(erro)
        print("Correr primeiro: python src/descarregar_modelos.py")
        return

    camera = abrir_camera()
    if not camera.isOpened():
        print("Erro: nao foi possivel abrir a webcam.")
        detetor_face.close()
        reconhecedor.close()
        return

    print("Webcam iniciada! Pressiona ESC para terminar.")

    chapeu_atual = 0
    tamanho = 1.0
    chapeu_visivel = True
    face = None
    hora_face = 0.0
    controlo = criar_controlo()
    hora_foto = None
    hora_mensagem = None
    mensagem = ""
    mostrar_ajuda = False
    objetos = []
    chapeu_objeto = None
    hora_objeto = 0.0
    falhas = 0
    num_frame = 0
    fps = 0.0
    hora_anterior = time.monotonic()
    inicio = time.monotonic()
    tempo_ms = 0

    try:
        while True:
            ret, frame = camera.read()
            if not ret:
                #um frame perdido nao e grave, so se desiste depois de muitos seguidos
                falhas += 1
                if falhas >= MAXIMO_FALHAS:
                    print("Erro: a webcam deixou de responder.")
                    break
                time.sleep(0.05)
                continue
            falhas = 0

            #espelhar a imagem, para funcionar como um espelho
            frame = cv2.flip(frame, 1)
            imagem_mp = converter_para_mediapipe(frame)

            #o MediaPipe exige que o tempo aumente sempre de um frame para o outro
            tempo_ms = max(int((time.monotonic() - inicio) * 1000), tempo_ms + 1)

            #Gestos da mao
            agora = time.monotonic()
            fps = calcular_fps(fps, agora - hora_anterior)
            hora_anterior = agora
            gesto = reconhecer_gesto(reconhecedor, imagem_mp, tempo_ms)
            gesto_novo = gesto_comecou(controlo, gesto, agora)

            #durante a contagem os gestos nao fazem nada, para o chapeu nao mudar na foto
            if hora_foto is not None:
                gesto_novo = None

            if gesto_novo == "Open_Palm":
                #o resto da divisao faz voltar ao primeiro depois do ultimo
                chapeu_atual = (chapeu_atual + 1) % len(chapeus)

            elif gesto_novo == "Victory":
                chapeu_atual = (chapeu_atual - 1) % len(chapeus)

            elif gesto_novo == "Thumb_Up":
                tamanho = min(tamanho + PASSO_TAMANHO, TAMANHO_MAXIMO)

            elif gesto_novo == "Thumb_Down":
                tamanho = max(tamanho - PASSO_TAMANHO, TAMANHO_MINIMO)

            elif gesto_novo == "Pointing_Up":
                chapeu_visivel = not chapeu_visivel

            elif gesto_novo == "Closed_Fist":
                hora_foto = agora + TEMPO_CONTAGEM

            #Objetos: entre duas detecoes usa-se o resultado anterior
            if num_frame % FRAMES_ENTRE_DETECOES == 0:
                objetos = detetar_objetos(detetor_objetos, frame)
            num_frame += 1

            #o YOLO pode falhar um frame, por isso o chapeu do objeto fica mais um pouco
            encontrado = escolher_chapeu_objeto(chapeus_objetos, objetos)
            if encontrado is not None:
                chapeu_objeto = encontrado
                hora_objeto = agora
            elif agora - hora_objeto > TEMPO_OBJETO:
                chapeu_objeto = None

            #Chapeu na cabeca: o do objeto tem prioridade sobre o escolhido com os gestos
            chapeu = chapeus[chapeu_atual]
            if chapeu_objeto is not None:
                chapeu = chapeu_objeto

            face_nova = detetar_face(detetor_face, imagem_mp, tempo_ms)
            if face_nova is not None:
                face = suavizar(face, face_nova)
                hora_face = agora
            elif agora - hora_face > TEMPO_FACE:
                #a pessoa saiu mesmo da imagem
                face = None

            if face is not None and chapeu_visivel:
                desenhar_chapeu(frame, chapeu, face, tamanho)

            #Foto: guarda-se antes de escrever os textos, para nao aparecerem na imagem
            if hora_foto is not None:
                falta = hora_foto - agora
                if falta > 0:
                    escrever_contagem(frame, math.ceil(falta))
                else:
                    nome_foto = guardar_foto(frame)
                    if nome_foto is not None:
                        print(f"Foto guardada: {nome_foto}")
                        mensagem = "Foto guardada!"
                    else:
                        mensagem = "Erro ao guardar a foto"
                    hora_foto = None
                    hora_mensagem = agora

            #Flash e mensagem, depois de a foto ja estar guardada
            if hora_mensagem is not None:
                passou = agora - hora_mensagem
                desenhar_flash(frame, passou)
                if passou < TEMPO_MENSAGEM:
                    escrever(frame, mensagem, 10, 65)
                else:
                    hora_mensagem = None

            escrever(frame, f"Chapeu: {chapeu['nome']}", 10, 30)
            escrever(frame, f"FPS: {fps:.0f}", frame.shape[1] - 100, 30)
            escrever(frame, "H: ajuda", frame.shape[1] - 115, 65)
            if mostrar_ajuda:
                escrever_ajuda(frame)
            if TELEMOVEL in objetos:
                escrever_aviso(frame, agora)

            cv2.imshow(JANELA, frame)
            tecla = cv2.waitKey(1) & 0xFF
            if tecla == TECLA_ESC:
                break
            if tecla in (ord("h"), ord("H")):
                mostrar_ajuda = not mostrar_ajuda

            #fechar a janela no X tambem termina o programa
            if cv2.getWindowProperty(JANELA, cv2.WND_PROP_VISIBLE) < 1:
                break

    finally:
        camera.release()
        detetor_face.close()
        reconhecedor.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
