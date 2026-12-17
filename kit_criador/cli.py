"""criador: a linha de comando do kit-criador. Rode `criador -h` ou `criador <comando> -h`."""
from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
import tomllib
import unicodedata
from pathlib import Path

from . import __version__, config, midia
from . import perfil as perfil_mod

PASTAS_PROJETO = ("plano", "brutos", "edit", "final/cortes", "qc", "publicacao")
EXT_MIDIA = {".mp4", ".mov", ".mkv", ".m4v", ".avi", ".webm", ".mts", ".wav", ".m4a", ".mp3"}


def _perfil_ou_nada() -> dict:
    try:
        return config.carrega_perfil()
    except FileNotFoundError:
        return {}


def _receita(args, perfil: dict) -> dict:
    rid = getattr(args, "receita", None) or perfil.get("conteudo", {}).get("receita")
    if not rid:
        sys.exit("Informe --receita (ou crie o perfil com a skill 'comecar').")
    return config.carrega_receita(rid)


# ---------- comandos ----------
def c_doctor(args):
    from . import doctor
    r = doctor.verifica()
    if args.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        doctor.imprime(r)


def c_perfil(args):
    caminho = Path(args.arquivo) if args.arquivo else config.perfil_path()
    if not caminho.exists():
        sys.exit(f"Sem perfil em {caminho}. Crie com a skill 'comecar'.")
    try:
        p = config.carrega_toml(caminho)
    except tomllib.TOMLDecodeError as e:
        sys.exit(f"perfil.toml com erro de formato: {e}")
    if args.acao == "mostrar":
        print(f"# {caminho}\n")
        print(caminho.read_text(encoding="utf-8"))
        return
    erros, avisos = perfil_mod.valida(p)
    for e in erros:
        print(f"ERRO: {e}")
    for a in avisos:
        print(f"aviso: {a}")
    if erros:
        sys.exit(1)
    print(f"Perfil válido: {p['criador']['projeto']} · receita {p['conteudo']['receita']} · nível {p['criador']['nivel']}")


def c_receitas(args):
    if args.acao == "mostrar":
        r = config.carrega_receita(args.id)
        print(json.dumps(r, ensure_ascii=False, indent=1) if args.json else _receita_legivel(r))
        return
    for rid in config.receitas_disponiveis():
        r = config.carrega_receita(rid)
        print(f"{rid:<16} {r.get('nome', '')} — {r.get('para_quem', '')}")


def _receita_legivel(r: dict) -> str:
    ls = [f"{r.get('nome')} ({r.get('id')})", r.get("descricao", ""), ""]
    for sec in ("formato", "audio", "edicao", "legenda", "capitulos", "captacao"):
        if sec in r:
            ls.append(f"[{sec}] " + ", ".join(f"{k}={v}" for k, v in r[sec].items()))
    for etapa, passos in r.get("etapas", {}).items():
        ls.append(f"\n{etapa}:")
        ls += [f"  - {p}" for p in passos]
    return "\n".join(ls)


def c_novo(args):
    sem_acento = "".join(c for c in unicodedata.normalize("NFKD", args.nome) if not unicodedata.combining(c))
    nome = re.sub(r"[^a-z0-9-]+", "-", sem_acento.strip().lower()).strip("-")
    data = args.data or datetime.date.today().isoformat()
    base = Path(args.em) if args.em else config.home() / "projetos"
    proj = base / f"{data}_{nome}"
    if proj.exists():
        sys.exit(f"Já existe: {proj}")
    for sub in PASTAS_PROJETO:
        (proj / sub).mkdir(parents=True)
    print(proj)


def c_inventario(args):
    pasta = Path(args.pasta)
    arqs = sorted(p for p in pasta.iterdir() if p.suffix.lower() in EXT_MIDIA) if pasta.is_dir() else [pasta]
    total = 0.0
    for a in arqs:
        try:
            r = midia.resumo(a)
        except RuntimeError as e:
            print(f"NÃO ABRE  {a.name}: {e}")
            continue
        total += r["duracao_s"]
        v, au = r.get("video") or {}, r.get("audio") or {}
        print(f"{a.name:<40} {r['duracao_s'] / 60:7.1f} min  "
              f"{v.get('largura', '-')}x{v.get('altura', '-')} @ {v.get('fps', '-')}  "
              f"{v.get('codec', '-')}  áudio {au.get('canais', '-')} canal(is) {au.get('taxa', '-')} Hz  {r['tamanho_mb']} MB")
    print(f"\n{len(arqs)} arquivo(s), {total / 60:.1f} min no total")


def c_transcrever(args):
    from . import transcrever
    p = _perfil_ou_nada()
    receita = config.carrega_receita(args.receita or p.get("conteudo", {}).get("receita", "video_falado"))
    idioma = args.idioma or p.get("criador", {}).get("idioma", "pt-BR").split("-")[0]
    saida = Path(args.saida) if args.saida else Path(args.video).parent
    r = transcrever.transcreve(Path(args.video), saida, idioma, perfil_mod.correcoes(p), receita, args.modelo)
    print(json.dumps(r, ensure_ascii=False, indent=1))


def c_qc(args):
    from . import qc
    p = _perfil_ou_nada()
    receita = _receita(args, p)
    if args.bruto:
        r = qc.qc_bruto(args.video, receita, rapido=args.rapido)
    else:
        r = qc.qc_final(args.video, receita, args.legenda, args.capitulos, perfil_mod.correcoes(p), rapido=args.rapido)
    pj, pm = qc.salva(r, Path(args.saida) if args.saida else qc.pasta_qc(args.video))
    print(r.markdown())
    print(f"Relatórios: {pm} · {pj}")
    sys.exit(1 if r.veredito == "REPROVADO" else 0)


