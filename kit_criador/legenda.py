"""Palavras com tempo → frases, legendas (SRT e ASS) e correção de nomes.

Formato das palavras (arquivo .palavras.json): {"palavras": [{"t": "Olá,", "ini": 0.52, "fim": 0.81}, ...]}
Tempos em segundos do arquivo de origem.
"""
from __future__ import annotations

import re
import unicodedata


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^\w]", "", "".join(c for c in s if not unicodedata.combining(c)))


def corrige(palavras: list[dict], correcoes: dict[str, str]) -> tuple[list[dict], int]:
    """Troca formas erradas (uma ou mais palavras) pela forma certa. Devolve (palavras, n_trocas).
    A comparação ignora maiúsculas, acentos e pontuação; a pontuação final da última palavra é mantida."""
    regras = sorted(((e.split(), c.split()) for e, c in correcoes.items()), key=lambda r: -len(r[0]))
    out, i, n = [], 0, 0
    while i < len(palavras):
        for errado, certo in regras:
            k = len(errado)
            janela = palavras[i:i + k]
            if len(janela) == k and all(_norm(w["t"]) == _norm(e) for w, e in zip(janela, errado)):
                if [w["t"] for w in janela] == certo:
                    continue
                pont = re.search(r"[^\w]*$", janela[-1]["t"]).group(0)
                ini, fim = janela[0]["ini"], janela[-1]["fim"]
                passo = (fim - ini) / len(certo)
                for j, c in enumerate(certo):
                    out.append({"t": c + (pont if j == len(certo) - 1 else ""),
                                "ini": round(ini + j * passo, 3), "fim": round(ini + (j + 1) * passo, 3)})
                i += k
                n += 1
                break
        else:
            out.append(palavras[i])
            i += 1
    return out, n


def frases(palavras: list[dict], pausa_s: float = 0.8) -> list[dict]:
    """Junta palavras em frases: fecha em . ? ! ou em pausa maior que pausa_s."""
    out, atual = [], []
    for i, w in enumerate(palavras):
        atual.append(w)
        prox = palavras[i + 1] if i + 1 < len(palavras) else None
        if w["t"].rstrip().endswith((".", "?", "!")) or prox is None or prox["ini"] - w["fim"] > pausa_s:
            out.append({"ini": atual[0]["ini"], "fim": atual[-1]["fim"], "texto": " ".join(x["t"] for x in atual)})
            atual = []
    return out


def blocos(palavras: list[dict], max_caracteres: int = 42, max_linhas: int = 2, max_s: float = 7.0,
           pausa_s: float = 0.7) -> list[dict]:
    """Agrupa palavras em falas de legenda que respeitam linhas, caracteres e duração."""
    limite = max_caracteres * max_linhas
    out, atual = [], []

    def fecha():
        if atual:
            out.append({"ini": atual[0]["ini"], "fim": atual[-1]["fim"], "palavras": list(atual)})
            atual.clear()

    for w in palavras:
        if atual:
            texto = " ".join(x["t"] for x in atual + [w])
            if (len(texto) > limite or w["fim"] - atual[0]["ini"] > max_s or w["ini"] - atual[-1]["fim"] > pausa_s
                    or atual[-1]["t"].rstrip().endswith((".", "?", "!"))):
                fecha()
        atual.append(w)
    fecha()
    for b in out:
        b["linhas"] = quebra(" ".join(x["t"] for x in b["palavras"]), max_caracteres)
    for a, b in zip(out, out[1:]):  # sem sobreposição
        if a["fim"] > b["ini"] - 0.05:
            a["fim"] = max(a["ini"] + 0.1, b["ini"] - 0.05)
    return out


