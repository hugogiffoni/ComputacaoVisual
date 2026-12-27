#Correr na pasta do projeto com:  python src/main.py
import math
import os
import time

import cv2
import mediapipe as mp

from chapeus import CHAPEUS, CHAPEUS_OBJETOS, carregar_chapeus, desenhar_chapeu, efeito_da_pose, escolher_chapeu_objeto
from ecra import desenhar_flash, escrever, escrever_ajuda, escrever_aviso, escrever_contagem
from face import criar_detetor, detetar_face, suavizar
from foto import guardar_foto
from gestos import criar_controlo, criar_reconhecedor, gesto_comecou, reconhecer_gesto
from objetos import FRAMES_ENTRE_DETECOES, TELEMOVEL, criar_detetor_objetos, detetar_objetos
from poses import FRAMES_ENTRE_POSES, NOMES_POSES, criar_detetor_pose, descobrir_pose, detetar_pontos

PASTA_MODELOS = os.path.join(os.path.dirname(__file__), "..", "models")
MODELO_FACE = os.path.join(PASTA_MODELOS, "blaze_face_short_range.tflite")
MODELO_GESTOS = os.path.join(PASTA_MODELOS, "gesture_recognizer.task")
MODELO_POSE = os.path.join(PASTA_MODELOS, "pose_landmarker_lite.task")
MODELO_OBJETOS = os.path.join(PASTA_MODELOS, "yolo11n.pt")

JANELA = "Chapeu Maluco"
TECLA_ESC = 27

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

#distancia entre os chapeus empilhados, em larguras da face
ALTURA_PILHA = 0.5

#segundos que o chapeu do objeto fica depois de o YOLO deixar de ver o objeto
TEMPO_OBJETO = 1.0

#segundos em que se ve a mensagem da foto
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


def calcular_fps(fps, duracao):
    """Devolve os frames por segundo, misturados com o valor anterior
    Sem esta mistura o numero mudava tao depressa que nao se conseguia ler
    """
    if duracao <= 0:
        return fps
    return fps * 0.9 + (1 / duracao) * 0.1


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

    #sem o modelo das poses a aplicacao funciona na mesma, so nao reage as poses
    detetor_pose = None
    if os.path.exists(MODELO_POSE):
        detetor_pose = criar_detetor_pose(MODELO_POSE)
    else:
        print("Aviso: falta o modelo das poses. Correr: python src/descarregar_modelos.py")

    camera = abrir_camera()
    if not camera.isOpened():
        print("Erro: nao foi possivel abrir a webcam.")
        detetor_face.close()
        reconhecedor.close()
        if detetor_pose is not None:
            detetor_pose.close()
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
    pose = None
    pose_anterior = None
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

            #Pose do corpo: so conta se aparecer em duas detecoes seguidas
            if detetor_pose is not None and num_frame % FRAMES_ENTRE_POSES == 0:
                pose_nova = descobrir_pose(detetar_pontos(detetor_pose, imagem_mp, tempo_ms))
                if pose_nova == pose_anterior:
                    pose = pose_nova
                pose_anterior = pose_nova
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
                altura_extra, rotacao = efeito_da_pose(pose, agora)
                desenhar_chapeu(frame, chapeu, face, tamanho, altura_extra, rotacao)

                #mao na cabeca: empilha os dois chapeus seguintes em cima do atual
                if pose == "mao_na_cabeca":
                    for i in (1, 2):
                        outro = chapeus[(chapeu_atual + i) % len(chapeus)]
                        desenhar_chapeu(frame, outro, face, tamanho, i * ALTURA_PILHA)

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
            #sem face nao ha chapeu, por isso tambem nao se mostra a pose
            if pose is not None and face is not None:
                escrever(frame, f"Pose: {NOMES_POSES[pose]}", 10, 100)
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
        if detetor_pose is not None:
            detetor_pose.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