def c_render(args):
    from . import render
    p = _perfil_ou_nada()
    plano = json.loads(Path(args.plano).read_text(encoding="utf-8"))
    receita = config.carrega_receita(args.receita or plano.get("receita") or p.get("conteudo", {}).get("receita"))
    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    r = render.render_plano(Path(args.plano), saida, receita, crf=args.crf, manter_partes=args.manter_partes)
    print(json.dumps(r, ensure_ascii=False, indent=1))


def c_vertical(args):
    from . import render
    receita = config.carrega_receita(args.receita)
    r = render.render_vertical(Path(args.video), args.ini, args.fim, Path(args.saida), receita,
                               Path(args.palavras) if args.palavras else None, args.cx, args.cy, args.zoom)
    print(json.dumps(r, ensure_ascii=False, indent=1))


def c_youtube(args):
    from . import youtube
    if args.acao == "video" and args.ajuda:
        print(youtube.__doc__)
        return
    p = config.carrega_perfil()
    if args.acao in ("video", "liberar", "atualizar") and not args.json:
        sys.exit("Informe o JSON do vídeo.")
    sys.exit(youtube.main_cli(args.acao, args, p))


# ---------- argparse ----------
def monta() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="criador", description="kit-criador: perfil, receitas, qualidade e publicação.")
    ap.add_argument("--version", action="version", version=f"kit-criador {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("doctor", help="confere a instalação e mostra o nível (0, 1 ou 2)")
    s.add_argument("--json", action="store_true")
    s.set_defaults(f=c_doctor)

    s = sub.add_parser("perfil", help="mostra ou valida o perfil do criador")
    s.add_argument("acao", choices=["mostrar", "validar"])
    s.add_argument("arquivo", nargs="?", help="padrão: <CRIADOR_HOME>/perfil.toml")
    s.set_defaults(f=c_perfil)

    s = sub.add_parser("receitas", help="lista as receitas de formato ou mostra uma")
    s.add_argument("acao", nargs="?", choices=["listar", "mostrar"], default="listar")
    s.add_argument("id", nargs="?")
    s.add_argument("--json", action="store_true")
    s.set_defaults(f=c_receitas)

    s = sub.add_parser("novo", help="cria a pasta de um projeto (plano, brutos, edit, final, qc, publicacao)")
    s.add_argument("nome")
    s.add_argument("--data", help="AAAA-MM-DD (padrão: hoje)")
    s.add_argument("--em", help="pasta onde criar (padrão: <CRIADOR_HOME>/projetos)")
    s.set_defaults(f=c_novo)

    s = sub.add_parser("inventario", help="duração, resolução e áudio de cada arquivo de uma pasta")
    s.add_argument("pasta")
    s.set_defaults(f=c_inventario)

    s = sub.add_parser("transcrever", help="transcreve com whisper.cpp local e corrige os nomes do perfil")
    s.add_argument("video")
    s.add_argument("--saida", help="pasta de saída (padrão: a do vídeo)")
    s.add_argument("--idioma")
    s.add_argument("--modelo", help="arquivo ggml-*.bin (padrão: CRIADOR_WHISPER_MODELO)")
    s.add_argument("--receita")
    s.set_defaults(f=c_transcrever)

    s = sub.add_parser("qc", help="mede um vídeo contra os limites da receita (final ou --bruto)")
    s.add_argument("video")
    s.add_argument("--receita")
    s.add_argument("--bruto", action="store_true", help="limites de captação (teste ou bruto da gravação)")
    s.add_argument("--legenda", help="SRT para conferir")
    s.add_argument("--capitulos", help="arquivo de capítulos para conferir")
    s.add_argument("--rapido", action="store_true", help="pula a análise da imagem")
    s.add_argument("--saida", help="pasta dos relatórios (padrão: <projeto>/qc)")
    s.set_defaults(f=c_qc)

    s = sub.add_parser("render", help="renderiza um plano de edição (edit/plano.json)")
    s.add_argument("plano")
    s.add_argument("saida")
    s.add_argument("--receita")
    s.add_argument("--crf", type=int, default=20)
    s.add_argument("--manter-partes", action="store_true")
    s.set_defaults(f=c_render)

    s = sub.add_parser("vertical", help="corte vertical com legenda queimada")
    s.add_argument("video")
    s.add_argument("ini", type=float)
    s.add_argument("fim", type=float)
    s.add_argument("saida")
    s.add_argument("--palavras", help=".palavras.json do mesmo vídeo")
    s.add_argument("--cx", type=float, default=0.5, help="centro horizontal do rosto (0–1)")
    s.add_argument("--cy", type=float, default=0.5, help="centro vertical do recorte (0–1)")
    s.add_argument("--zoom", type=float, default=1.0)
    s.add_argument("--receita", default="shorts")
    s.set_defaults(f=c_vertical)

    s = sub.add_parser("youtube", help="publicação pela API oficial (simula sem --confirmar)")
    s.add_argument("acao", choices=["auth", "canal", "video", "liberar", "atualizar", "comentarios"])
    s.add_argument("json", nargs="?", help="JSON do vídeo (video, liberar, atualizar)")
    s.add_argument("--confirmar", action="store_true", help="executa de verdade (sem isso, só simula)")
    s.add_argument("--dias", type=int, default=14)
    s.add_argument("--ajuda", action="store_true", help="mostra o formato do JSON")
    s.set_defaults(f=c_youtube)
    return ap


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = monta().parse_args(argv)
    try:
        args.f(args)
    except midia.FaltaFerramenta as e:
        sys.exit(f"Falta ferramenta: {e}")
    except (FileNotFoundError, KeyError) as e:
        sys.exit(f"ERRO: {e}")


if __name__ == "__main__":
    main()
