import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
TEM_FFMPEG = shutil.which("ffmpeg") is not None
precisa_ffmpeg = pytest.mark.skipif(not TEM_FFMPEG, reason="ffmpeg não instalado")


@pytest.fixture(autouse=True)
def home_isolado(tmp_path, monkeypatch):
    """Cada teste usa uma CRIADOR_HOME e uma pasta de credenciais vazias (nunca as do usuário)."""
    monkeypatch.setenv("CRIADOR_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("CRIADOR_CREDENCIAIS", str(tmp_path / "cred"))
    return tmp_path / "home"


def gera_video(destino: Path, dur: float = 12, w: int = 640, h: int = 360, fps: int = 30,
               silencio: tuple[float, float] | None = (3, 6), volume: float = 0.3) -> Path:
    """Vídeo de teste: barras coloridas + tom de 440 Hz, com um trecho em silêncio."""
    vol = f"{volume}*(1-between(t,{silencio[0]},{silencio[1]}))" if silencio else str(volume)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                    "-f", "lavfi", "-i", f"testsrc2=size={w}x{h}:rate={fps}:duration={dur}",
                    "-f", "lavfi", "-i", f"sine=frequency=440:sample_rate=48000:duration={dur}",
                    "-af", f"volume='{vol}':eval=frame,aformat=channel_layouts=stereo",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(destino)], check=True)
    return destino


PALAVRAS = [
    {"t": "Olá,", "ini": 0.5, "fim": 1.0},
    {"t": "tudo", "ini": 1.2, "fim": 1.6},
    {"t": "bem?", "ini": 1.7, "fim": 2.8},
    {"t": "Hoje", "ini": 6.2, "fim": 6.6},
    {"t": "a", "ini": 6.7, "fim": 6.8},
    {"t": "Ana", "ini": 6.9, "fim": 7.2},
    {"t": "Sousa", "ini": 7.3, "fim": 7.9},
    {"t": "explica", "ini": 8.0, "fim": 8.6},
    {"t": "tudo.", "ini": 8.7, "fim": 11.5},
]


def receita_pequena(base: dict, w=640, h=360) -> dict:
    r = {k: (dict(v) if isinstance(v, dict) else v) for k, v in base.items()}
    r["formato"] = {**r["formato"], "largura": w, "altura": h, "duracao_min_s": 1}
    return r
