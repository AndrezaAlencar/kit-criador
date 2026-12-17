"""Render a partir de um plano de edição (skills/editar/references/plano.md) e cortes verticais.

Como funciona:
1. Cada trecho vira uma parte (.mkv, H.264 + PCM) com as pausas longas encurtadas. Os intervalos mantidos são
   alinhados à grade de quadros, para o áudio e o vídeo terem exatamente a mesma duração (sem dessincronia
   acumulada a cada corte).
2. As partes são concatenadas sem recodificar o vídeo; o áudio inteiro passa pelo nivelamento e pelo loudnorm.
3. A legenda e os capítulos são recalculados para o tempo do vídeo final.
As partes ficam em <saida>.partes/ e são reaproveitadas se o render for interrompido (--retomar é o padrão).
"""
from __future__ import annotations

import hashlib
import json
import math
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from . import legenda, midia

TAXA = 48000


@dataclass
class Clipe:
    arquivo: Path
    ini: float
    fim: float
    palavras: list[dict] = field(default_factory=list)
    manter_pausas: bool = False
    capitulo: str | None = None
    inteiro: bool = False            # vinheta: o arquivo inteiro, sem cortes
    intervalos: list[tuple[float, float]] = field(default_factory=list)


def grade(t: float, fps: float) -> float:
    return round(t * fps) / fps


def calcula_intervalos(c: Clipe, fps: float, pausa_longa: float, pausa_vira: float) -> list[tuple[float, float]]:
    """Intervalos da fonte que ficam no vídeo, com as pausas > pausa_longa reduzidas a pausa_vira
    (entre palavras e também no começo e no fim do trecho)."""
    ws = [w for w in c.palavras if w["ini"] >= c.ini - 0.05 and w["fim"] <= c.fim + 0.05]
    ini, fim, cortes = c.ini, c.fim, []
    if not c.manter_pausas and pausa_longa and ws:
        if ws[0]["ini"] - ini > pausa_longa:
            ini = ws[0]["ini"] - pausa_vira / 2
        if fim - ws[-1]["fim"] > pausa_longa:
            fim = ws[-1]["fim"] + pausa_vira / 2
        for a, b in zip(ws, ws[1:]):
            if b["ini"] - a["fim"] > pausa_longa:
                cortes.append((a["fim"] + pausa_vira / 2, b["ini"] - pausa_vira / 2))
    out, cur = [], ini
    for c0, c1 in cortes:
        out.append((cur, c0))
        cur = c1
    out.append((cur, fim))
    snap = [(grade(a, fps), grade(b, fps)) for a, b in out]
    return [(a, b) for a, b in snap if b - a >= 1 / fps]


def mapeia_palavras(c: Clipe, deslocamento: float) -> list[dict]:
    """Palavras do clipe no tempo do vídeo final."""
    out, base = [], deslocamento
    for a, b in c.intervalos:
        for w in c.palavras:
            if w["ini"] >= a - 0.02 and w["fim"] <= b + 0.02:
                out.append({"t": w["t"], "ini": round(base + max(w["ini"], a) - a, 3),
                            "fim": round(base + min(w["fim"], b) - a, 3)})
        base += b - a
    return out


def _expr(intervalos: list[tuple[float, float]], origem: float, eps: float) -> str:
    return "+".join(f"between(t,{a - origem:.4f},{b - origem - eps:.4f})" for a, b in intervalos)


def _escala(w: int, h: int) -> str:
    return (f"scale={w}:{h}:force_original_aspect_ratio=decrease:out_color_matrix=bt709:out_range=tv,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,"
            "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv")


COR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
# Grava a marcação bt709 no próprio fluxo H.264. Necessário porque, em ffmpeg 6.x, a cópia sem recodificar
# (concatenação das partes) perde as cores primárias e a curva de transferência.
MARCA_COR = ["-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1"]


def _args_filtro(filtro: str, pasta: Path, nome: str) -> list[str]:
    """Filtros longos vão para arquivo (limite de linha de comando do Windows)."""
    if len(filtro) < 8000:
        return ["-filter_complex", filtro]
    arq = pasta / f"{nome}.filtro.txt"
    arq.write_text(filtro, encoding="utf-8")
    return ["-/filter_complex", str(arq)] if midia.versao_ffmpeg() >= (7, 0) else ["-filter_complex_script", str(arq)]


def renderiza_parte(c: Clipe, destino: Path, w: int, h: int, fps: float, crf: int) -> None:
    if c.inteiro:
        filtro = (f"[0:v]fps={fps},{_escala(w, h)}[v];"
                  f"[0:a]aresample={TAXA},aformat=sample_fmts=s16:channel_layouts=stereo[a]")
        entrada = ["-i", str(c.arquivo)]
    else:
        a0, a1 = c.intervalos[0][0], c.intervalos[-1][1]
        sel = _expr(c.intervalos, a0, 0.5 / fps)
        sel_a = _expr(c.intervalos, a0, 0.0001)
        filtro = (f"[0:v]fps={fps},select='{sel}',setpts=N/{fps}/TB,{_escala(w, h)}[v];"
                  f"[0:a]aresample={TAXA},aselect='{sel_a}',asetpts=N/SR/TB,"
                  f"aformat=sample_fmts=s16:channel_layouts=stereo[a]")
        entrada = ["-ss", f"{a0:.4f}", "-t", f"{a1 - a0 + 1:.4f}", "-i", str(c.arquivo)]
    tmp = destino.with_suffix(".tmp.mkv")
    midia.roda(["-y", *entrada, *_args_filtro(filtro, destino.parent, destino.stem), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), *COR, "-c:a", "pcm_s16le", str(tmp)])
    tmp.replace(destino)


