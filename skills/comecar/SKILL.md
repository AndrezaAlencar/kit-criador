---
name: comecar
description: Primeiro passo do kit-criador. Entrevista o criador de conteúdo (tema, público, formato, frequência, quem aparece, plataformas, equipamento, referências, experiência), escolhe a receita de formato e grava o perfil.toml que todas as outras skills do kit usam. Também confere a instalação e diz em que nível a pessoa está (0 só Claude, 1 com ffmpeg, 2 com a API do YouTube). Use quando a pessoa disser que quer começar um canal, um podcast, vídeos ou conteúdo; que é iniciante; que quer configurar, instalar ou montar o kit; que quer definir ou mudar o tipo de conteúdo, o nicho, o público ou o formato; ou quando outra skill do kit não achar o perfil.
---

# Começar: o perfil do criador

Esta skill cria (ou revisa) `<CRIADOR_HOME>/perfil.toml`. Todas as outras skills do kit leem esse perfil
e a receita do formato escolhido. Sem ele, elas não sabem o que adaptar.

Antes de tudo, leia `../../docs/principios.md`.

## 1. Já existe perfil?
Rode `criador perfil mostrar`.
- Se mostrar um perfil: pergunte se a pessoa quer **revisar** uma parte (vá direto à rodada certa da §3) ou
  **começar outro projeto** (use outra pasta: `CRIADOR_HOME` diferente).
- Se o comando `criador` não existir: vá para a §2.
- Se disser que não há perfil: siga para a §3.

## 2. Instalação (só o que o nível da pessoa precisa)
Explique os três níveis em linguagem simples e deixe a pessoa escolher até onde ir agora:
- **Nível 0, só o Claude:** ideias, roteiro, checklist de gravação e textos de publicação para colar.
  Não precisa instalar nada.
- **Nível 1, com Python e ffmpeg:** mede o som e a imagem, edita e faz os cortes.
- **Nível 2, com a API do YouTube:** publica, agenda e lê as métricas sozinho.

Para o nível 1 em diante, guie a instalação (`../../docs/instalacao.md`) e confirme com `criador doctor`.
Sem a CLI, siga mesmo assim: escreva o perfil à mão a partir de `../../exemplos/perfil_iniciante.toml` e
confira os campos você mesmo.

## 3. Entrevista
No máximo 3 perguntas por mensagem. Para quem é iniciante, ofereça exemplos e um padrão ("se não souber,
eu sugiro X"). Não pergunte o que já dá para deduzir de respostas anteriores.

1. **Projeto e tema:** nome do canal ou projeto; sobre o que é; para quem é (idade, interesse, momento de vida).
2. **Formato:** como a pessoa imagina o vídeo. Mostre as receitas com `criador receitas` em uma linha cada
   (nome + para quem é) e recomende uma. Pergunte duração e frequência que ela **consegue manter** —
   constância sustentável vale mais que volume.
3. **Quem aparece:** nomes exatos e função (como devem sair na tela) e nomes que o reconhecimento de fala
   costuma errar (pessoas, lugares, marcas do nicho) → seção `[nomes]`.
4. **Onde publica:** plataformas; para o YouTube, o @ do canal (vira a trava de segurança da publicação) e a
   categoria.
5. **Equipamento:** câmera (celular, webcam, câmera), áudio (embutido, lapela, USB, interface), luz e quanto
   quer editar (automática, assistida, manual).
6. **Referências e pautas:** 2 a 5 canais que admira ou com quem disputa atenção; palavras que o público
   busca; sites ou perfis de onde costumam sair as ideias.
7. **Experiência:** já publicou antes? Isso define `nivel` (iniciante, intermediario, avancado).

Se nenhuma receita servir, escolha a mais próxima, anote em `propostas.md` o que mudaria e ofereça criar uma
receita pessoal em `<CRIADOR_HOME>/receitas/<id>.toml` (só as chaves diferentes; o resto vem da base).

## 4. Gravar e conferir
1. Escreva `<CRIADOR_HOME>/perfil.toml` no formato de `../../exemplos/perfil_iniciante.toml`.
   O caminho de `CRIADOR_HOME` aparece no `criador doctor`.
2. Rode `criador perfil validar`. Corrija os erros; leia os avisos para a pessoa e deixe ela decidir.
3. Crie `aprendizados.md` e `propostas.md` vazios (com um título) na mesma pasta, se não existirem.
4. Mostre um resumo em 5 a 8 linhas: formato, frequência, plataforma, nível de instalação e o que cada
   skill vai fazer por ela.

## 5. Próximo passo
Termine com um caminho concreto, de acordo com o nível:
- sugira planejar o primeiro vídeo com a skill `planejar`;
- se o nível for 2 e a API ainda não estiver configurada, ofereça o guia de `../publicar/references/configurar_youtube_api.md`.