def quebra(texto: str, max_caracteres: int) -> list[str]:
    """Quebra em linhas equilibradas de até max_caracteres."""
    if len(texto) <= max_caracteres:
        return [texto]
    palavras = texto.split()
    melhor, linhas = None, []
    for i in range(1, len(palavras)):
        a, b = " ".join(palavras[:i]), " ".join(palavras[i:])
        if len(a) <= max_caracteres and len(b) <= max_caracteres:
            custo = abs(len(a) - len(b))
            if melhor is None or custo < melhor:
                melhor, linhas = custo, [a, b]
    return linhas or [texto[i:i + max_caracteres] for i in range(0, len(texto), max_caracteres)]


def tempo_srt(t: float) -> str:
    ms = int(round(max(t, 0) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def srt(blocos_: list[dict]) -> str:
    return "\n".join(f"{i}\n{tempo_srt(b['ini'])} --> {tempo_srt(b['fim'])}\n" + "\n".join(b["linhas"]) + "\n"
                     for i, b in enumerate(blocos_, 1))


def le_srt(texto: str) -> list[dict]:
    out = []
    for bloco in re.split(r"\n\s*\n", texto.strip().replace("\r", "")):
        ls = bloco.strip().split("\n")
        tl = next((i for i, x in enumerate(ls) if "-->" in x), None)
        if tl is None:
            continue
        a, b = (x.strip() for x in ls[tl].split("-->"))
        out.append({"ini": _seg(a), "fim": _seg(b.split()[0]), "linhas": ls[tl + 1:]})
    return out


def _seg(t: str) -> float:
    h, m, s = t.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def tempo_capitulo(t: float) -> str:
    t = int(t)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def le_capitulos(texto: str) -> list[tuple[float, str]]:
    out = []
    for linha in texto.splitlines():
        m = re.match(r"\s*(?:(\d+):)?(\d{1,2}):(\d{2})\s+[-–—]?\s*(.+)", linha)
        if m:
            h, mi, s, titulo = m.groups()
            out.append((int(h or 0) * 3600 + int(mi) * 60 + int(s), titulo.strip()))
    return out


# --- ASS (legenda queimada nos cortes verticais) ---
def _cor_ass(hex_rgb: str, alfa: int = 0) -> str:
    r, g, b = hex_rgb[1:3], hex_rgb[3:5], hex_rgb[5:7]
    return f"&H{alfa:02X}{b}{g}{r}".upper()


def ass(blocos_: list[dict], largura: int, altura: int, tamanho: int, margem_baixo: int,
        cor: str = "#FFFFFF", destaque: str = "#F2C94C", contorno: str = "#000000") -> str:
    """Legenda ASS sem caixa, com contorno, e a palavra falada em destaque (karaokê por palavra)."""
    cab = (
        "[Script Info]\nScriptType: v4.00+\nWrapStyle: 0\nScaledBorderAndShadow: yes\n"
        f"PlayResX: {largura}\nPlayResY: {altura}\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
        "MarginL, MarginR, MarginV, Encoding\n"
        f"Style: Padrao,Arial,{tamanho},{_cor_ass(cor)},{_cor_ass(cor)},{_cor_ass(contorno)},&H96000000,"
        f"-1,0,0,0,100,100,0,0,1,{max(2, tamanho // 14)},1,2,60,60,{margem_baixo},1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )

    def t(s: float) -> str:
        cs = int(round(max(s, 0) * 100))
        h, cs = divmod(cs, 360000)
        m, cs = divmod(cs, 6000)
        s_, cs = divmod(cs, 100)
        return f"{h}:{m:02d}:{s_:02d}.{cs:02d}"

    linhas = []
    for b in blocos_:
        ws = b["palavras"]
        for k, w in enumerate(ws):
            fim = ws[k + 1]["ini"] if k + 1 < len(ws) else b["fim"]
            partes = [(r"{\c" + _cor_ass(destaque) + "}" + x["t"].upper() + r"{\c" + _cor_ass(cor) + "}")
                      if j == k else x["t"].upper() for j, x in enumerate(ws)]
            linhas.append(f"Dialogue: 0,{t(w['ini'])},{t(max(fim, w['ini'] + 0.05))},Padrao,,0,0,0,,{' '.join(partes)}")
    return cab + "\n".join(linhas) + "\n"