def filtro_audio_final(receita: dict) -> str:
    au, ed = receita.get("audio", {}), receita.get("edicao", {})
    partes = []
    if ed.get("nivelar_vozes"):
        partes.append("dynaudnorm=f=250:g=15:p=0.95:m=10")
    alvo_tp = au.get("pico_max_dbtp", -1.0) - 1.0
    partes.append(f"loudnorm=I={au.get('lufs_alvo', -14)}:TP={alvo_tp}:LRA={au.get('lra_max', 9)}")
    partes.append(f"aresample={TAXA}")
    return ",".join(partes)


def _carrega_palavras(caminho: Path | None) -> list[dict]:
    if not caminho:
        return []
    return json.loads(caminho.read_text(encoding="utf-8"))["palavras"]


def carrega_plano(plano_path: Path) -> tuple[list[Clipe], dict]:
    plano = json.loads(plano_path.read_text(encoding="utf-8"))
    proj = plano_path.resolve().parent.parent
    cache: dict[Path, list[dict]] = {}

    def p(x):
        return (proj / x).resolve() if x else None

    def clipe(d: dict) -> Clipe:
        pal = p(d.get("palavras"))
        if pal and pal not in cache:
            cache[pal] = _carrega_palavras(pal)
        return Clipe(p(d["arquivo"]), float(d["ini"]), float(d["fim"]), cache.get(pal, []),
                     bool(d.get("manter_pausas")), d.get("capitulo"))

    clipes: list[Clipe] = []
    if plano.get("gancho"):
        clipes.append(clipe(plano["gancho"]))
    if plano.get("vinheta"):
        v = p(plano["vinheta"])
        clipes.append(Clipe(v, 0, midia.resumo(v)["duracao_s"], inteiro=True))
    clipes += [clipe(t) for t in plano["trechos"]]
    for c in clipes:
        if not c.arquivo.exists():
            raise FileNotFoundError(f"arquivo do plano não existe: {c.arquivo}")
    return clipes, plano


def render_plano(plano_path: Path, saida: Path, receita: dict, crf: int = 20, manter_partes: bool = False,
                 log=print) -> dict:
    clipes, _ = carrega_plano(plano_path)
    fmt, ed, lg = receita["formato"], receita.get("edicao", {}), receita.get("legenda", {})
    w, h, fps = fmt["largura"], fmt["altura"], fmt.get("fps", 30)
    partes_dir = saida.with_suffix(".partes")
    partes_dir.mkdir(parents=True, exist_ok=True)

    t, palavras_final, capitulos, lista = 0.0, [], [], []
    for i, c in enumerate(clipes):
        if c.inteiro:
            c.intervalos = [(0.0, math.floor(c.fim * fps) / fps)]
        else:
            c.intervalos = calcula_intervalos(c, fps, ed.get("pausa_longa_s", 0), ed.get("pausa_vira_s", 0))
        dur = sum(b - a for a, b in c.intervalos)
        if c.capitulo:
            capitulos.append([t, c.capitulo])
        if not c.inteiro:
            palavras_final += mapeia_palavras(c, t)
        chave = hashlib.sha1(json.dumps([str(c.arquivo), c.intervalos, w, h, fps, crf]).encode()).hexdigest()[:10]
        destino = partes_dir / f"{i:03d}_{chave}.mkv"
        if destino.exists() and destino.stat().st_size > 0:
            log(f"  parte {i + 1}/{len(clipes)}: reaproveitada")
        else:
            log(f"  parte {i + 1}/{len(clipes)}: {c.arquivo.name} {c.ini:.1f}–{c.fim:.1f} s "
                f"({len(c.intervalos)} intervalos, {dur:.1f} s)")
            renderiza_parte(c, destino, w, h, fps, crf)
        lista.append((destino, dur))
        t += dur

    if capitulos:
        capitulos[0][0] = 0.0       # o primeiro capítulo cobre gancho e vinheta
    lista_txt = partes_dir / "lista.txt"
    # outpoint = duração exata de cada parte. Sem ele, o concat do ffmpeg 6.x posiciona a parte seguinte pela
    # duração do contêiner, que pode ser maior que o conteúdo, e abre um buraco entre as partes.
    lista_txt.write_text("".join(f"file '{p.as_posix()}'\noutpoint {d:.6f}\n" for p, d in lista), encoding="utf-8")
    log("  juntando as partes e nivelando o áudio...")
    tmp = saida.with_suffix(".tmp.mp4")
    midia.roda(["-y", "-f", "concat", "-safe", "0", "-i", str(lista_txt), "-map", "0:v", "-map", "0:a",
                "-c:v", "copy", *MARCA_COR, "-af", filtro_audio_final(receita), "-c:a", "aac", "-b:a", "192k", *COR,
                "-movflags", "+faststart", str(tmp)])
    tmp.replace(saida)

    out = {"video": str(saida), "duracao_s": round(t, 2)}
    if palavras_final:
        srt_path = saida.with_suffix(".srt")
        bl = legenda.blocos(palavras_final, lg.get("max_caracteres", 42), lg.get("max_linhas", 2), lg.get("fala_max_s", 7))
        srt_path.write_text(legenda.srt(bl), encoding="utf-8")
        out["legenda"] = str(srt_path)
    if capitulos:
        cap_path = saida.with_suffix(".capitulos.txt")
        cap_path.write_text("".join(f"{legenda.tempo_capitulo(a)} {b}\n" for a, b in capitulos), encoding="utf-8")
        out["capitulos"] = str(cap_path)
    if not manter_partes:
        shutil.rmtree(partes_dir, ignore_errors=True)
    return out


