"""Controle de qualidade por números: mede um vídeo (final ou bruto) contra os limites da receita.

Status de cada item: OK, ATENÇÃO (segue com ressalva) ou FALHA (volta para a etapa).
Veredito: REPROVADO se houver FALHA; APROVADO COM RESSALVAS se houver ATENÇÃO; APROVADO se tudo OK.
"""
from __future__ import annotations

import json
import re
import statistics
from pathlib import Path

from . import legenda, midia

OK, ATENCAO, FALHA = "OK", "ATENÇÃO", "FALHA"


class Relatorio:
    def __init__(self, arquivo: str, receita: dict, modo: str):
        self.arquivo, self.receita, self.modo = arquivo, receita, modo
        self.itens: list[dict] = []
        self.medidas: dict = {}

    def item(self, grupo: str, nome: str, valor, padrao: str, status: str, obs: str = ""):
        self.itens.append({"grupo": grupo, "item": nome, "valor": valor, "padrao": padrao, "status": status, "obs": obs})

    @property
    def veredito(self) -> str:
        sts = {i["status"] for i in self.itens}
        return "REPROVADO" if FALHA in sts else "APROVADO COM RESSALVAS" if ATENCAO in sts else "APROVADO"

    def json(self) -> dict:
        return {"arquivo": self.arquivo, "receita": self.receita.get("id"), "modo": self.modo,
                "veredito": self.veredito, "itens": self.itens, "medidas": self.medidas}

    def markdown(self) -> str:
        ls = [f"# Controle de qualidade: {Path(self.arquivo).name}", "",
              f"- Receita: `{self.receita.get('id')}` · modo: {self.modo}",
              f"- **Veredito: {self.veredito}**", "",
              "| Grupo | Item | Valor | Padrão | Status | Observação |", "|---|---|---|---|---|---|"]
        for i in self.itens:
            ls.append(f"| {i['grupo']} | {i['item']} | {i['valor']} | {i['padrao']} | {i['status']} | {i['obs']} |")
        if self.modo == "final":
            ls += ["", "## Revisão visual", "",
                   "Extraia quadros e anote OK ou o problema, com o tempo (skills/editar/references/padroes_tecnicos.md):",
                   "", "- [ ] Enquadramento", "- [ ] Presença", "- [ ] Cor", "- [ ] Foco",
                   "- [ ] Texto na tela", "- [ ] Nada estranho"]
        return "\n".join(ls) + "\n"


# ---------- utilidades ----------
def faixa(valor: float, ok: tuple[float, float], atencao: tuple[float, float]) -> str:
    if ok[0] <= valor <= ok[1]:
        return OK
    if atencao[0] <= valor <= atencao[1]:
        return ATENCAO
    return FALHA


def percentil(vs: list[float], p: float) -> float:
    s = sorted(vs)
    if not s:
        return float("nan")
    k = (len(s) - 1) * p / 100
    f = int(k)
    return s[f] + (s[min(f + 1, len(s) - 1)] - s[f]) * (k - f)


def _num(s: str) -> float:
    return float("-inf") if "inf" in s else float(s)


