# Chapéu Maluco

**Unidade Curricular:** Computação Visual 2026/2027
**Curso:** LESTI, Instituto Superior de Engenharia, Universidade do Algarve
**Autor:** Hugo Santos / 91340

Aplicação de Realidade Aumentada que coloca chapéus virtuais na cabeça do utilizador através da webcam. O chapéu troca-se com um gesto da mão, sem tocar no teclado.

## Funcionalidades

| Evento | Reação | Algoritmo |
|---|---|---|
| Face detetada | Aparece um chapéu na cabeça, que segue a face e inclina com ela | MediaPipe Face Detector |
| Palma aberta | Troca para o chapéu seguinte (cartola, coroa, cowboy, festa) | MediaPipe Gesture Recognizer |

## Instalação

É preciso ter o Python 3 e uma webcam. Na pasta do projeto:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/descarregar_modelos.py
```

O último comando descarrega os pesos dos modelos para a pasta `models/`. Os pesos não estão no repositório. São os modelos oficiais do MediaPipe:

- [Face Detector](https://ai.google.dev/edge/mediapipe/solutions/vision/face_detector) (`blaze_face_short_range.tflite`)
- [Gesture Recognizer](https://ai.google.dev/edge/mediapipe/solutions/vision/gesture_recognizer) (`gesture_recognizer.task`)

## Utilização

```bash
python src/main.py
```

- Abrir a palma da mão em frente à câmara para trocar de chapéu. Para trocar outra vez, fechar ou baixar a mão e voltar a abrir.
- Carregar em ESC para sair.

## Organização do código

| Ficheiro | O que faz |
|---|---|
| `src/main.py` | Ciclo principal: captura, deteção, desenho e janela |
| `src/face.py` | Deteta a face e calcula a posição, o tamanho e a inclinação |
| `src/gestos.py` | Reconhece o gesto da mão e decide quando ele começa |
| `src/chapeus.py` | Carrega, roda e desenha os chapéus com transparência |
| `src/criar_chapeus.py` | Desenha os PNG dos chapéus com o OpenCV |
| `src/descarregar_modelos.py` | Descarrega os pesos dos modelos |
