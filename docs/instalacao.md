# Instalação da CLI (nível 1 e 2)

O nível 0 não precisa de nada além do Claude Code. Para medir, editar e publicar:

## 1. Python 3.11 ou mais novo
- **Windows:** `winget install Python.Python.3.12`
- **macOS:** `brew install python@3.12`
- **Linux:** o gerenciador de pacotes da sua distribuição.

## 2. ffmpeg
- **Windows:** `winget install Gyan.FFmpeg`
- **macOS:** `brew install ffmpeg`
- **Linux (Debian/Ubuntu):** `sudo apt install ffmpeg`

Se o ffmpeg não estiver no PATH, aponte para ele: variável `CRIADOR_FFMPEG` com o caminho do executável.

A legenda queimada dos cortes verticais precisa de um ffmpeg com **libass**. Os builds completos do Windows
(Gyan) e da maioria das distribuições Linux trazem; a fórmula padrão do Homebrew pode vir sem. O
`criador doctor` avisa. Sem libass, o corte sai sem legenda (com aviso) em vez de falhar.

## 3. A CLI do kit
Com [uv](https://docs.astral.sh/uv/) (recomendado; isola as dependências):
```
uv tool install "kit-criador @ git+https://github.com/AndrezaAlencar/kit-criador"
```
Para o nível 2, com as bibliotecas do YouTube:
```
uv tool install "kit-criador[youtube] @ git+https://github.com/AndrezaAlencar/kit-criador"
```
Sem uv: `python -m pip install --user "kit-criador[youtube] @ git+https://github.com/AndrezaAlencar/kit-criador"`.

## 4. Transcrição local (opcional, recomendada)
1. Instale o [whisper.cpp](https://github.com/ggml-org/whisper.cpp) (há builds prontos nas releases; com placa de
   vídeo, a versão Vulkan, CUDA ou Metal é bem mais rápida).
2. Baixe um modelo `ggml-*.bin` (para português: `ggml-large-v3-turbo.bin`; em máquina modesta, `ggml-medium.bin`).
3. Defina as variáveis:
   - `CRIADOR_WHISPER`: caminho do `whisper-cli`;
   - `CRIADOR_WHISPER_MODELO`: caminho do modelo.

## 5. Conferir
```
criador doctor
```

## Variáveis de ambiente
| Variável | Para quê | Padrão |
|---|---|---|
| `CRIADOR_HOME` | pasta de dados (perfil, projetos, aprendizados) | `~/Criador` |
| `CRIADOR_CREDENCIAIS` | pasta das credenciais | `%APPDATA%\kit-criador\credenciais` (Windows), `~/Library/Application Support/kit-criador/credenciais` (macOS), `~/.config/kit-criador/credenciais` (Linux) |
| `CRIADOR_FFMPEG` | caminho do ffmpeg | o do PATH |
| `CRIADOR_WHISPER` | caminho do whisper-cli | o do PATH |
| `CRIADOR_WHISPER_MODELO` | modelo do whisper | — |

Se a sua pasta de usuário é sincronizada (OneDrive, iCloud, Dropbox), confira que a pasta de credenciais não
está dentro dela; se estiver, defina `CRIADOR_CREDENCIAIS` para um lugar fora.