# ---------- medições (ffmpeg) ----------
def mede_loudness(arq: str, silencio_db: float, silencio_s: float) -> dict:
    p = midia.roda(["-i", arq, "-vn", "-af",
                    f"silencedetect=n={silencio_db}dB:d={silencio_s},ebur128=peak=true", "-f", "null", "-"])
    err = p.stderr
    resumo = err[err.rfind("Summary:"):]
    m_i = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", resumo)
    m_lra = re.search(r"LRA:\s+(-?[\d.]+) LU\b", resumo)
    m_pk = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", resumo)
    silencios = [(float(a), float(d)) for a, d in
                 re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", err)]
    return {"lufs": _num(m_i.group(1)) if m_i else None, "lra": float(m_lra.group(1)) if m_lra else None,
            "pico_dbtp": _num(m_pk.group(1)) if m_pk else None,
            "silencios": [{"fim_s": round(f, 2), "duracao_s": round(d, 2)} for f, d in silencios]}


def mede_janelas(arq: str, taxa: int = 48000, janela_s: float = 0.05) -> dict:
    """Pico e RMS em janelas de 50 ms: pico máximo, janelas saturadas e piso de ruído (p5 do RMS)."""
    n = int(taxa * janela_s)
    p = midia.roda(["-i", arq, "-vn", "-af",
                    f"aresample={taxa},asetnsamples=n={n}:p=0,"
                    "astats=metadata=1:reset=1:measure_perchannel=none:measure_overall=Peak_level+RMS_level,"
                    "ametadata=print", "-f", "null", "-"])
    picos = [_num(x) for x in re.findall(r"lavfi\.astats\.Overall\.Peak_level=(\S+)", p.stderr)]
    rms = [v for v in (_num(x) for x in re.findall(r"lavfi\.astats\.Overall\.RMS_level=(\S+)", p.stderr))
           if v != float("-inf")]
    return {"pico_dbfs": max(picos) if picos else None,
            "janelas_saturadas": sum(1 for v in picos if v >= -0.1),
            "janelas": len(picos),
            "ruido_p5_db": round(percentil(rms, 5), 1) if rms else None}


def mede_video(arq: str, detalhado: bool = True) -> dict:
    """Brilho (YAVG) a 2 quadros/s; com detalhado, quadros pretos e imagem congelada."""
    filtros = "fps=2,scale=320:-2"
    if detalhado:
        filtros += ",blackdetect=d=0.5:pic_th=0.97,freezedetect=n=-60dB:d=3"
    filtros += ",signalstats,metadata=print:key=lavfi.signalstats.YAVG"
    p = midia.roda(["-i", arq, "-an", "-vf", filtros, "-f", "null", "-"])
    y = [float(x) for x in re.findall(r"lavfi\.signalstats\.YAVG=([\d.]+)", p.stderr)]
    pretos = [(float(a), float(d)) for a, d in re.findall(r"black_start:([\d.]+) black_end:[\d.]+ black_duration:([\d.]+)", p.stderr)]
    congelados = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", p.stderr)]
    return {"brilho_mediana": round(statistics.median(y), 1) if y else None,
            "brilho_variacao": round(percentil(y, 95) - percentil(y, 5), 1) if y else None,
            "pretos": [{"ini_s": round(a, 1), "duracao_s": round(d, 1)} for a, d in pretos],
            "congelados_s": [round(c, 1) for c in congelados]}


# ---------- QC ----------
def qc_final(arq: str, receita: dict, legenda_srt: str | None = None, capitulos: str | None = None,
             nomes_errados: dict[str, str] | None = None, rapido: bool = False) -> Relatorio:
    r = Relatorio(arq, receita, "final")
    fmt, au = receita.get("formato", {}), receita.get("audio", {})
    info = midia.resumo(arq)
    r.medidas["arquivo"] = info
    v, a = info.get("video"), info.get("audio")

    if not v:
        r.item("Imagem", "Faixa de vídeo", "ausente", "presente", FALHA)
    else:
        res = f"{v['largura']}x{v['altura']}"
        alvo = f"{fmt.get('largura')}x{fmt.get('altura')}"
        r.item("Imagem", "Resolução", res, alvo, OK if res == alvo else FALHA)
        alvo_fps = fmt.get("fps", 30)
        r.item("Imagem", "Quadros por segundo", v["fps"], alvo_fps, OK if abs(v["fps"] - alvo_fps) < 0.05 else FALHA)
        cor_ok = all(c == "bt709" for c in v["cor"])
        r.item("Imagem", "Marcação de cor", "/".join(str(c) for c in v["cor"]), "bt709", OK if cor_ok else FALHA,
               "" if cor_ok else "sem a marcação a plataforma pode exibir cor errada")

    dur = info["duracao_s"]
    dmin, dmax = fmt.get("duracao_min_s", 0), fmt.get("duracao_max_s", 10 ** 9)
    datt = fmt.get("duracao_atencao_s")
    if dmin <= dur <= dmax:
        st = OK
    elif datt and dmax < dur <= datt:
        st = ATENCAO
    else:
        st = FALHA if datt else ATENCAO
    r.item("Montagem", "Duração", legenda.tempo_capitulo(dur), f"{dmin:.0f}–{dmax:.0f} s", st)

    if not a:
        r.item("Áudio", "Faixa de áudio", "ausente", "presente", FALHA)
    else:
        lo = mede_loudness(arq, au.get("silencio_db", -50), au.get("silencio_max_s", 2.5))
        r.medidas["loudness"] = lo
        alvo, tol, att = au.get("lufs_alvo", -14), au.get("lufs_tolerancia", 1), au.get("lufs_atencao", 2)
        if lo["lufs"] is not None:
            r.item("Áudio", "Loudness integrada (LUFS)", lo["lufs"], f"{alvo} ± {tol}",
                   faixa(lo["lufs"], (alvo - tol, alvo + tol), (alvo - att, alvo + att)))
        if lo["pico_dbtp"] is not None:
            pk = au.get("pico_max_dbtp", -1)
            r.item("Áudio", "Pico verdadeiro (dBTP)", lo["pico_dbtp"], f"≤ {pk}", OK if lo["pico_dbtp"] <= pk else FALHA)
        if lo["lra"] is not None:
            r.item("Áudio", "Faixa de loudness (LU)", lo["lra"], f"≤ {au.get('lra_max', 9)}",
                   faixa(lo["lra"], (0, au.get("lra_max", 9)), (0, au.get("lra_atencao", 12))))
        longos = [s for s in lo["silencios"] if s["duracao_s"] > au.get("silencio_max_s", 2.5)]
        r.item("Áudio", f"Silêncios > {au.get('silencio_max_s', 2.5)} s", len(longos), "0", OK if not longos else ATENCAO,
               ", ".join(f"{legenda.tempo_capitulo(s['fim_s'] - s['duracao_s'])} ({s['duracao_s']} s)" for s in longos[:5]))
        if v:
            dif = abs(v["duracao_s"] - a["duracao_s"]) * 1000
            r.item("Áudio", "Duração áudio × vídeo (ms)", round(dif), f"≤ {au.get('dessincronia_max_ms', 100)}",
                   OK if dif <= au.get("dessincronia_max_ms", 100) else FALHA)

    if v and not rapido:
        vi = mede_video(arq, detalhado=True)
        r.medidas["video"] = vi
        if vi["brilho_mediana"] is not None:
            r.item("Imagem", "Brilho médio (0–255)", vi["brilho_mediana"], "60–200",
                   OK if 60 <= vi["brilho_mediana"] <= 200 else ATENCAO)
        r.item("Imagem", "Quadros pretos", len(vi["pretos"]), "0", OK if not vi["pretos"] else ATENCAO,
               ", ".join(legenda.tempo_capitulo(p["ini_s"]) for p in vi["pretos"][:5]))
        r.item("Imagem", "Imagem congelada (≥ 3 s)", len(vi["congelados_s"]), "0", OK if not vi["congelados_s"] else ATENCAO,
               ", ".join(legenda.tempo_capitulo(c) for c in vi["congelados_s"][:5]))

    if legenda_srt:
        _qc_legenda(r, Path(legenda_srt).read_text(encoding="utf-8-sig"), receita, dur, nomes_errados or {})
    if capitulos:
        _qc_capitulos(r, Path(capitulos).read_text(encoding="utf-8-sig"), receita, dur)
    elif receita.get("edicao", {}).get("capitulos"):
        r.item("Capítulos", "Arquivo de capítulos", "não informado", "--capitulos", ATENCAO, "a receita pede capítulos")
    return r


def _qc_legenda(r: Relatorio, texto: str, receita: dict, dur: float, nomes_errados: dict[str, str]):
    lg = receita.get("legenda", {})
    falas = legenda.le_srt(texto)
    if not falas:
        r.item("Legenda", "Falas", 0, "> 0", FALHA, "SRT vazio ou ilegível")
        return
    sobre = sum(1 for x, y in zip(falas, falas[1:]) if y["ini"] < x["fim"] - 0.001)
    r.item("Legenda", "Sobreposição de falas", sobre, "0", OK if not sobre else FALHA)
    fmin, fmax = lg.get("fala_min_s", 0.5), lg.get("fala_max_s", 8)
    fora = sum(1 for f in falas if not fmin <= f["fim"] - f["ini"] <= fmax)
    r.item("Legenda", "Duração das falas", f"{fora} fora", f"{fmin}–{fmax} s (2%)",
           OK if fora <= 0.02 * len(falas) else ATENCAO)
    ml, mc = lg.get("max_linhas", 2), lg.get("max_caracteres", 42)
    longas = sum(1 for f in falas if len(f["linhas"]) > ml or any(len(x) > mc for x in f["linhas"]))
    r.item("Legenda", "Linhas", f"{longas} fora", f"≤ {ml} de ≤ {mc} car. (2%)",
           OK if longas <= 0.02 * len(falas) else ATENCAO)
    cobre = falas[-1]["fim"]
    r.item("Legenda", "Cobertura até", legenda.tempo_capitulo(cobre), "até os 2 últimos minutos",
           OK if cobre >= dur - 120 or dur < 240 else ATENCAO)
    if nomes_errados:
        corpo = " ".join(" ".join(f["linhas"]) for f in falas)
        achados = sorted({e for e in nomes_errados if re.search(rf"(?<!\w){re.escape(e)}(?!\w)", corpo, re.I)})
        r.item("Legenda", "Nomes errados do perfil", len(achados), "0", OK if not achados else FALHA,
               ", ".join(f"{e} → {nomes_errados[e]}" for e in achados))


def _qc_capitulos(r: Relatorio, texto: str, receita: dict, dur: float):
    cp = receita.get("capitulos", {})
    caps = legenda.le_capitulos(texto)
    problemas = []
    if not caps or caps[0][0] != 0:
        problemas.append("não começa em 00:00")
    if len(caps) < cp.get("minimo", 3):
        problemas.append(f"{len(caps)} capítulos (mín. {cp.get('minimo', 3)})")
    tempos = [t for t, _ in caps] + [dur]
    curtos = [caps[i][1] for i in range(len(caps)) if tempos[i + 1] - tempos[i] < cp.get("duracao_min_s", 10)]
    if curtos:
        problemas.append("curtos: " + ", ".join(curtos[:3]))
    if any(b <= a for a, b in zip(tempos, tempos[1:-1])):
        problemas.append("fora de ordem")
    r.item("Capítulos", "Regras da plataforma", len(caps), f"00:00, ≥ {cp.get('minimo', 3)}, ≥ {cp.get('duracao_min_s', 10)} s",
           OK if not problemas else FALHA, "; ".join(problemas))


def qc_bruto(arq: str, receita: dict, rapido: bool = False) -> Relatorio:
    r = Relatorio(arq, receita, "bruto")
    c = receita.get("captacao", {})
    info = midia.resumo(arq)
    r.medidas["arquivo"] = info
    v, a = info.get("video"), info.get("audio")
    if v:
        r.item("Técnico", "Resolução / fps", f"{v['largura']}x{v['altura']} @ {v['fps']}", "informativo", OK,
               "rotação " + str(v["rotacao"]) if v["rotacao"] else "")
        hdr = v["cor"][2] in ("smpte2084", "arib-std-b67")
        r.item("Técnico", "Faixa dinâmica", "HDR" if hdr else "SDR", "SDR", FALHA if hdr else OK,
               "HDR exige conversão e costuma lavar a cor: desligue no celular" if hdr else "")
    if a:
        r.item("Técnico", "Canais de áudio", a["canais"], "estéreo com 2 microfones", OK if a["canais"] >= 2 else ATENCAO,
               "" if a["canais"] >= 2 else "mono: as vozes chegam somadas e não dá para nivelar cada uma")
        lo = mede_loudness(arq, -50, 2.5)
        ja = mede_janelas(arq)
        r.medidas.update({"loudness": lo, "janelas": ja})
        if ja["pico_dbfs"] is not None:
            r.item("Áudio", "Pico (dBFS)", round(ja["pico_dbfs"], 1), f"≤ {c.get('pico_max_dbfs', -6)}",
                   faixa(ja["pico_dbfs"], (-200, c.get("pico_max_dbfs", -6)), (-200, c.get("pico_falha_dbfs", -1))))
        r.item("Áudio", "Janelas saturadas (50 ms)", ja["janelas_saturadas"], "0",
               OK if ja["janelas_saturadas"] == 0 else ATENCAO if ja["janelas_saturadas"] <= 3 else FALHA,
               "cada uma é um trecho distorcido" if ja["janelas_saturadas"] else "")
        if lo["lufs"] is not None:
            r.item("Áudio", "Loudness (LUFS)", lo["lufs"], f"{c.get('lufs_min', -20)} a {c.get('lufs_max', -16)}",
                   faixa(lo["lufs"], (c.get("lufs_min", -20), c.get("lufs_max", -16)),
                         (c.get("lufs_atencao_min", -24), c.get("lufs_atencao_max", -14))))
        if ja["ruido_p5_db"] is not None:
            r.item("Áudio", "Piso de ruído (dB)", ja["ruido_p5_db"], f"≤ {c.get('ruido_max_db', -55)}",
                   faixa(ja["ruido_p5_db"], (-200, c.get("ruido_max_db", -55)), (-200, c.get("ruido_falha_db", -48))))
    if v and not rapido:
        vi = mede_video(arq, detalhado=False)
        r.medidas["video"] = vi
        bmin, bmax = c.get("brilho_min", 100), c.get("brilho_max", 180)
        if vi["brilho_mediana"] is not None:
            r.item("Luz", "Brilho médio (0–255)", vi["brilho_mediana"], f"{bmin}–{bmax}",
                   OK if bmin <= vi["brilho_mediana"] <= bmax else ATENCAO)
            r.item("Luz", "Variação do brilho (p95–p5)", vi["brilho_variacao"], f"≤ {c.get('variacao_brilho_max', 10)}",
                   faixa(vi["brilho_variacao"], (0, c.get("variacao_brilho_max", 10)), (0, c.get("variacao_brilho_falha", 20))),
                   "exposição variando = modo automático; trave ISO e obturador"
                   if vi["brilho_variacao"] > c.get("variacao_brilho_max", 10) else "")
    return r


def pasta_qc(arq: str) -> Path:
    """<projeto>/qc quando o arquivo está dentro de final/, brutos/ ou plano/; senão <pasta do arquivo>/qc."""
    p = Path(arq).resolve()
    for anc in p.parents:
        if anc.name in ("final", "brutos", "plano"):
            return anc.parent / "qc"
    return p.parent / "qc"


def salva(r: Relatorio, saida: Path) -> tuple[Path, Path]:
    saida.mkdir(parents=True, exist_ok=True)
    base = Path(r.arquivo).stem + (".bruto" if r.modo == "bruto" else "") + ".qc"
    pj, pm = saida / (base + ".json"), saida / (base + ".md")
    pj.write_text(json.dumps(r.json(), ensure_ascii=False, indent=1), encoding="utf-8")
    pm.write_text(r.markdown(), encoding="utf-8")
    return pj, pm
