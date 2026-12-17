---
name: planejar
description: Planeja o próximo conteúdo de um criador a partir do perfil do kit-criador. Levanta ideias de pauta (assuntos em alta nas fontes e palavras-chave do perfil, o que os canais de referência publicaram, pedidos nos comentários), ajuda a escolher e monta a pauta ou o roteiro na estrutura da receita do formato, com gancho, blocos, tempo-alvo e o checklist de gravação. Use quando a pessoa falar em ideia de vídeo, pauta, roteiro, tema do próximo episódio, "sobre o que eu falo", calendário de conteúdo, gancho ou abertura, ou quando quiser preparar uma gravação.
---

# Planejar o próximo conteúdo

Leia antes: `../../docs/principios.md`, o perfil (`criador perfil mostrar`), a receita
(`criador receitas mostrar <conteudo.receita>`) e o fim de `<CRIADOR_HOME>/aprendizados.md`
(o que funcionou e o que não funcionou nos últimos vídeos).
Sem perfil: chame a skill `comecar`.

## 1. Ideias (pule se a pessoa já tem o assunto)
Junte 6 a 10 candidatas, cada uma com a origem e por que pode funcionar:
- **Em alta:** pesquise na web as `pautas.palavras_chave` e as `pautas.fontes` do perfil, dos últimos 7 dias.
- **Referências:** o que os `referencias.canais` publicaram recentemente e o que se destacou
  (views acima do normal do próprio canal, não números absolutos).
- **Público:** pedidos e perguntas nos comentários dos últimos vídeos, se houver acesso
  (nível 2: `criador youtube comentarios 14`).
- **Sempre-verde:** dúvidas permanentes do público do perfil, que rendem busca por meses.

Mostre numa tabela curta (ideia · origem · por que funciona · esforço) e recomende 1 a 3. A escolha é da pessoa.
Para tema sensível (política, saúde, dinheiro), sinalize o cuidado com fontes e com as regras da plataforma.

## 2. Pauta ou roteiro
Crie o projeto com `criador novo <nome-curto>` (se a CLI não existir, só escreva os arquivos numa pasta com o
mesmo nome) e escreva `plano/pauta.md` seguindo `[etapas].planejar` da receita. Sempre com:
- **Promessa** em 1 frase: o que a pessoa ganha assistindo.
- **Gancho:** a primeira frase dita, já com o assunto. Nada de "olá, pessoal" antes dele.
- **Blocos** na ordem, cada um com tempo-alvo e a frase de entrada. A soma bate com
  `conteudo.duracao_alvo_min`.
- **Fechamento:** a chamada (pergunta para os comentários, próximo vídeo).
- **Cortes previstos** (se houver derivado `shorts`): 1 a 3 momentos que devem render um corte vertical.
- **O que mudar desta vez:** até 5 itens tirados de `aprendizados.md` e do último relatório de qualidade
  (`projetos/*/qc/`), cada um com o número que o motivou.

Para `nivel = "iniciante"`, prefira tópicos a texto corrido: lido em voz alta, texto corrido soa artificial.

## 3. Checklist de gravação
No fim da pauta, acrescente o checklist da receita (`[etapas].gravar`) adaptado ao `[equipamento]` do perfil,
mais o teste curto medido da skill `gravar`. A pauta precisa abrir bem no celular.

## 4. Registro
Anote em `aprendizados.md` a hipótese deste conteúdo ("o gancho com número deve segurar mais nos primeiros
30 s"), para a skill `publicar` conferir nos números depois.
