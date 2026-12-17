"""Confere a instalação e diz em que nível o criador está (0, 1 ou 2)."""
from __future__ import annotations

import importlib.util
import sys

from . import __version__, config, midia, transcrever
from . import perfil as perfil_mod


def verifica() -> dict:
    itens: list[tuple[str, bool, str]] = []

    def item(nome, ok, detalhe=""):
        itens.append((nome, ok, detalhe))

    item("Python ≥ 3.11", sys.version_info >= (3, 11), sys.version.split()[0])

    ff = False
    try:
        v = midia.versao_ffmpeg()
        ff = True
        midia.ffprobe()
        item("ffmpeg e ffprobe", True, f"{midia.ffmpeg()} (versão {v[0]}.{v[1]})")
        libass = midia.tem_filtro("ass")
        item("Legenda queimada nos cortes (libass)", libass,
             "" if libass else "este ffmpeg veio sem libass: os cortes saem sem legenda. Instale um build completo.")
    except midia.FaltaFerramenta as e:
        item("ffmpeg e ffprobe", False, str(e))

    w, m = transcrever.whisper(), transcrever.modelo()
    item("whisper.cpp (transcrição local)", bool(w and m),
         f"{w or 'whisper-cli não encontrado (CRIADOR_WHISPER)'} · modelo: {m or 'não definido (CRIADOR_WHISPER_MODELO)'}")

    libs = all(importlib.util.find_spec(x) for x in ("googleapiclient", "google_auth_oauthlib"))
    item("Bibliotecas do YouTube", libs, "" if libs else 'pip install "kit-criador[youtube]"')
    cred = config.credenciais_dir() / "youtube"
    tem_segredo = (cred / "client_secret.json").exists()
    tem_token = (cred / "token.json").exists()
    item("Credenciais do YouTube", tem_segredo,
         f"{cred} · client_secret: {'sim' if tem_segredo else 'não'} · autorizado: {'sim' if tem_token else 'não'}")

    item("Pasta de dados (CRIADOR_HOME)", config.home().exists(), str(config.home()))
    perfil_ok, yt_ativo = False, False
    try:
        p = config.carrega_perfil()
        erros, avisos = perfil_mod.valida(p)
        perfil_ok = not erros
        yt_ativo = bool(p.get("plataformas", {}).get("youtube", {}).get("ativo"))
        item("Perfil", perfil_ok, "; ".join(erros) if erros else f"{p['criador']['projeto']} · receita {p['conteudo']['receita']}"
             + (f" · {len(avisos)} aviso(s)" if avisos else ""))
    except FileNotFoundError as e:
        item("Perfil", False, str(e))
    except Exception as e:  # TOML inválido etc.
        item("Perfil", False, f"perfil ilegível: {e}")

    nivel = 0
    if ff:
        nivel = 1
        if libs and tem_segredo and yt_ativo:
            nivel = 2
    return {"versao": __version__, "itens": itens, "nivel": nivel, "perfil_ok": perfil_ok}


NIVEIS = {
    0: "Nível 0 — só o Claude: ideias, roteiro, checklist e pacote de publicação para colar.",
    1: "Nível 1 — com ffmpeg: medição de qualidade, edição e cortes.",
    2: "Nível 2 — com a API do YouTube: publicação, agendamento e métricas.",
}


def imprime(r: dict) -> None:
    print(f"kit-criador {r['versao']}\n")
    for nome, ok, det in r["itens"]:
        print(f"  [{'OK' if ok else '--'}] {nome}" + (f"\n        {det}" if det else ""))
    print(f"\n{NIVEIS[r['nivel']]}")
    print(f"Pasta de credenciais (fora de qualquer repositório): {config.credenciais_dir()}")
    if not r["perfil_ok"]:
        print("Próximo passo: crie o perfil com a skill 'comecar'.")
