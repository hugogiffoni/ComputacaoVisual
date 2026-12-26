#Correr na pasta do projeto com:  python src/main.py
import os
import time

import cv2
import mediapipe as mp

from chapeus import carregar_chapeus, desenhar_chapeu
from face import criar_detetor, detetar_face, suavizar
from gestos import criar_controlo, criar_reconhecedor, gesto_comecou, reconhecer_gesto

PASTA_MODELOS = os.path.join(os.path.dirname(__file__), "..", "models")
MODELO_FACE = os.path.join(PASTA_MODELOS, "blaze_face_short_range.tflite")
MODELO_GESTOS = os.path.join(PASTA_MODELOS, "gesture_recognizer.task")

JANELA = "Chapeu Maluco"
TECLA_ESC = 27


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


def main():
    try:
        chapeus = carregar_chapeus()
        detetor_face = criar_detetor(MODELO_FACE)
        reconhecedor = criar_reconhecedor(MODELO_GESTOS)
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
    face = None
    controlo = criar_controlo()
    inicio = time.monotonic()
    tempo_ms = 0

    try:
        while True:
            ret, frame = camera.read()
            if not ret:
                print("Erro ao capturar imagem.")
                break

            #espelhar a imagem, para funcionar como um espelho
            frame = cv2.flip(frame, 1)
            imagem_mp = converter_para_mediapipe(frame)

            #o MediaPipe exige que o tempo aumente sempre de um frame para o outro
            tempo_ms = max(int((time.monotonic() - inicio) * 1000), tempo_ms + 1)

            gesto = reconhecer_gesto(reconhecedor, imagem_mp, tempo_ms)
            if gesto_comecou(controlo, gesto, time.monotonic()) == "Open_Palm":
                #o resto da divisao faz voltar ao primeiro depois do ultimo
                chapeu_atual = (chapeu_atual + 1) % len(chapeus)

            face = suavizar(face, detetar_face(detetor_face, imagem_mp, tempo_ms))
            if face is not None:
                desenhar_chapeu(frame, chapeus[chapeu_atual], face)

            escrever(frame, f"Chapeu: {chapeus[chapeu_atual]['nome']}", 10, 30)

            cv2.imshow(JANELA, frame)
            if cv2.waitKey(1) & 0xFF == TECLA_ESC:
                break

    finally:
        camera.release()
        detetor_face.close()
        reconhecedor.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
