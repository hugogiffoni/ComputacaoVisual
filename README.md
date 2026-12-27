# Chapéu Maluco

**Unidade Curricular:** Computação Visual 2026/2027
**Curso:** LESTI, Instituto Superior de Engenharia, Universidade do Algarve
**Autor:** Hugo Santos / 91340

Aplicação de Realidade Aumentada que coloca chapéus virtuais na cabeça do utilizador através da webcam. A aplicação reage a gestos da mão, a poses do corpo e a objetos mostrados à câmara, sem ser preciso tocar no teclado.

## Funcionalidades

| Evento | Reação | Algoritmo |
|---|---|---|
| Face detetada | Aparece um chapéu na cabeça, que segue a face e inclina com ela | MediaPipe Face Detector |
| Palma aberta | Troca para o chapéu seguinte (cartola, coroa, cowboy, festa) | MediaPipe Gesture Recognizer |
| Dois dedos em V | Volta ao chapéu anterior | MediaPipe Gesture Recognizer |
| Polegar para cima / para baixo | Chapéu maior / mais pequeno | MediaPipe Gesture Recognizer |
| Indicador para cima | Esconde ou volta a mostrar o chapéu | MediaPipe Gesture Recognizer |
| Punho fechado | Contagem 3-2-1, flash e foto guardada na pasta `fotos/` | MediaPipe Gesture Recognizer |
| Dois braços no ar | O chapéu flutua por cima da cabeça | MediaPipe Pose Landmarker |
| Um braço no ar | O chapéu dá saltinhos, como a cumprimentar | MediaPipe Pose Landmarker |
| Mão na cabeça | Três chapéus empilhados | MediaPipe Pose Landmarker |
| Braços abertos em T | O chapéu dá voltas | MediaPipe Pose Landmarker |
| Tronco inclinado para um lado | O chapéu descai para esse lado | MediaPipe Pose Landmarker |
| Copo ou chávena na imagem | Chapéu de cozinheiro enquanto o objeto estiver à vista | YOLO11n (COCO) |
| Garrafa na imagem | Chapéu de pirata enquanto o objeto estiver à vista | YOLO11n (COCO) |
| Livro na imagem | Chapéu de estudante enquanto o objeto estiver à vista | YOLO11n (COCO) |
| Banana na imagem | Chapéu de banana enquanto o objeto estiver à vista | YOLO11n (COCO) |
| Telemóvel na imagem | Aviso "LARGA O TELEMÓVEL!" a piscar | YOLO11n (COCO) |

## Instalação

É preciso ter o Python 3 e uma webcam. Na pasta do projeto:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python src/descarregar_modelos.py
```

O último comando descarrega os pesos dos modelos para a pasta `models/`. Os pesos não estão no repositório. São os modelos oficiais do MediaPipe e da Ultralytics:

- [Face Detector](https://ai.google.dev/edge/mediapipe/solutions/vision/face_detector) (`blaze_face_short_range.tflite`)
- [Gesture Recognizer](https://ai.google.dev/edge/mediapipe/solutions/vision/gesture_recognizer) (`gesture_recognizer.task`)
- [Pose Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) (`pose_landmarker_lite.task`)
- [YOLO11n](https://docs.ultralytics.com/models/yolo11/) (`yolo11n.pt`)

## Utilização

```bash
python src/main.py
```

- Abrir a palma da mão em frente à câmara para trocar de chapéu. Para trocar outra vez, fechar ou baixar a mão e voltar a abrir.
- Fazer um V com dois dedos para voltar ao chapéu anterior.
- Pôr o polegar para cima para aumentar o chapéu, ou para baixo para o diminuir.
- Apontar o indicador para cima para esconder o chapéu, e repetir para o voltar a mostrar.
- Manter o punho fechado cerca de 1 segundo para tirar uma foto. A foto é tirada 3 segundos depois, por isso há tempo para baixar a mão. Durante a contagem, o chapéu não muda.
- Mostrar um copo, uma garrafa, um livro ou uma banana à câmara para aparecer o chapéu desse objeto.
- Levantar um braço bem alto para o chapéu dar saltinhos, levantar os dois para o fazer flutuar, pôr a mão na cabeça para empilhar chapéus e abrir os braços em T para o chapéu dar voltas. Ao inclinar o tronco, o chapéu descai para esse lado. Para as poses, é preciso ver os ombros e as mãos na imagem.
- O número de frames por segundo (FPS) aparece no canto superior direito.
- Carregar em H para abrir ou fechar a ajuda no ecrã.
- Carregar em ESC ou fechar a janela para sair.

## Como funciona

Em cada frame, o ciclo principal faz sempre os mesmos passos:

1. Lê a imagem da webcam e espelha-a.
2. Reconhece o gesto da mão. Cada gesto só conta uma vez, no momento em que começa.
3. Procura objetos (de 5 em 5 frames) e a pose do corpo (de 3 em 3 frames), para a aplicação não ficar lenta.
4. Deteta a face e desenha o chapéu com alpha blending: o canal de transparência do PNG diz quanto se vê do chapéu e quanto se vê do fundo.
5. Escreve os textos e mostra a imagem.

O tamanho do chapéu vem da largura da face e a inclinação vem da linha entre os olhos. As poses comparam distâncias com a largura dos ombros, por isso funcionam com a pessoa perto ou longe da câmara.

## Limitações

- Só há um chapéu de cada vez: com várias pessoas, fica na face maior, que é a mais próxima da câmara.
- O detetor de faces precisa de ver a cara de frente. De perfil, o chapéu pode desaparecer.
- Com pouca luz, os gestos e os objetos falham mais.
- Para as poses, os ombros e as mãos têm de caber na imagem, por isso pode ser preciso afastar-se da câmara.

## Testes

Os testes verificam a contagem dos gestos, as regras das poses e o desenho dos chapéus. Não precisam da webcam nem dos modelos:

```bash
pip install pytest
python -m pytest
```

## Organização do código

| Ficheiro | O que faz |
|---|---|
| `src/main.py` | Ciclo principal: captura, deteção, desenho e janela |
| `src/face.py` | Deteta a face e calcula a posição, o tamanho e a inclinação |
| `src/gestos.py` | Reconhece o gesto da mão e decide quando ele começa |
| `src/chapeus.py` | Carrega, roda e desenha os chapéus com transparência |
| `src/poses.py` | Deteta os pontos do corpo e descobre a pose |
| `src/objetos.py` | Deteta objetos com o YOLO |
| `src/ecra.py` | Textos, contagem, flash, aviso e ajuda no ecrã |
| `src/foto.py` | Guarda a foto com a data e a hora no nome |
| `src/criar_chapeus.py` | Desenha os PNG dos chapéus com o OpenCV |
| `src/descarregar_modelos.py` | Descarrega os pesos dos modelos |
| `tests/` | Testes automáticos com o pytest |

## Declaração de uso de IA

Usei o Claude (Anthropic) neste projeto, com o conhecimento do docente. A partir da minha proposta e das minhas indicações, a IA escreveu grande parte do código (`src/` e `tests/`), limpou-o e deixou-o mais fluido, ajudou a encontrar erros e apoiou a escrever o README. As decisões e os testes com a webcam foram meus.
