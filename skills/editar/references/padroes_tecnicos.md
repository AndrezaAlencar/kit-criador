# Padrões técnicos do vídeo final (o que o `criador qc` cobra)

Os números ficam na receita (`[formato]`, `[audio]`, `[legenda]`, `[capitulos]`) e podem ser ajustados por
criador em `<CRIADOR_HOME>/receitas/<id>.toml`. Aqui está o porquê de cada item.

Status: **OK** dentro do padrão · **ATENÇÃO** aprova com ressalva escrita · **FALHA** volta para a edição.

## Áudio
| Item | Padrão do kit | Por quê |
|---|---|---|
| Loudness integrada | -14 LUFS ± 1 (ATENÇÃO ± 2) | Referência de volume do YouTube: mais alto é abaixado, mais baixo soa fraco perto dos outros vídeos. |
| Pico verdadeiro | ≤ -1 dBTP | A conversão da plataforma distorce picos altos. O render mira -2. |
| Faixa de loudness (LRA) | ≤ 9 LU (ATENÇÃO ≤ 12) | Partes muito mais altas que outras fazem o público mexer no volume. |
| Silêncio na fala | nenhum acima de `silencio_max_s` | Pausa morta derruba a retenção. ATENÇÃO, não falha. |
| Duração áudio × vídeo | diferença ≤ 100 ms | Sinal de dessincronia. |

## Imagem
| Item | Padrão do kit | Por quê |
|---|---|---|
| Resolução / fps | os da receita | Master de envio. |
| Marcação de cor | bt709 | Sem ela a plataforma pode exibir cor errada. Concatenar arquivos costuma perder a marcação. |
| Quadros pretos / congelados | nenhum | Erro de corte ou de render. ATENÇÃO: confira o tempo indicado. |
| Brilho médio | 60–200 | Fora disso, algo deu errado na cor. |

## Legenda e capítulos
| Item | Padrão do kit | Status quando fora |
|---|---|---|
| Sobreposição de falas | 0 | FALHA |
| Duração de cada fala | `fala_min_s`–`fala_max_s` (2% de tolerância) | ATENÇÃO |
| Linhas | até `max_linhas` de `max_caracteres` (2% de tolerância) | ATENÇÃO |
| Nomes errados do perfil (`[nomes]`) | nenhum | FALHA: nome errado no ar é o erro mais visível que existe. |
| Capítulos | começa em 00:00, mínimo 3, cada um ≥ 10 s, em ordem | FALHA: a plataforma ignora capítulos inválidos. |

## Cortes verticais
| Item | Padrão do kit | Status quando fora |
|---|---|---|
| Formato | 1080x1920, bt709 | FALHA |
| Duração | ≤ 60 s (ATENÇÃO até 180 s) | Corte com mais de 1 min e qualquer reivindicação de direitos é bloqueado. |

## Revisão visual (o que só o olho confere)
1. Enquadramento: rostos inteiros, ninguém na borda.
2. Presença: ninguém levantando, chegando ou de costas.
3. Cor: pele natural, planos consistentes entre si.
4. Foco: rostos nítidos.
5. Texto na tela: nomes certos, inteiros, legíveis em tela pequena (maiúscula com pelo menos ~3,4% da altura).
6. Cortes: rosto de quem fala no terço central; legenda fora dos 25% de baixo; nenhuma palavra visivelmente errada.
7. Nada estranho: tela preta, quadro de outro arquivo, objeto ou pessoa de fora em primeiro plano.
