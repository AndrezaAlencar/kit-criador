import json
import tomllib

import pytest

from conftest import RAIZ
from kit_criador import cli, youtube

PERFIL = tomllib.loads((RAIZ / "exemplos" / "perfil_iniciante.toml").read_text(encoding="utf-8"))


def metadados(tmp_path, **extra):
    arq = tmp_path / "v.mp4"
    arq.write_bytes(b"x")
    m = {"arquivo": "v.mp4", "titulo": "Receita de 15 minutos", "descricao": "d", "tags": ["a"], **extra}
    j = tmp_path / "video.json"
    j.write_text(json.dumps(m), encoding="utf-8")
    return j


def test_simulacao_nao_envia_nem_precisa_das_bibliotecas(tmp_path, capsys, monkeypatch):
    def proibido():
        raise AssertionError("não deveria autenticar numa simulação")
    monkeypatch.setattr(youtube, "yt", proibido)
    j = metadados(tmp_path)
    youtube.cmd_video(j, PERFIL, confirmar=False)
    saida = capsys.readouterr().out
    assert "SIMULAÇÃO" in saida and "@cozinhaem15" in saida
    assert "resultado" not in json.loads(j.read_text(encoding="utf-8"))


def test_padrao_e_privado():
    b = youtube.corpo({"titulo": "t"}, PERFIL)
    assert b["status"]["privacyStatus"] == "private"
    assert b["snippet"]["categoryId"] == "26"           # do perfil
    assert b["snippet"]["defaultLanguage"] == "pt-BR"


def test_agendamento_forca_privado_e_converte_para_utc():
    b = youtube.corpo({"titulo": "t", "privacidade": "public", "publicar_em": "2099-01-10T12:00:00-03:00"}, PERFIL)
    assert b["status"]["privacyStatus"] == "private"
    assert b["status"]["publishAt"] == "2099-01-10T15:00:00.000Z"


def test_validacao(tmp_path):
    erros = youtube.valida({"arquivo": str(tmp_path / "nao.mp4"), "titulo": "x" * 101,
                            "publicar_em": "2020-01-01T00:00:00-03:00", "privacidade": "aberto"})
    texto = " | ".join(erros)
    for trecho in ("101 caracteres", "já passou", "privacidade", "não encontrado"):
        assert trecho in texto


def test_nao_reenvia(tmp_path):
    j = metadados(tmp_path)
    m = json.loads(j.read_text(encoding="utf-8"))
    m["resultado"] = {"video_id": "abc"}
    j.write_text(json.dumps(m), encoding="utf-8")
    with pytest.raises(youtube.ErroPublicacao, match="Já enviado"):
        youtube.cmd_video(j, PERFIL, confirmar=True)


def test_canal_obrigatorio():
    with pytest.raises(youtube.ErroPublicacao):
        youtube.canal_esperado({"plataformas": {"youtube": {"canal": "semarroba"}}})


def test_cli_novo_cria_as_pastas(home_isolado, capsys):
    cli.main(["novo", "Meu Primeiro Vídeo", "--data", "2027-01-05"])
    proj = home_isolado / "projetos" / "2027-01-05_meu-primeiro-video"
    for sub in cli.PASTAS_PROJETO:
        assert (proj / sub).is_dir()


def test_cli_receitas_lista(capsys):
    cli.main(["receitas"])
    out = capsys.readouterr().out
    assert "podcast_video" in out and "shorts" in out and "video_falado" in out


def test_cli_perfil_validar(home_isolado, capsys):
    home_isolado.mkdir(parents=True, exist_ok=True)
    (home_isolado / "perfil.toml").write_text((RAIZ / "exemplos" / "perfil_iniciante.toml").read_text(encoding="utf-8"),
                                              encoding="utf-8")
    cli.main(["perfil", "validar"])
    assert "Perfil válido" in capsys.readouterr().out
