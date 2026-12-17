"""Transcrição local com whisper.cpp (nada sai da máquina).

Procura o executável em CRIADOR_WHISPER ou 'whisper-cli' no PATH, e o modelo em CRIADOR_WHISPER_MODELO
(arquivo ggml-*.bin; recomendado: ggml-large-v3-turbo ou ggml-medium para português).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import legenda, midia


def whisper() -> str | None:
    cand = os.environ.get("CRIADOR_WHISPER") or shutil.which("whisper-cli")
    return cand if cand and Path(cand).exists() else None


def modelo() -> str | None:
    m = os.environ.get("CRIADOR_WHISPER_MODELO")
    return m if m and Path(m).exists() else None


def palavras_whisper(json_path: Path) -> list[dict]:
    """Lê a saída JSON do whisper-cli rodado com --max-len 1 --split-on-word (um segmento por palavra)."""
    d = json.loads(json_path.read_text(encoding="utf-8"))
    out = []
    for seg in d.get("transcription", []):
        t = seg.get("text", "").strip()
        if not t or (t.startswith("[_") and t.endswith("]")):
            continue
        out.append({"t": t, "ini": seg["offsets"]["from"] / 1000, "fim": seg["offsets"]["to"] / 1000})
    return out


def transcreve(video: Path, saida: Path, idioma: str = "pt", correcoes: dict[str, str] | None = None,
               receita: dict | None = None, modelo_path: str | None = None) -> dict:
    exe, mod = whisper(), modelo_path or modelo()
    if not exe:
        raise midia.FaltaFerramenta("whisper-cli não encontrado. Veja docs/instalacao.md ou defina CRIADOR_WHISPER.")
    if not mod:
        raise midia.FaltaFerramenta("modelo do whisper não encontrado. Defina CRIADOR_WHISPER_MODELO ou use --modelo.")
    saida.mkdir(parents=True, exist_ok=True)
    nome = video.stem
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        midia.roda(["-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(wav)])
        base = Path(tmp) / "saida"
        p = subprocess.run([exe, "-m", mod, "-f", str(wav), "-l", idioma, "--max-len", "1", "--split-on-word",
                            "--output-json", "--output-file", str(base)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode != 0 or not base.with_suffix(".json").exists():
            raise RuntimeError("whisper falhou:\n" + "\n".join(p.stderr.strip().splitlines()[-10:]))
        palavras = palavras_whisper(base.with_suffix(".json"))

    trocas = 0
    if correcoes:
        palavras, trocas = legenda.corrige(palavras, correcoes)
    lg = (receita or {}).get("legenda", {})
    arq_pal = saida / f"{nome}.palavras.json"
    cab = json.dumps({"fonte": str(video), "idioma": idioma}, ensure_ascii=False)[:-1]
    linhas = ",\n".join(json.dumps(w, ensure_ascii=False) for w in palavras)   # uma palavra por linha
    arq_pal.write_text(f'{cab}, "palavras": [\n{linhas}\n]}}\n', encoding="utf-8")
    fr = legenda.frases(palavras)
    arq_fr = saida / f"{nome}.frases.tsv"
    arq_fr.write_text("ini_s\tfim_s\ttexto\n" + "".join(f"{f['ini']:.2f}\t{f['fim']:.2f}\t{f['texto']}\n" for f in fr),
                      encoding="utf-8")
    arq_srt = saida / f"{nome}.srt"
    bl = legenda.blocos(palavras, lg.get("max_caracteres", 42), lg.get("max_linhas", 2), lg.get("fala_max_s", 7))
    arq_srt.write_text(legenda.srt(bl), encoding="utf-8")
    return {"palavras": str(arq_pal), "frases": str(arq_fr), "legenda": str(arq_srt),
            "n_palavras": len(palavras), "n_frases": len(fr), "nomes_corrigidos": trocas}
