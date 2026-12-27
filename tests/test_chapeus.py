import numpy as np

from chapeus import CHAPEUS, CHAPEUS_OBJETOS, carregar_chapeus, desenhar_chapeu, escolher_chapeu_objeto, sobrepor


def test_chapeus_tem_transparencia():
    for chapeu in carregar_chapeus(CHAPEUS + CHAPEUS_OBJETOS):
        assert chapeu["imagem"].shape[2] == 4


def test_sobrepor_respeita_a_transparencia():
    frame = np.zeros((100, 100, 3), dtype=np.uint8)
    imagem = np.full((20, 20, 4), 255, dtype=np.uint8)
    #metade esquerda transparente
    imagem[:, :10, 3] = 0

    sobrepor(frame, imagem, 50, 50)
    assert frame[50, 45].tolist() == [0, 0, 0]
    assert frame[50, 55].tolist() == [255, 255, 255]


def test_chapeu_nas_bordas_nao_da_erro():
    chapeu = carregar_chapeus(CHAPEUS)[0]
    for x, y in [(0, 0), (639, 0), (0, 479), (639, 479), (-500, -500)]:
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        desenhar_chapeu(frame, chapeu, {"x": x, "y": y, "largura": 150, "angulo": 20})
        assert frame.shape == (480, 640, 3)


def test_chapeu_do_objeto():
    chapeus_objetos = carregar_chapeus(CHAPEUS_OBJETOS)
    assert escolher_chapeu_objeto(chapeus_objetos, ["person", "cup"])["nome"] == "cozinheiro"
    assert escolher_chapeu_objeto(chapeus_objetos, ["person"]) is None
