import json

import pytest

from conftest import PALAVRAS, gera_video, precisa_ffmpeg, receita_pequena
from kit_criador import config, midia, qc, render

pytestmark = precisa_ffmpeg


@pytest.fixture
def projeto(tmp_path):
    p = tmp_path / "proj"
    for sub in ("brutos", "edit", "final/cortes", "qc"):
        (p / sub).mkdir(parents=True)
    gera_video(p / "brutos" / "bruto.mp4")
    (p / "edit" / "bruto.palavras.json").write_text(json.dumps({"palavras": PALAVRAS}), encoding="utf-8")
    return p


def status(r, item):
    return next(i["status"] for i in r.itens if i["item"].startswith(item))


def test_intervalos_encurtam_pausa_e_ficam_na_grade():
    c = render.Clipe(None, 0.0, 12.0, PALAVRAS)
    iv = render.calcula_intervalos(c, 30, 1.2, 0.35)
    assert len(iv) == 2                                  # só a pausa de 3,4 s foi cortada no meio
    for a, b in iv:
        assert abs(a * 30 - round(a * 30)) < 1e-6 and abs(b * 30 - round(b * 30)) < 1e-6
    assert abs(sum(b - a for a, b in iv) - 8.9333) < 0.02


def test_pausa_na_borda_do_trecho_tambem_encurta():
    c = render.Clipe(None, 0.0, 6.0, PALAVRAS)
    iv = render.calcula_intervalos(c, 30, 1.2, 0.35)
    assert iv[-1][1] == pytest.approx(2.9667, abs=0.02)   # 2,8 s de fala + metade da pausa


def test_manter_pausas():
    c = render.Clipe(None, 0.0, 12.0, PALAVRAS, manter_pausas=True)
    assert render.calcula_intervalos(c, 30, 1.2, 0.35) == [(0.0, 12.0)]


def test_render_plano_sincronizado_com_legenda_e_capitulos(projeto):
    plano = {"trechos": [
        {"arquivo": "brutos/bruto.mp4", "ini": 0, "fim": 6.0, "palavras": "edit/bruto.palavras.json", "capitulo": "Abertura"},
        {"arquivo": "brutos/bruto.mp4", "ini": 6.0, "fim": 12.0, "palavras": "edit/bruto.palavras.json", "capitulo": "Assunto"},
    ]}
    (projeto / "edit" / "plano.json").write_text(json.dumps(plano), encoding="utf-8")
    receita = receita_pequena(config.carrega_receita("video_falado"))
    saida = projeto / "final" / "video_v1.mp4"
    out = render.render_plano(projeto / "edit" / "plano.json", saida, receita, crf=28, log=lambda *_: None)

    info = midia.resumo(saida)
    assert info["video"]["largura"] == 640 and info["video"]["altura"] == 360
    assert info["video"]["cor"] == ["bt709", "bt709", "bt709"]
    assert abs(info["video"]["duracao_s"] - info["audio"]["duracao_s"]) < 0.1    # sem dessincronia
    assert abs(out["duracao_s"] - info["video"]["duracao_s"]) < 0.1
    assert out["duracao_s"] < 11                       # a pausa longa saiu
    caps = (projeto / "final" / "video_v1.capitulos.txt").read_text(encoding="utf-8").splitlines()
    assert caps[0] == "00:00 Abertura" and caps[1].endswith("Assunto")
    assert "Sousa" in (projeto / "final" / "video_v1.srt").read_text(encoding="utf-8")
    assert not (projeto / "final" / "video_v1.partes").exists()


def test_qc_final_mede_e_acusa_capitulos_e_nome_errado(projeto, tmp_path):
    receita = receita_pequena(config.carrega_receita("video_falado"))
    video = str(projeto / "brutos" / "bruto.mp4")
    srt = tmp_path / "l.srt"
    srt.write_text("1\n00:00:00,500 --> 00:00:02,800\nOlá com Ana Sousa\n", encoding="utf-8")
    caps = tmp_path / "c.txt"
    caps.write_text("00:05 Começa tarde\n", encoding="utf-8")
    r = qc.qc_final(video, receita, str(srt), str(caps), {"Ana Sousa": "Ana Souza"})
    assert status(r, "Resolução") == qc.OK
    assert status(r, "Marcação de cor") == qc.FALHA          # o vídeo de teste não tem marcação bt709
    assert status(r, "Nomes errados") == qc.FALHA
    assert status(r, "Regras da plataforma") == qc.FALHA
    assert status(r, "Silêncios") == qc.ATENCAO               # 3 s de silêncio > 1,5 s
    assert r.medidas["loudness"]["lufs"] is not None
    assert r.veredito == "REPROVADO"
    pj, pm = qc.salva(r, qc.pasta_qc(video))
    assert pj.parent == projeto / "qc" and pm.exists()


def test_qc_bruto(projeto):
    r = qc.qc_bruto(str(projeto / "brutos" / "bruto.mp4"), config.carrega_receita("video_falado"))
    assert r.medidas["janelas"]["janelas"] > 100
    assert r.medidas["video"]["brilho_mediana"] is not None
    assert status(r, "Canais de áudio") == qc.OK


def test_vertical_com_legenda_queimada(projeto):
    receita = receita_pequena(config.carrega_receita("shorts"), w=270, h=480)
    saida = projeto / "final" / "cortes" / "c1.mp4"
    out = render.render_vertical(projeto / "brutos" / "bruto.mp4", 6.0, 12.0, saida, receita,
                                 projeto / "edit" / "bruto.palavras.json", cx=0.3)
    info = midia.resumo(saida)
    assert (info["video"]["largura"], info["video"]["altura"]) == (270, 480)
    # Sem libass (ex.: ffmpeg do Homebrew), o corte sai sem legenda e com aviso, em vez de quebrar.
    assert out["legenda_queimada"] is midia.tem_filtro("ass")
    assert ("aviso" in out) is not midia.tem_filtro("ass")
    assert info["video"]["cor"] == ["bt709", "bt709", "bt709"]
    assert out["recorte"]["x"] >= 0


def test_recorte_vertical_fica_dentro_do_quadro():
    cw, ch, x, y = render.recorte_vertical(1920, 1080, 0.95, 0.5, 1.0)
    assert x + cw <= 1920 and y + ch <= 1080 and cw / ch == pytest.approx(9 / 16, abs=0.01)
    cw2, ch2, *_ = render.recorte_vertical(3840, 2160, 0.5, 0.4, 1.6)
    assert ch2 == pytest.approx(2160 / 1.6, abs=2)
