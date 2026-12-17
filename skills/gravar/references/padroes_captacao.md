# Padrões de captação (o que o `criador qc --bruto` cobra)

Os números exatos ficam em `[captacao]` da receita e podem ser ajustados por criador em
`<CRIADOR_HOME>/receitas/<id>.toml`. Esta página explica o porquê de cada um.

| Medida | Padrão (receitas do kit) | Por quê |
|---|---|---|
| Pico do bruto | ≤ -6 dBFS (FALHA > -1) | Acima de 0 o som corta, e essa distorção a edição não desfaz. A folga absorve risada e grito. |
| Volume (loudness) do bruto | -20 a -16 LUFS | Diálogo com folga. A edição leva ao alvo de publicação depois. |
| Piso de ruído (p5 do RMS) | ≤ -55 dB (FALHA > -48) | Ruído alto vira chiado quando as vozes são niveladas. |
| Brilho médio do quadro | 100–180 (0–255) | Abaixo, a edição clareia e realça granulado; acima, estoura. |
| Variação do brilho no tempo | ≤ 10 (FALHA > 20) | Exposição "respirando" é sinal de modo automático: a cor muda de plano para plano. |
| Canais | estéreo com um microfone por canal, quando houver 2 | Cada voz é nivelada separadamente. |

O que o script não mede e se confere no quadro:
- lente na altura dos olhos e nivelada;
- olhos no terço de cima do quadro;
- margem lateral para quem está na ponta;
- nada na frente dos rostos e do peito;
- luz parecida em todas as pessoas.

Origem: limites calibrados num podcast em vídeo gravado com celular e microfones sem fio, onde o bruto
inicial tinha pico +0,4 dBFS, 10% das janelas saturadas e exposição variando 28 níveis. Depois dos ajustes,
a edição deixou de precisar corrigir voz e cor.