def recorte_vertical(w: int, h: int, cx: float, cy: float, zoom: float) -> tuple[int, int, int, int]:
    ch = h / zoom
    cw = ch * 9 / 16
    if cw > w:
        cw, ch = w, w * 16 / 9
    cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
    x = int(min(max(cx * w - cw / 2, 0), w - cw)) // 2 * 2
    y = int(min(max(cy * h - ch / 2, 0), h - ch)) // 2 * 2
    return cw, ch, x, y


def render_vertical(fonte: Path, ini: float, fim: float, saida: Path, receita: dict, palavras_path: Path | None,
                    cx: float = 0.5, cy: float = 0.5, zoom: float = 1.0) -> dict:
    fmt, ed, lg = receita["formato"], receita.get("edicao", {}), receita.get("legenda", {})
    W, H, fps = fmt["largura"], fmt["altura"], fmt.get("fps", 30)
    info = midia.resumo(fonte)["video"]
    sw, sh = info["largura"], info["altura"]
    if abs(info["rotacao"]) in (90, 270):
        sw, sh = sh, sw
    c = Clipe(fonte, ini, fim, _carrega_palavras(palavras_path))
    c.intervalos = calcula_intervalos(c, fps, ed.get("pausa_longa_s", 0), ed.get("pausa_vira_s", 0))
    palavras = mapeia_palavras(c, 0.0)
    cw, ch, x, y = recorte_vertical(sw, sh, cx, cy, zoom)

    saida.parent.mkdir(parents=True, exist_ok=True)
    trabalho = saida.with_suffix(".partes")
    trabalho.mkdir(exist_ok=True)
    queimar, aviso = "", None
    if palavras and ed.get("legenda") == "queimada" and not midia.tem_filtro("ass"):
        aviso = ("este ffmpeg não tem libass: o corte saiu SEM legenda queimada. Instale um ffmpeg completo "
                 "(docs/instalacao.md) ou queime a legenda no app de edição.")
    elif palavras and ed.get("legenda") == "queimada":
        bl = legenda.blocos(palavras, lg.get("max_caracteres", 24), lg.get("max_linhas", 2), lg.get("fala_max_s", 3))
        margem = int(H * ed.get("legenda_fora_da_base", 0.25)) + 80
        (trabalho / "legenda.ass").write_text(legenda.ass(bl, W, H, int(H * 0.044), margem), encoding="utf-8")
        queimar = ",ass=legenda.ass"     # caminho relativo: o ffmpeg roda dentro da pasta de trabalho
    a0, a1 = c.intervalos[0][0], c.intervalos[-1][1]
    filtro = (f"[0:v]fps={fps},select='{_expr(c.intervalos, a0, 0.5 / fps)}',setpts=N/{fps}/TB,"
              f"crop={cw}:{ch}:{x}:{y},{_escala(W, H)}{queimar}[v];"
              f"[0:a]aresample={TAXA},aselect='{_expr(c.intervalos, a0, 0.0001)}',asetpts=N/SR/TB,"
              f"{filtro_audio_final(receita)}[a]")
    tmp = saida.with_suffix(".tmp.mp4").resolve()
    midia.roda(["-y", "-ss", f"{a0:.4f}", "-t", f"{a1 - a0 + 1:.4f}", "-i", str(fonte.resolve()),
                *_args_filtro(filtro, trabalho, "vertical"), "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-preset", "medium", "-crf", "20", *COR, *MARCA_COR, "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", str(tmp)], cwd=trabalho)
    tmp.replace(saida)
    shutil.rmtree(trabalho, ignore_errors=True)
    out = {"video": str(saida), "duracao_s": round(sum(b - a for a, b in c.intervalos), 2),
           "recorte": {"largura": cw, "altura": ch, "x": x, "y": y}, "legenda_queimada": bool(queimar)}
    if aviso:
        out["aviso"] = aviso
    return out
