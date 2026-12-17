# Como contribuir

## Uma receita de formato nova
1. Copie `kit_criador/receitas/video_falado.toml` para `kit_criador/receitas/<id>.toml`.
2. Ajuste `id` (igual ao nome do arquivo), `nome`, `descricao`, `para_quem`, os limites e as `[etapas]`.
3. Todo limite novo precisa de um porquê no comentário ou em `skills/*/references/`. Número sem motivo não entra.
4. Teste com um vídeo de verdade: `criador qc <video> --receita <id>`.
5. Rode `python scripts/confere_plugin.py` e `python -m pytest`.

Antes de abrir o PR, você pode testar a receita como pessoal: salve em `<CRIADOR_HOME>/receitas/<id>.toml`.

## Mudar uma skill
- Skills são instruções para o Claude: escreva no imperativo, curto, com o porquê das regras que não são óbvias.
- O frontmatter `description` decide quando a skill é usada: diga o que ela faz e as frases que a pessoa usaria.
- Nada específico de um criador (nomes, canais, marcas) entra no kit: isso é do perfil.
- Regras de segurança (`docs/principios.md` §4 e §5) não se afrouxam em PR.

## Mudar a CLI
- Sem dependências novas nos níveis 0 e 1 (só a biblioteca padrão e o ffmpeg).
- Toda função de medição ganha teste em `tests/` com mídia gerada pelo próprio ffmpeg (nada de arquivos de vídeo
  no repositório).
- Ações que publicam algo continuam simulando sem `--confirmar`.

## Checagens do CI
- gitleaks no histórico inteiro;
- ruff e pytest em Windows, macOS e Linux;
- `scripts/confere_plugin.py`: manifestos, frontmatter, links relativos das skills e receitas.
