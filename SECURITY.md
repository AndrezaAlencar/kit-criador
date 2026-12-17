# Segurança

## O que o kit protege por padrão
- **Nenhum segredo no repositório.** Credenciais ficam na pasta de credenciais do sistema
  (`criador doctor` mostra onde), fora da pasta de dados e de qualquer repositório. O `.gitignore` bloqueia
  `client_secret*.json`, `token*.json`, chaves e `.env`; o gitleaks roda no pre-commit e no CI, no histórico inteiro.
- **Cada criador usa o próprio app OAuth.** Não existe credencial compartilhada: ninguém, nem quem mantém o kit,
  tem acesso ao canal de outra pessoa.
- **Trava de canal.** A publicação confere se a conta autenticada é o `plataformas.youtube.canal` do perfil e
  recusa qualquer outra.
- **Nada público sem confirmação.** `criador youtube video|liberar|atualizar` só simula sem `--confirmar`; sem
  privacidade definida, o vídeo sobe privado; o ID enviado impede envio duplicado.
- **Sem automação de painel.** O kit usa só APIs oficiais. Automatizar o YouTube Studio pelo navegador viola os
  termos de uso e não é aceito em contribuições.
- **Transcrição local.** O whisper.cpp roda na máquina do criador; áudio e vídeo não saem dela.
- **Sem dependências na CLI básica.** Os níveis 0 e 1 usam só a biblioteca padrão do Python e o ffmpeg; as
  bibliotecas do Google entram só no extra `[youtube]`.

## Escopos pedidos ao Google
| Escopo | Para quê |
|---|---|
| `youtube.upload` | enviar vídeos |
| `youtube.force-ssl` | capa, legenda, playlist e leitura de comentários |
| `yt-analytics.readonly` | métricas (só leitura) |

## Se um segredo vazar
1. Revogue já: Google Cloud → Google Auth Platform → Clientes → excluir o cliente; e em
   https://myaccount.google.com/permissions remova o acesso do app.
2. Crie um cliente novo e rode `criador youtube auth`.
3. Reescrever o histórico do Git não desfaz o vazamento: o que foi publicado pode ter sido copiado.
   A revogação é o que protege.

## Reportar uma vulnerabilidade
Abra um aviso privado em **Security → Report a vulnerability** no GitHub do repositório. Não abra issue pública
com detalhes de exploração.
