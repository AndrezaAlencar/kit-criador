---
name: gravar
description: Prepara e confere a gravação de um conteúdo com o kit-criador, para o bruto sair bom na origem e a edição ter menos o que corrigir. Ajusta câmera, luz, enquadramento e microfones ao equipamento do perfil, faz um teste curto medido (pico, volume, ruído, brilho e estabilidade da exposição) com o criador qc --bruto, e depois da gravação transforma o diagnóstico dos brutos em recomendações para a próxima. Use quando a pessoa falar em gravar, preparar a gravação, testar o som ou a imagem, ajustar câmera, celular, microfone, luz ou enquadramento, qualidade do bruto, ou "vou gravar agora".
---

# Gravar: bruto melhor na origem

Leia antes: `../../docs/principios.md`, o perfil, a receita (`[etapas].gravar` e `[captacao]`) e
`references/padroes_captacao.md`. Se existir pauta em `projetos/<projeto>/plano/pauta.md`, use o checklist dela.

Cada correção que a edição faz (voz baixa, cor, corte de bastidor) é uma captação que podia ter saído certa.
Por isso o teste é medido, não "no olho".

## 1. Antes de montar
- **Espaço:** o disco precisa de folga para o bruto e a edição. Estimativa: 4K/30 de celular ≈ 20 GB por hora,
  1080p ≈ 6 GB por hora. Se faltar, avise. Nunca apague nada para abrir espaço.
- **Bateria e armazenamento** do celular ou da câmera: carga completa e espaço para a duração prevista com folga.
- **Modo da câmera** (adapte ao `equipamento.camera`):
  - celular: modo Pro/Manual de vídeo, ISO e velocidade do obturador **travados**, foco travado nos rostos,
    estabilização desligada se estiver em tripé, resolução e fps da receita (ou 4K para poder recortar);
  - webcam: desligar exposição e balanço de branco automáticos no software, se ele permitir;
  - câmera: modo manual, balanço de branco fixo (não "auto").
- **Áudio** (adapte ao `equipamento.audio`): um microfone por pessoa sempre que possível, perto da boca.
  Com dois microfones sem fio no mesmo receptor, prefira o modo estéreo (cada um num canal): a edição
  nivela cada voz separadamente.

## 2. Teste curto medido (20 s com quem vai aparecer, falando normalmente, na luz de verdade)
1. Grave o teste e copie para `projetos/<projeto>/plano/testes/`.
2. `criador qc <teste> --bruto --receita <id>`.
3. Leia o resultado com a pessoa, item por item, e corrija o que não deu OK:
   - **pico alto ou saturação** → baixar o ganho do microfone ou afastar um pouco da boca;
   - **volume baixo** → aproximar o microfone ou subir o ganho;
   - **ruído alto** → desligar ventilador e ar, fechar janela, afastar do eletrodoméstico;
   - **brilho fora** → mudar a luz (de frente, suave) antes de mexer no ISO;
   - **exposição variando** → travar ISO e obturador (modo manual).
4. No máximo 3 rodadas. O que o ajuste não resolve vira anotação para a próxima, com o número.
5. Tire um quadro do teste (`ffmpeg -ss 10 -i <teste> -frames:v 1 quadro.jpg`) e olhe o enquadramento:
   lente na altura dos olhos, nivelada, ninguém na borda, nada na frente dos rostos.

## 3. Durante
- Gravação contínua; se a receita pede, uma palma dupla antes de cada bloco (vira marca para a edição).
- Errou? Pare, respire, repita a frase inteira.

## 4. Depois
- Copie os brutos para `projetos/<projeto>/brutos/` e confira cada arquivo (`criador inventario <pasta>`):
  tamanho, duração e se abre. **Uma cópia por vez**: duas cópias simultâneas já estragaram arquivo.
- Só depois da cópia conferida o criador decide apagar do celular.
- Rode `criador qc <bruto> --bruto --receita <id>` no bruto principal e escreva em `qc/captacao.md` as 3
  recomendações de maior impacto para a próxima gravação, com o número de cada uma.
- Medida fora do padrão em 2 gravações seguidas vira proposta (equipamento, posição ou limite) em
  `propostas.md`.
