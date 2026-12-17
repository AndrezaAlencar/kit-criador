import tomllib

import pytest

from conftest import RAIZ
from kit_criador import config, perfil


def carrega_exemplo():
    return tomllib.loads((RAIZ / "exemplos" / "perfil_iniciante.toml").read_text(encoding="utf-8"))


def test_exemplo_e_valido():
    erros, avisos = perfil.valida(carrega_exemplo())
    assert erros == []


def test_perfil_incompleto_lista_os_erros():
    p = carrega_exemplo()
    del p["conteudo"]["tema"]
    p["criador"]["nivel"] = "expert"
    p["conteudo"]["receita"] = "nao_existe"
    p["plataformas"]["youtube"] = {"ativo": True, "canal": "meucanal"}
    erros, _ = perfil.valida(p)
    texto = " | ".join(erros)
    assert "conteudo.tema" in texto
    assert "criador.nivel" in texto
    assert "nao_existe" in texto
    assert "plataformas.youtube.canal" in texto


def test_correcoes_do_perfil():
    assert perfil.correcoes(carrega_exemplo()) == {"Ana Sousa": "Ana Souza"}


@pytest.mark.parametrize("rid", ["podcast_video", "shorts", "video_falado"])
def test_receitas_do_kit_carregam(rid):
    r = config.carrega_receita(rid)
    assert r["id"] == rid
    assert {"formato", "audio", "etapas"} <= r.keys()


def test_receita_pessoal_sobrescreve_so_o_que_define(home_isolado):
    (home_isolado / "receitas").mkdir(parents=True)
    (home_isolado / "receitas" / "shorts.toml").write_text("[formato]\nduracao_max_s = 45\n", encoding="utf-8")
    r = config.carrega_receita("shorts")
    assert r["formato"]["duracao_max_s"] == 45
    assert r["formato"]["largura"] == 1080          # o resto vem do kit


def test_receita_inexistente():
    with pytest.raises(KeyError):
        config.carrega_receita("nao_existe")


def test_credenciais_fora_da_pasta_de_dados(home_isolado):
    assert home_isolado not in config.credenciais_dir().parents
