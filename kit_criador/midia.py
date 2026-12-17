"""Acesso ao ffmpeg/ffprobe. Procura em CRIADOR_FFMPEG (caminho do ffmpeg) e depois no PATH."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path


class FaltaFerramenta(RuntimeError):
    pass


@lru_cache(maxsize=None)
def ffmpeg() -> str:
    cand = os.environ.get("CRIADOR_FFMPEG") or shutil.which("ffmpeg")
    if not cand or not Path(cand).exists():
        raise FaltaFerramenta("ffmpeg não encontrado. Instale (docs/instalacao.md) ou defina CRIADOR_FFMPEG.")
    return cand


@lru_cache(maxsize=None)
def ffprobe() -> str:
    irmao = Path(ffmpeg()).with_name("ffprobe" + Path(ffmpeg()).suffix)
    cand = str(irmao) if irmao.exists() else shutil.which("ffprobe")
    if not cand:
        raise FaltaFerramenta("ffprobe não encontrado (vem junto com o ffmpeg).")
    return cand


@lru_cache(maxsize=None)
def versao_ffmpeg() -> tuple[int, int]:
    out = subprocess.run([ffmpeg(), "-version"], capture_output=True, text=True).stdout
    m = re.search(r"ffmpeg version n?(\d+)\.(\d+)", out)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


@lru_cache(maxsize=None)
def tem_filtro(nome: str) -> bool:
    """Se o ffmpeg instalado tem um filtro (ex.: 'ass' só existe quando ele foi compilado com libass)."""
    out = subprocess.run([ffmpeg(), "-hide_banner", "-filters"], capture_output=True, text=True,
                         encoding="utf-8", errors="replace").stdout
    return any(len(c := linha.split()) >= 2 and c[1] == nome for linha in out.splitlines())


def roda(args: list[str], cwd: str | Path | None = None) -> subprocess.CompletedProcess:
    """Roda o ffmpeg e devolve o processo (stderr em texto). Levanta erro com o fim do log se falhar."""
    p = subprocess.run([ffmpeg(), "-hide_banner", "-nostdin", *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=cwd)
    if p.returncode != 0:
        raise RuntimeError("ffmpeg falhou:\n" + "\n".join(p.stderr.strip().splitlines()[-15:]))
    return p


def probe(arquivo: str | Path) -> dict:
    p = subprocess.run([ffprobe(), "-v", "error", "-show_format", "-show_streams", "-of", "json", str(arquivo)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"não abre: {arquivo}: {p.stderr.strip()[-300:]}")
    return json.loads(p.stdout)


def resumo(arquivo: str | Path) -> dict:
    """Duração, vídeo e áudio de um arquivo, no formato que o QC e o inventário usam."""
    d = probe(arquivo)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    out = {"arquivo": str(arquivo), "duracao_s": float(d["format"].get("duration", 0)),
           "tamanho_mb": round(int(d["format"].get("size", 0)) / 1e6, 1)}
    if v:
        num, _, den = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1").partition("/")
        fps = float(num) / float(den or 1) if float(den or 1) else 0.0
        out["video"] = {"codec": v.get("codec_name"), "largura": v.get("width"), "altura": v.get("height"),
                        "fps": round(fps, 3), "duracao_s": float(v.get("duration") or out["duracao_s"]),
                        "cor": [v.get("color_space"), v.get("color_primaries"), v.get("color_transfer")],
                        "pix_fmt": v.get("pix_fmt"),
                        "rotacao": _rotacao(v)}
    if a:
        out["audio"] = {"codec": a.get("codec_name"), "taxa": int(a.get("sample_rate") or 0),
                        "canais": a.get("channels"), "duracao_s": float(a.get("duration") or out["duracao_s"])}
    return out


def _rotacao(v: dict) -> int:
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            return int(sd["rotation"])
    return int((v.get("tags") or {}).get("rotate", 0))
