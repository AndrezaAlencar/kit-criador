"""Validação do perfil do criador (perfil.toml). Sem dependências: as regras estão aqui, legíveis."""
from __future__ import annotations

from . import config

NIVEIS = ("iniciante", "intermediario", "avancado")
CAMERAS = ("celular", "webcam", "camera")
AUDIOS = ("embutido", "lapela", "usb", "interface")
EDICAO = ("automatica", "assistida", "manual")
FREQUENCIAS = ("diaria", "semanal", "quinzenal", "mensal", "livre")


def valida(p: dict) -> tuple[list[str], list[str]]:
    """Devolve (erros, avisos). Erro impede o uso; aviso só informa."""
    erros: list[str] = []
    avisos: list[str] = []

    def pega(caminho: str):
        cur = p
        for k in caminho.split("."):
            if not isinstance(cur, dict) or k not in cur:
                return None
            cur = cur[k]
        return cur

    def obrigatorio(caminho: str, tipo=str):
        v = pega(caminho)
        if v is None or v == "":
            erros.append(f"falta '{caminho}'")
        elif not isinstance(v, tipo):
            erros.append(f"'{caminho}' deveria ser {tipo.__name__}")
        return v

    def opcao(caminho: str, opcoes: tuple, obrig: bool = True):
        v = pega(caminho)
        if v is None:
            if obrig:
                erros.append(f"falta '{caminho}' (opções: {', '.join(opcoes)})")
        elif v not in opcoes:
            erros.append(f"'{caminho}' = '{v}' não é válido (opções: {', '.join(opcoes)})")

    if p.get("versao") != 1:
        erros.append("'versao' deve ser 1")
    obrigatorio("criador.projeto")
    opcao("criador.nivel", NIVEIS)
    obrigatorio("conteudo.tema")
    obrigatorio("conteudo.publico")
    opcao("conteudo.frequencia", FREQUENCIAS, obrig=False)
    rid = obrigatorio("conteudo.receita")
    if isinstance(rid, str):
        try:
            config.carrega_receita(rid)
        except KeyError as e:
            erros.append(str(e))
    for d in pega("conteudo.derivados") or []:
        try:
            config.carrega_receita(d)
        except KeyError as e:
            erros.append(f"derivado: {e}")
    opcao("equipamento.camera", CAMERAS)
    opcao("equipamento.audio", AUDIOS)
    opcao("equipamento.edicao", EDICAO)

    yt = pega("plataformas.youtube") or {}
    if yt.get("ativo"):
        canal = yt.get("canal", "")
        if not canal.startswith("@"):
            erros.append("'plataformas.youtube.canal' deve ser o @ do canal (trava de segurança da publicação)")
    elif not pega("plataformas"):
        avisos.append("nenhuma plataforma ativa: a publicação vai gerar só o pacote para colar à mão")

    nomes = pega("nomes") or {}
    for certo, errados in nomes.items():
        if not isinstance(errados, list):
            erros.append(f"'nomes.{certo}' deve ser uma lista de formas erradas")
    if not pega("referencias.canais"):
        avisos.append("sem canais de referência: a análise de nicho e as ideias de pauta ficam mais genéricas")
    if not pega("conteudo.pessoas"):
        avisos.append("sem 'conteudo.pessoas': as faixas de nome e a revisão da legenda não terão nomes para conferir")
    return erros, avisos


def correcoes(p: dict) -> dict[str, str]:
    """{forma_errada: forma_certa}, a partir de [nomes] do perfil e das pessoas (sempre certas)."""
    out: dict[str, str] = {}
    for certo, errados in (p.get("nomes") or {}).items():
        for e in errados:
            out[e] = certo
    return out
