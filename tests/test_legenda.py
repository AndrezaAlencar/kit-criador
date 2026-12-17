from conftest import PALAVRAS
from kit_criador import legenda


def test_corrige_nome_de_duas_palavras_mantendo_pontuacao():
    ws = [{"t": "com", "ini": 0, "fim": 0.2}, {"t": "Ana", "ini": 0.3, "fim": 0.5},
          {"t": "sousa,", "ini": 0.6, "fim": 0.9}, {"t": "hoje", "ini": 1, "fim": 1.2}]
    out, n = legenda.corrige(ws, {"Ana Sousa": "Ana Souza"})
    assert n == 1
    assert [w["t"] for w in out] == ["com", "Ana", "Souza,", "hoje"]
    assert out[1]["ini"] == 0.3 and out[2]["fim"] == 0.9


def test_corrige_palavra_unica_ignorando_acento_e_caixa():
    out, n = legenda.corrige([{"t": "voivoda", "ini": 0, "fim": 1}], {"Voivoda": "Vojvoda"})
    assert n == 1 and out[0]["t"] == "Vojvoda"


def test_frases_quebram_em_pontuacao_e_pausa():
    fr = legenda.frases(PALAVRAS)
    assert [f["texto"] for f in fr] == ["Olá, tudo bem?", "Hoje a Ana Sousa explica tudo."]


def test_blocos_respeitam_limites_e_nao_se_sobrepoem():
    bl = legenda.blocos(PALAVRAS, max_caracteres=12, max_linhas=2, max_s=3)
    for b in bl:
        assert len(b["linhas"]) <= 2
        assert all(len(x) <= 12 for x in b["linhas"])
    for a, b in zip(bl, bl[1:]):
        assert a["fim"] <= b["ini"]


def test_srt_ida_e_volta():
    bl = legenda.blocos(PALAVRAS)
    lido = legenda.le_srt(legenda.srt(bl))
    assert len(lido) == len(bl)
    assert abs(lido[0]["ini"] - 0.5) < 0.001


def test_capitulos():
    caps = legenda.le_capitulos("00:00 Abertura\n12:30 Bloco 2\n1:02:03 - Encerramento\n")
    assert caps == [(0, "Abertura"), (750, "Bloco 2"), (3723, "Encerramento")]
    assert legenda.tempo_capitulo(3723) == "1:02:03"
    assert legenda.tempo_capitulo(65) == "01:05"


def test_ass_destaca_a_palavra_falada():
    bl = legenda.blocos(PALAVRAS[:3])
    txt = legenda.ass(bl, 1080, 1920, 84, 560)
    assert txt.count("Dialogue:") == 3
    assert "PlayResY: 1920" in txt
