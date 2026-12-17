---
name: editar
description: Edita um conteúdo do kit-criador a partir dos brutos, seguindo a receita do formato do perfil. Inventário, transcrição local (whisper.cpp) com correção dos nomes do perfil, mapa das frases, plano de edição com os trechos e capítulos, render com pausas encurtadas e volume no padrão da plataforma, legenda, cortes verticais e controle de qualidade por números (criador qc) mais revisão visual dos quadros. Use quando a pessoa falar em editar, montar, cortar, renderizar ou finalizar um vídeo ou episódio; em fazer os cortes, Shorts, Reels ou a legenda; em refazer uma versão depois de revisão; ou em conferir a qualidade de uma edição.
---

# Editar

Leia antes: `../../docs/principios.md`, o perfil, a receita (`criador receitas mostrar <id>`, em especial
`[edicao]`, `[audio]`, `[legenda]` e `[etapas].editar`), `references/padroes_tecnicos.md` e o fim de
`<CRIADOR_HOME>/aprendizados.md` (correções que o criador já pediu).

Pré-requisito: nível 1 (`criador doctor` mostra ffmpeg OK). No nível 0, ofereça um roteiro de corte com os
tempos para a pessoa editar no app dela, a partir da transcrição que ela colar ou do que ela descrever.

Rode em segundo plano o que leva mais de 2 minutos (transcrição, render) e adiante a etapa seguinte.

## 1. Inventário
`criador inventario <projeto>/brutos`: duração, resolução, fps, áudio de cada arquivo, em ordem de nome.
Avise se algum arquivo não abre ou se a resolução/fps diverge da receita.

## 2. Transcrição
`criador transcrever <bruto> --saida <projeto>/edit` para cada bruto. Gera:
- `<nome>.palavras.json`: cada palavra com início e fim em segundos **do bruto**;
- `<nome>.frases.tsv`: frases (início, fim, texto) para ler o conteúdo;
- `<nome>.srt`: legenda bruta.

Os nomes de `[nomes]` do perfil já saem corrigidos. Achou outro nome errado? Proponha acrescentar no perfil
(é correção de dado: pode aplicar e avisar).

## 3. Mapa e plano
Leia as frases e localize: começo real (primeira frase do gancho ou da abertura, depois dos bastidores),
cada bloco da pauta (`plano/pauta.md`), erros e repetições (fica a última tentativa), despedida e conversa
depois dela (sai). Palmas duplas, quando usadas, marcam a troca de bloco.

Escreva `edit/plano.json` (formato em `references/plano.md`): os trechos na ordem final, o capítulo que
começa em cada um e, se a receita pedir, o gancho de abertura repetido antes da vinheta.
- Começo e fim de cada trecho em fronteira de frase. O reconhecimento de fala erra o tempo das primeiras
  palavras: confira com um quadro (`ffmpeg -ss <t> -i <bruto> -frames:v 1 q.jpg`) e olhe.
- O julgamento editorial é aqui. Em dúvida sobre cortar algo do conteúdo, pergunte ao criador.

## 4. Render
`criador render edit/plano.json final/<nome>_v1.mp4`. Ele:
- encurta pausas maiores que `pausa_longa_s` para `pausa_vira_s`, usando as palavras;
- ajusta resolução, fps e marcação de cor da receita;
- leva o volume ao alvo (`lufs_alvo`, pico `pico_max_dbtp`);
- grava ao lado `<nome>_v1.capitulos.txt` e `<nome>_v1.srt` já no tempo do vídeo final.

## 5. Cortes verticais (se a receita tiver `[derivados.shorts]`)
Escolha a quantidade da receita: a frase mais forte primeiro, assunto completo, sem depender do contexto.
Em tema sensível, só trechos com transcrição confiável.
`criador vertical <bruto> <ini> <fim> final/cortes/<n>.mp4 --palavras edit/<nome>.palavras.json --cx <0–1>`
- `--cx` é o centro horizontal do rosto de quem fala (fração da largura). Meça num quadro.
- A legenda sai queimada, fora dos 25% de baixo.

## 6. Qualidade
1. `criador qc final/<nome>_v1.mp4 --receita <id> --legenda final/<nome>_v1.srt --capitulos final/<nome>_v1.capitulos.txt`
   e `criador qc final/cortes/<n>.mp4 --receita shorts` em cada corte. Relatórios em `qc/`.
2. **Revisão visual:** extraia ~1 quadro por minuto do vídeo (`ffmpeg -i v.mp4 -vf fps=1/60,scale=480:-2 qc/q_%03d.jpg`)
   e 3 por corte, olhe e anote em `qc/<nome>.md` OK ou o problema com o tempo: enquadramento, presença
   (ninguém levantando ou de costas), cor da pele, foco, texto na tela, nada estranho.
   Se puder, faça isso com um subagente independente, para o julgamento não ficar ancorado no de quem editou.
3. Veredito = o pior entre o automático e o visual. FALHA volta para a etapa que causou (máximo 2 rodadas;
   depois, explique ao criador o que não fecha). ATENÇÃO segue com ressalva escrita.

## 7. Entrega
`final/LEIA-ME.md` para o criador: o que entrou e saiu, capítulos, cortes (com o porquê de cada um),
ressalvas do QC e o que revisar. Versões: `_v1`, `_v2`…; a anterior só é apagada com o ok dele.
Registre em `aprendizados.md` os atritos e as correções pedidas; mudança de regra vira proposta.
