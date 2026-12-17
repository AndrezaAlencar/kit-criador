# Formato do `edit/plano.json`

```json
{
  "receita": "podcast_video",
  "trechos": [
    {"arquivo": "brutos/parte1.mp4", "ini": 41.2, "fim": 1290.5,
     "palavras": "edit/parte1.palavras.json", "capitulo": "Abertura"},
    {"arquivo": "brutos/parte1.mp4", "ini": 1302.0, "fim": 2210.8,
     "palavras": "edit/parte1.palavras.json", "capitulo": "Bloco 2: o assunto da semana"},
    {"arquivo": "brutos/parte2.mp4", "ini": 3.5, "fim": 905.0,
     "palavras": "edit/parte2.palavras.json", "capitulo": "Encerramento", "manter_pausas": false}
  ],
  "gancho": {"arquivo": "brutos/parte1.mp4", "ini": 1500.2, "fim": 1531.0,
             "palavras": "edit/parte1.palavras.json"},
  "vinheta": "assets/vinheta.mp4"
}
```

- Caminhos relativos partem da pasta do projeto (a pasta-mãe de `edit/`).
- `ini`/`fim`: segundos **do bruto**, em fronteira de frase.
- `palavras`: transcrição do mesmo bruto. Sem ela, o trecho entra inteiro, sem encurtar pausas e sem legenda.
- `capitulo`: título do capítulo que começa neste trecho. O primeiro capítulo sempre começa em 00:00.
- `manter_pausas: true`: não encurta as pausas deste trecho (momento de emoção, silêncio intencional).
- `gancho` (opcional): repetido no início, antes da `vinheta`. O trecho original continua no lugar dele.
- `vinheta` (opcional): vídeo curto de abertura, inserido depois do gancho (ou no início, sem gancho).
- O `receita` do plano vale sobre a do perfil (útil para um vídeo fora do formato de sempre).
