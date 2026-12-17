# kit-criador

Um kit para quem cria conteúdo (ou está começando) planejar, gravar, editar e publicar com o Claude Code,
com qualidade medida em números e nenhuma ação pública sem a sua confirmação.

Você diz **que tipo de conteúdo faz**: podcast em vídeo, vlog, tutorial, aula, vídeos curtos. O kit monta o
seu **perfil** e escolhe uma **receita de formato**. A partir daí, cada skill se adapta a você: o roteiro segue a
estrutura do formato, o teste de gravação mede o seu equipamento e a edição corta e nivela no padrão da
plataforma.

> Nasceu de um podcast real, produzido semana a semana com este fluxo. Tudo que era específico dele saiu;
> ficou o método e os limites técnicos que funcionaram.

## Resultado

O episódio mais recente do **Podcast Rotativo**, gravado com celular numa garagem e levado do bruto ao YouTube
com este fluxo (pauta, teste de captação medido, edição com capítulos e cortes, controle de qualidade e
publicação):

▶️ [Fortaleza sem CEO e sem técnico: o teto travou o Vojvoda? | Podcast Rotativo #15](https://youtu.be/ojSOurKRQ-c)

## Como funciona

```
comecar ──► perfil.toml + receita ──► planejar ──► gravar ──► editar ──► publicar
                                         │            │           │           │
                                     pauta/roteiro  teste medido  render+QC   pacote / API
                                                                                  │
                                           aprendizados.md ◄── revisões de 4, 7 e 28 dias
```

| Skill | O que faz |
|---|---|
| `comecar` | Entrevista você, escolhe a receita e grava o perfil. Confere a instalação. |
| `planejar` | Ideias de pauta (em alta, referências, comentários) e a pauta ou o roteiro no formato da receita. |
| `gravar` | Ajusta câmera, luz e microfone ao seu equipamento e mede um teste de 20 s antes de gravar. |
| `editar` | Transcrição local, plano de edição, render com pausas encurtadas e volume certo, cortes verticais e QC. |
| `publicar` | Título, descrição, capítulos, capa e variações A/B; publica pela API oficial com trava de canal. |

## Níveis: comece sem instalar nada
| Nível | Precisa de | Você ganha |
|---|---|---|
| **0** | só o Claude Code | ideias, roteiro, checklist de gravação, pacote de publicação para colar |
| **1** | Python 3.11+ e ffmpeg (whisper.cpp opcional) | medição de qualidade, edição automática, cortes, transcrição local |
| **2** | API do YouTube configurada por você | publicação, agendamento, leitura de comentários |

`criador doctor` diz em que nível você está.

## Instalação
1. **Skills** (no Claude Code):
   ```
   /plugin marketplace add AndrezaAlencar/kit-criador
   /plugin install kit-criador@kit-criador
   ```
2. **CLI** (nível 1 em diante): veja [docs/instalacao.md](docs/instalacao.md).
3. Peça ao Claude: *"quero começar meu canal"*. A skill `comecar` cuida do resto.

## Onde ficam as coisas
| O quê | Onde | Vai para o Git? |
|---|---|---|
| Skills, receitas, CLI | este repositório | sim |
| Seu perfil, projetos, aprendizados, receitas ajustadas | `CRIADOR_HOME` (padrão `~/Criador`) | não |
| Credenciais (OAuth do YouTube) | pasta de credenciais do sistema (`criador doctor`) | **nunca** |

As skills nunca se editam: ajustes pessoais vão para o seu perfil ou para `CRIADOR_HOME/receitas/`, e melhorias
para todo mundo vêm por pull request.

## CLI
```
criador doctor                          # instalação e nível
criador perfil validar                  # confere o perfil
criador receitas [mostrar <id>]         # formatos disponíveis
criador novo <nome>                     # pasta do projeto
criador inventario <pasta>              # duração, resolução e áudio dos brutos
criador transcrever <video>             # whisper.cpp local + correção dos nomes do perfil
criador qc <video> [--bruto]            # qualidade por números: OK, ATENÇÃO, FALHA
criador render edit/plano.json final/v1.mp4
criador vertical <video> <ini> <fim> <saida> --palavras <json> --cx 0.4
criador youtube video publicacao/video.json [--confirmar]
```

## Receitas incluídas
- `podcast_video`: conversa de 2 a 4 pessoas, episódio longo com capítulos e cortes;
- `video_falado`: uma pessoa para a câmera (vlog, tutorial, aula, review);
- `shorts`: vertical de até 60 s com legenda queimada.

Quer outro formato? Veja [CONTRIBUTING.md](CONTRIBUTING.md): uma receita nova é um arquivo TOML.

## Segurança
Veja [SECURITY.md](SECURITY.md). Em resumo: nenhum segredo no repositório, cada criador usa o próprio app OAuth,
trava de canal, simulação antes de qualquer envio e só APIs oficiais.

## Próximos passos do kit
- skill `analisar`: comparação com os canais de referência e retenção minuto a minuto;
- skill `produtor`: um comando só, do bruto ao pacote de publicação;
- métricas pela YouTube Analytics API (`criador youtube metricas`);
- receitas novas: entrevista remota, aula com tela, live recortada.

## Licença
MIT.
