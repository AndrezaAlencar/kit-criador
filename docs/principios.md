# Princípios do kit (valem para todas as skills)

Toda skill do kit lê este arquivo antes de agir. Ele resume o que fez o fluxo funcionar num podcast real,
episódio após episódio.

## 1. O perfil manda
- O perfil (`<CRIADOR_HOME>/perfil.toml`) e a receita do formato (`criador receitas mostrar <id>`) são decisões
  do criador. Siga-os mesmo que pareçam discutíveis.
- Se achar que algo neles está errado, escreva uma proposta (seção 3). Mudar por conta própria, não.
- Sem perfil, não há o que adaptar: chame a skill `comecar` antes.

## 2. Julgamento por números
- "Ficou bom" não basta. Bruto, teste de gravação e vídeo final passam pelo `criador qc`, e o veredito sai
  das medidas: **OK**, **ATENÇÃO** (segue, com ressalva escrita) ou **FALHA** (volta para a etapa).
- O que o script não mede (enquadramento, expressão, texto na tela) se confere olhando quadros extraídos do
  vídeo, item por item, com o tempo de cada problema.
- Sem ffmpeg instalado (nível 0), diga que a medição não foi feita. Nunca invente número.

## 3. Melhoria contínua com aceite
- Ao fim de cada uso, registre em `<CRIADOR_HOME>/aprendizados.md` o que aconteceu: o que falhou, o que o
  criador corrigiu, quanto tempo levou, o que os números mostraram.
- Cada mudança de regra vira proposta em `<CRIADOR_HOME>/propostas.md` com: evidência (número), impacto
  esperado, esforço e como medir. Ela só é aplicada depois do "sim" do criador.
- Onde a mudança aceita vai parar:
  - ajuste pessoal (um limite, uma etapa, um nome) → `perfil.toml` ou `<CRIADOR_HOME>/receitas/<id>.toml`;
  - melhoria que serve para todo mundo → sugestão de pull request no repositório do kit.
  - **As skills e as receitas do kit nunca são editadas no lugar.** Elas são sobrescritas na próxima
    atualização do plugin.
- Hipótese confirmada em 2 ou mais vídeos: proponha virar regra. Não confirmada: proponha retirar.

## 4. Ações públicas e irreversíveis
- Publicar, agendar, comentar, responder, enviar mensagem: só com o "sim" do criador **nesta conversa, para
  este conteúdo**. O ok de um vídeo anterior não vale para o novo.
- A publicação pela CLI só simula até receber `--confirmar`.
- Nunca apague brutos, versões anteriores (`_v1`, `_v2`) ou arquivos do celular sem o ok do criador.
  Os brutos são o backup até a cópia ser conferida.
- Automatizar o painel da plataforma pelo navegador (ex.: YouTube Studio) viola os termos de uso.
  O que a API não faz vira checklist para o criador fazer à mão.

## 5. Credenciais
- Quem cria contas, projetos no Google Cloud, chaves e senhas é o criador. A skill só orienta, passo a passo.
- Credenciais ficam em `criador doctor` → "pasta de credenciais", fora da pasta de dados e fora de qualquer
  repositório. Nunca mostre, copie para o chat nem envie o conteúdo delas.

## 6. Do jeito de quem está começando
- `nivel = "iniciante"`: explique o porquê de cada passo em uma frase, use palavras do dia a dia, ofereça um
  padrão seguro em vez de perguntar detalhes técnicos, e no máximo 3 perguntas por vez.
- `intermediario` e `avancado`: menos explicação, mais números e opções.
- Funcione no nível em que a pessoa está (`criador doctor`):
  - **nível 0**, só o Claude: planejamento, roteiro, checklist e pacote de publicação para colar à mão;
  - **nível 1**, com ffmpeg: medição, edição automática e cortes;
  - **nível 2**, com a API da plataforma: publicação, agendamento e métricas.

## 7. Trabalho longo
- Rode em segundo plano tudo que leva mais de 2 minutos (transcrição, render, envio) e adiante a etapa
  seguinte enquanto isso.

## 8. Pastas de um projeto
`criador novo <nome>` cria `<CRIADOR_HOME>/projetos/<AAAA-MM-DD>_<nome>/` com:
- `plano/`: pauta, roteiro, ideias;
- `brutos/`: arquivos da gravação, intocados;
- `edit/`: transcrições, frases, plano de edição;
- `final/`: vídeo, legenda, capítulos, `cortes/`, LEIA-ME;
- `qc/`: relatórios de qualidade;
- `publicacao/`: pacote, metadados, relatório.
