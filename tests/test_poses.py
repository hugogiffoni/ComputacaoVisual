from poses import NARIZ, OMBROS, PULSOS, descobrir_pose


def criar_pontos(pulso1, pulso2, ombro1=(200, 320), ombro2=(400, 320), visibilidade=1.0):
    """Cria um corpo a mao, com o nariz em (300, 200) e 200 pixeis entre os ombros"""
    pontos = []
    for _ in range(33):
        pontos.append({"x": 0, "y": 0, "visibilidade": 0.0})

    lugares = {NARIZ: (300, 200), OMBROS[0]: ombro1, OMBROS[1]: ombro2,
               PULSOS[0]: pulso1, PULSOS[1]: pulso2}
    for numero in lugares:
        x, y = lugares[numero]
        pontos[numero] = {"x": x, "y": y, "visibilidade": visibilidade}
    return pontos


#pulso em baixo, ao lado do corpo
BAIXO1 = (180, 500)
BAIXO2 = (420, 500)


def test_sem_pessoa():
    assert descobrir_pose(None) is None


def test_bracos_em_baixo():
    assert descobrir_pose(criar_pontos(BAIXO1, BAIXO2)) is None


def test_corpo_pouco_visivel():
    assert descobrir_pose(criar_pontos((150, 20), (450, 20), visibilidade=0.2)) is None


def test_bracos_no_ar():
    assert descobrir_pose(criar_pontos((150, 20), (450, 20))) == "bracos_no_ar"
    assert descobrir_pose(criar_pontos((150, 20), BAIXO2)) == "braco_no_ar"


def test_mao_na_cabeca():
    assert descobrir_pose(criar_pontos((220, 120), BAIXO2)) == "mao_na_cabeca"


def test_pose_t():
    assert descobrir_pose(criar_pontos((20, 330), (580, 320))) == "pose_t"


def test_tronco_inclinado():
    assert descobrir_pose(criar_pontos(BAIXO1, BAIXO2, ombro2=(390, 390))) == "inclinado_direita"
    assert descobrir_pose(criar_pontos(BAIXO1, BAIXO2, ombro1=(210, 390))) == "inclinado_esquerda"
