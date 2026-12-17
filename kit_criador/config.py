"""Onde cada coisa mora: código (este pacote), dados do criador (CRIADOR_HOME) e credenciais (pasta de config).

- Dados do criador: perfil.toml, projetos/, aprendizados.md, propostas.md e receitas/ (ajustes pessoais).
  Padrão: ~/Criador. Mude com a variável CRIADOR_HOME.
- Credenciais: client_secret.json e token.json das plataformas. Ficam fora da pasta de dados para não irem
  junto quando ela for sincronizada ou compartilhada. Mude com CRIADOR_CREDENCIAIS.
"""
from __future__ import annotations

import os
import sys
import tomllib
from importlib import resources
from pathlib import Path


def home() -> Path:
    return Path(os.environ.get("CRIADOR_HOME") or Path.home() / "Criador").expanduser()


def credenciais_dir() -> Path:
    if os.environ.get("CRIADOR_CREDENCIAIS"):
        return Path(os.environ["CRIADOR_CREDENCIAIS"]).expanduser()
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "kit-criador" / "credenciais"


def perfil_path() -> Path:
    return home() / "perfil.toml"


def carrega_toml(p: Path) -> dict:
    with open(p, "rb") as f:
        return tomllib.load(f)


def carrega_perfil(p: Path | None = None) -> dict:
    p = p or perfil_path()
    if not p.exists():
        raise FileNotFoundError(f"Perfil não encontrado em {p}. Rode a skill 'comecar' para criar.")
    return carrega_toml(p)


def mescla(base: dict, ajuste: dict) -> dict:
    """Mescla profunda: o ajuste do criador sobrescreve só as chaves que ele definiu."""
    out = dict(base)
    for k, v in ajuste.items():
        out[k] = mescla(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def receitas_disponiveis() -> list[str]:
    ids = {p.name[:-5] for p in resources.files("kit_criador.receitas").iterdir() if p.name.endswith(".toml")}
    pessoal = home() / "receitas"
    if pessoal.is_dir():
        ids |= {p.stem for p in pessoal.glob("*.toml")}
    return sorted(ids)


def carrega_receita(rid: str) -> dict:
    """Receita do kit + ajustes pessoais em <CRIADOR_HOME>/receitas/<id>.toml (se existir).
    Uma receita só pessoal (sem equivalente no kit) também vale."""
    base: dict = {}
    arq = resources.files("kit_criador.receitas") / f"{rid}.toml"
    if arq.is_file():
        base = tomllib.loads(arq.read_text(encoding="utf-8"))
    pessoal = home() / "receitas" / f"{rid}.toml"
    if pessoal.exists():
        base = mescla(base, carrega_toml(pessoal))
    if not base:
        raise KeyError(f"Receita '{rid}' não existe. Disponíveis: {', '.join(receitas_disponiveis())}")
    return base
