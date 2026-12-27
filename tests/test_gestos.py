from gestos import criar_controlo, gesto_comecou


def contar(gestos, procurado):
    """Simula 30 frames por segundo e conta quantas vezes o gesto comecou"""
    controlo = criar_controlo()
    vezes = 0
    for i in range(len(gestos)):
        if gesto_comecou(controlo, gestos[i], i / 30) == procurado:
            vezes += 1
    return vezes


def test_palma_parada_conta_uma_vez():
    assert contar(["Open_Palm"] * 90, "Open_Palm") == 1


def test_duas_palmas_contam_duas_vezes():
    gestos = ["Open_Palm"] * 30 + [None] * 30 + ["Open_Palm"] * 30
    assert contar(gestos, "Open_Palm") == 2


def test_gesto_muito_curto_nao_conta():
    assert contar([None] * 10 + ["Open_Palm"] * 2 + [None] * 10, "Open_Palm") == 0


def test_punho_tem_de_durar_mais():
    #0.5 segundos nao chegam, 1 segundo chega
    assert contar(["Closed_Fist"] * 15 + [None] * 10, "Closed_Fist") == 0
    assert contar(["Closed_Fist"] * 30, "Closed_Fist") == 1
