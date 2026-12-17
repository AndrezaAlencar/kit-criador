# Configurar a API do YouTube (nível 2, uma vez)

Quem faz: **o criador**, logado na conta Google que administra o canal. O Claude orienta passo a passo; não cria
credenciais, não digita senhas e não aceita termos no lugar da pessoa.

Por que cada criador cria o próprio app: um app compartilhado com permissão de envio exigiria verificação do
Google e daria a um terceiro acesso aos canais de todo mundo. Com o app próprio, só você tem a chave.

1. Em https://console.cloud.google.com, crie um projeto (ex.: "Publicador do meu canal").
2. Em **APIs e serviços → Biblioteca**, ative **YouTube Data API v3** e **YouTube Analytics API**.
3. Em **Google Auth Platform → Branding → Começar**: nome do app, e-mail de suporte (o seu), público **Externo**.
4. Em **Público → Usuários de teste**, adicione o seu e-mail.
5. Em **Clientes → Criar cliente**, tipo **App para computador**. Clique em **Baixar JSON**.
6. Salve o arquivo como `client_secret.json` dentro da **pasta de credenciais** que o `criador doctor` mostra,
   numa subpasta `youtube/`. Essa pasta fica fora da pasta de dados e de qualquer repositório.
7. Rode `criador youtube auth`. O navegador abre: escolha a conta, **escolha o canal** (contas de marca
   aparecem como opção separada) e permita. A CLI confere se o canal autenticado é o `plataformas.youtube.canal`
   do perfil e recusa publicar em outro.
8. Ligue a publicação no perfil: `[plataformas.youtube] ativo = true`.

## Para a autorização não vencer a cada 7 dias (opcional)
Com o app em modo "Teste", a autorização vence em 7 dias: é só rodar `criador youtube auth` de novo. Para não
vencer, publique o app:
- em **Branding**, informe uma página inicial (pode ser a do seu canal) e um link de política de privacidade
  (um texto simples dizendo que o app só publica no seu canal, publicado no Google Sites, serve);
- em **Público**, clique em **Publicar app**;
- rode `criador youtube auth` uma vez. Na tela "O Google não verificou este app", clique em **Avançado →
  Acessar**: é o seu próprio app. Verificação do Google só é exigida para abrir o app a outras pessoas.
- Não envie logotipo no Branding: isso obriga a verificar o app.

## Problemas comuns
- **`quotaExceeded`:** a cota (10.000 unidades/dia) zera à meia-noite do horário do Pacífico. Um vídeo longo
  com 5 cortes usa ~1.500.
- **Canal errado:** apague `token.json` da pasta de credenciais e rode `criador youtube auth` escolhendo o canal certo.
- **`client_secret.json` e `token.json` são credenciais:** nunca vão para chat, e-mail ou repositório. O
  `.gitignore` do kit já os bloqueia, e o CI procura segredos em todo envio.
