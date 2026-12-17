# Boas práticas do YouTube (pesquisa de 2026-12)

[OF] = fonte oficial do YouTube/Google. [HEU] = heurística de terceiros ou observação prática.
**Revalide se tiver mais de 6 meses.** O YouTube muda regras com frequência; os links estão aqui para isso.

## 1. Recomendação
- [OF] O sistema usa o comportamento de quem assiste: tempo assistido, curtidas e descurtidas, inscrições,
  pesquisas de satisfação. Cada vídeo é avaliado sozinho: testar formatos não "confunde o algoritmo".
  Canal novo precisa de massa crítica de conteúdo. https://support.google.com/youtube/answer/16559651
- [OF] Shorts não penalizam vídeos longos.
- [OF] Desde 2026-08, a visualização pública conta a partir do primeiro quadro em todos os formatos; receita e
  YPP continuam usando visualizações engajadas. Cuidado ao comparar vídeos de antes e depois.
- Regra prática: otimize para tempo assistido com satisfação, não para clique; mantenha o formato estável
  para quem volta saber o que esperar.

## 2. Metadados
- **Título** [OF]: máx. 100 caracteres. [HEU] Gancho e palavras de busca nos primeiros ~55 (o celular corta).
- **Descrição** [OF]: máx. 5.000 caracteres. [HEU] As 2 primeiras linhas (~150 caracteres) aparecem antes do "mais".
- **Capítulos** [OF]: o primeiro em 00:00; mínimo 3; cada um ≥ 10 s; em ordem. https://support.google.com/youtube/answer/9884579
- **Tags** [OF]: "papel mínimo"; servem para erros de grafia comuns. Limite de 500 caracteres. https://support.google.com/youtube/answer/146402
- **Hashtags** [OF]: até 3 aparecem acima do título; com mais de 60, todas são ignoradas. https://support.google.com/youtube/answer/6390658
- **Legenda:** envie o SRT revisado. A automática erra nomes próprios; a certa ajuda acessibilidade e tradução.
- **Categoria** [HEU]: escolha uma e mantenha.

## 3. Capa (thumbnail)
- [OF] 16:9, recomendado 1280x720 ou mais, mín. 640 px de largura; JPG/PNG. Exige canal verificado.
  Shorts: 9:16. Playlist de podcast: 1:1.
- [OF] Testar e comparar: até 3 títulos/capas, no Studio (desktop); vence quem tiver mais tempo de exibição.
  Não funciona em Shorts nem em vídeo privado. https://support.google.com/youtube/answer/13861714
- [HEU] Rostos com expressão, 3–4 palavras grandes, contraste alto, legível em tamanho de celular, nos modos
  claro e escuro.

## 4. Shorts
- [OF] Até 3 minutos. **Short com mais de 1 minuto e qualquer reivindicação de direitos autorais é bloqueado no
  mundo todo.** Sem trecho de TV, áudio de jogo ou música comercial.
- [OF] **Vídeo relacionado**: liga o Short ao vídeo completo (link clicável). Só no Studio. Links na descrição
  do Short não são clicáveis. https://support.google.com/youtube/answer/14075157
- [HEU] Gancho no 1º–2º segundo; 20–45 s; legenda queimada; final que emenda no começo; 1 por dia.
  Métrica principal: "escolheram assistir" (vs. deslizaram).

## 5. Podcast no YouTube
- [OF] Podcast = playlist com o recurso de podcast ativado; só episódios completos nela; do mais novo para o
  mais antigo; capa 1:1. https://support.google.com/youtube/answer/12751636

## 6. Horário e constância
- [OF] Constância sustentável é o que importa; não existe horário oficial ideal. https://support.google.com/youtube/answer/13616979
- [OF] Studio > Análises > Público > "Quando seus espectadores estão no YouTube". [HEU] Publique 1–2 h antes do pico.

## 7. Depois de publicar
- [OF] Tela final (últimos 5–20 s) e cards: só pelo Studio.
- [HEU] Comentário fixado com uma pergunta; responder comentários nas primeiras horas; compartilhar só com quem
  vai assistir de verdade (tráfego que entra e sai logo derruba a retenção).
- [OF] Nunca comprar ou recompensar views, curtidas ou inscritos.

## 8. Políticas (conferir em todo envio)
- Feito para crianças: declarar corretamente.
- Conteúdo sintético: declarar só mídia realista gerada por IA. https://support.google.com/youtube/answer/14328491
- Inserção paga: marcar se houver patrocínio ou permuta.
- Direitos autorais: "fair use" é dos EUA; a exceção brasileira é mais estreita.
- Política e eleições: comentário e crítica são permitidos; desinformação sobre votação e conteúdo manipulado,
  não. https://support.google.com/youtube/answer/10835034
- Monetização (YPP): requisitos mudam; confira a página oficial antes de prometer qualquer meta. https://support.google.com/youtube/answer/72851

## 9. API
- Cota: 10.000 unidades/dia para o resto (update 50, thumbnails.set 50, captions.insert 400,
  playlistItems.insert 50); envios de vídeo têm cota própria. https://developers.google.com/youtube/v3/determine_quota_cost
- `publishAt` só agenda vídeo privado que nunca foi público.
- Só no Studio: vídeo relacionado do Short, tela final, cards, testar e comparar, fixar comentário, Posts.
- Automatizar o Studio pelo navegador viola os termos ("meios automatizados"). Não fazer.

## 10. Métricas (canal pequeno, limites [HEU])
- A YouTube Analytics API tem dados só até 2–3 dias antes do dia da consulta: a revisão "de 48 h" roda no 4º dia.
- 4º dia: retenção nos primeiros 30–60 s, fontes de tráfego; Shorts: "escolheram assistir" (≥ 60% ok, ≥ 75% forte).
- 7 dias: duração média e % assistido; onde a retenção cai, por capítulo; inscritos por 1.000 views.
- 28 dias: compare com a mediana dos 5 vídeos anteriores do mesmo formato; termos de busca; horário do público.
