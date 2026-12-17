---
name: publicar
description: Prepara e publica um conteúdo pronto do kit-criador. Monta o pacote de publicação a partir do perfil e da transcrição (título com gancho e palavras de busca, descrição com capítulos, tags, hashtags, ideia de capa, variações para teste A/B, textos dos cortes e de divulgação) e, no nível 2, envia pela API oficial do YouTube com trava de canal, simulação antes do envio e confirmação do criador. Depois agenda as revisões de desempenho (4, 7 e 28 dias) e transforma os números em aprendizados. Use quando a pessoa falar em publicar, subir, postar ou agendar um vídeo, episódio ou corte; em título, descrição, tags, hashtags, capa, thumbnail ou capítulos; ou em como os vídeos estão indo.
---

# Publicar

Leia antes: `../../docs/principios.md`, o perfil, a receita (`[etapas].publicar`),
`references/boas_praticas_youtube.md` e o fim de `<CRIADOR_HOME>/aprendizados.md`.
Se `boas_praticas_youtube.md` tiver mais de 6 meses, revalide na web os itens que mudam muito (limites,
políticas, API) e proponha a atualização ao repositório do kit.

## 1. Conferir a entrada
- O vídeo final, a legenda e os capítulos existem, e o último `criador qc` não tem FALHA.
- Nomes de `conteudo.pessoas` e de `[nomes]` escritos certo no título, na descrição e na legenda.
- Direitos: sem trecho de transmissão de TV, áudio de jogo ou música comercial. O sistema de direitos pega
  poucos segundos, e um corte com mais de 1 minuto que recebe reivindicação é bloqueado no mundo todo.

## 2. Pacote (`publicacao/pacote.md`, para o criador revisar)
Leia a transcrição ou o LEIA-ME para saber do que o vídeo fala **de verdade**: título e descrição genéricos
são o padrão dos vídeos com menos views.
- **Título:** o fato ou a promessa mais forte, com as palavras que alguém buscaria, nos primeiros ~55
  caracteres (máx. 100). Sem caixa alta gritada e sem prometer o que o vídeo não entrega: promessa
  quebrada derruba a retenção, e a retenção pesa mais que o clique.
- **3 variações de título + capa** para teste A/B: A pesquisável (palavras de busca no início); B e C
  intrigantes (pergunta, contraste, número concreto e verdadeiro). Mude o layout da capa, não só a cor.
- **Descrição:** 2 primeiras linhas com o gancho e as palavras-chave (aparecem antes do "mais"); resumo por
  bloco; créditos (`conteudo.pessoas`, `conteudo.assinatura`); `Capítulos:` com o arquivo de capítulos;
  uma pergunta para os comentários; 3–5 hashtags na última linha.
- **Tags:** 4–6, só grafias erradas e variações que o título e a descrição não cobrem (a plataforma diz que
  tags têm papel mínimo).
- **Capa:** escolha 3 quadros candidatos com rostos expressivos (extraia com ffmpeg e olhe); texto de 3–4
  palavras, contraste alto, legível em tamanho de celular; ninguém com o rosto coberto pelo texto.
- **Cortes:** título ≤ 60 caracteres com a frase mais forte; descrição curta com "vídeo completo no canal";
  2–3 hashtags; 1 por dia nos dias seguintes, no horário em que o público está online.
- **Divulgação:** uma mensagem de até 5 linhas para grupos e redes do criador (gancho, o capítulo mais forte
  com o minuto, o link). Quem envia é o criador.

## 3. Publicar
**Nível 0 ou 1** (sem API): o pacote vira um passo a passo para colar no app ou no Studio, campo por campo,
mais o checklist da §4.

**Nível 2** (API do YouTube; configuração em `references/configurar_youtube_api.md`):
1. Mostre o pacote e peça o ok **para este vídeo, nesta conversa**. Ok de vídeo anterior não vale.
2. Escreva `publicacao/video.json` (formato: `criador youtube video --ajuda`) com `"privacidade": "private"`
   ou `"publicar_em"`. Público direto só se o criador pedir.
3. `criador youtube canal`: confere se a conta autenticada é o `plataformas.youtube.canal` do perfil.
4. `criador youtube video publicacao/video.json` **sem** `--confirmar`: é a simulação. Mostre o que seria
   enviado.
5. Com o ok: `criador youtube video publicacao/video.json --confirmar` (em segundo plano; arquivos grandes
   levam de minutos a horas). O ID fica gravado no JSON e impede envio duplicado.
   Vídeo "public" sobe privado, recebe capa, legenda e playlist, e só vira público depois do processamento.
   Se algo falhar, fica privado: corrija e rode `criador youtube liberar publicacao/video.json --confirmar`.
6. Cortes: um JSON por corte, com `publicar_em` um por dia.

## 4. O que só se faz à mão (checklist para o criador, com links)
A API não faz, e automatizar o Studio pelo navegador viola os termos do YouTube:
- vídeo relacionado de cada corte apontando para o vídeo completo;
- tela final e cards;
- teste A/B de título e capa com as 3 variações;
- fixar o comentário com a pergunta; responder os comentários nas primeiras 48 h;
- recurso de podcast na playlist, se o formato for podcast.

## 5. Depois de publicar
- `publicacao/relatorio.md`: links, o que foi enviado, o que foi conferido, o que falhou, o checklist manual.
- Registre em `aprendizados.md` as hipóteses deste vídeo ("título com número deve puxar mais clique").
- Ofereça lembretes para as revisões: **4º dia** (a Analytics atrasa 2–3 dias, então é o primeiro retrato das
  48 h), **7º** e **28º dia**. Em cada uma: views, retenção nos primeiros 60 s, de onde veio o público,
  inscritos ganhos; compare com a mediana dos vídeos anteriores **do mesmo formato** e anote a época do ano
  (feriado, evento do nicho) antes de concluir.
- Vídeo abaixo da mediana aos 7 dias: proponha trocar **uma coisa só** (título ou capa) e medir de novo.
  Acima da mediana: não mexa.
- Hipótese confirmada em 2 vídeos ou mais vira proposta de regra no perfil (`propostas.md`).
