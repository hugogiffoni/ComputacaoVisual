#Correr uma vez antes da aplicacao:  python src/descarregar_modelos.py
import os
import urllib.request

PASTA_MODELOS = os.path.join(os.path.dirname(__file__), "..", "models")

ENDERECO = "https://storage.googleapis.com/mediapipe-models/"

#nome do ficheiro -> endereco oficial do modelo
MODELOS = {
    "blaze_face_short_range.tflite": ENDERECO + "face_detector/blaze_face_short_range/float16/latest/blaze_face_short_range.tflite",
    "gesture_recognizer.task": ENDERECO + "gesture_recognizer/gesture_recognizer/float16/latest/gesture_recognizer.task",
    "pose_landmarker_lite.task": ENDERECO + "pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task",
    "yolo11n.pt": "https://github.com/ultralytics/assets/releases/download/v8.4.0/yolo11n.pt"}


def descarregar_modelos():
    """Descarrega para a pasta models os modelos que ainda nao existem"""
    os.makedirs(PASTA_MODELOS, exist_ok=True)

    for nome in MODELOS:
        caminho = os.path.join(PASTA_MODELOS, nome)

        if os.path.exists(caminho):
            print(f"{nome}: ja existe")
            continue

        print(f"{nome}: a descarregar...")
        try:
            #descarrega com outro nome para nao deixar um modelo a meio se a rede falhar
            urllib.request.urlretrieve(MODELOS[nome], caminho + ".parte")
            os.replace(caminho + ".parte", caminho)
        except OSError as erro:
            print(f"Erro ao descarregar {nome}: {erro}")


if __name__ == "__main__":
    descarregar_modelos()
