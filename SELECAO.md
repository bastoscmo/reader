# Como fazer a seleção semanal

Instruções para o Claude (tarefa agendada toda segunda de manhã). Também servem para quem fizer a seleção à mão.

A página fica em https://bastoscmo.github.io/journal-club/ (no site pessoal) e lê os arquivos deste repositório.

1. Rode `pip install pyyaml && python scripts/fetch.py` para garantir que `data/articles.json` está atualizado.
2. Leia os artigos de `data/articles.json` publicados nos últimos 7 dias (campo `date`). Leia títulos e resumos; a pontuação (`score`) é só um pré-filtro.
3. Escolha **20 artigos** que mais interessam ao grupo, cobrindo estes temas (a ordem é de prioridade, mas todos devem aparecer quando houver bons artigos):
   - materiais 2D e novos alótropos de carbono (graphynes, goldene, Janus, monolayers, heteroestruturas);
   - éxcitons, propriedades ópticas, perovskitas de haleto, GW/BSE;
   - moléculas e gases sobre superfícies 2D (adsorção, sensores);
   - catálise e materiais para energia (eletrocatálise HER/OER/ORR, redução de CO2 e N2, fotocatálise, baterias, eletrólitos sólidos, células solares, termoelétricos);
   - potenciais de ML, previsão de estruturas, IA para materiais;
   - avanços de método em DFT e primeiros princípios.
   Prefira trabalhos com cálculo de primeiros princípios ou que tragam método reutilizável. Pré-prints do arXiv podem entrar (no máximo 4 por semana); nesse caso comece o `tema` com "Pré-print ·" e `tema_en` com "Preprint ·". Evite repetir artigos de seleções anteriores (`data/selecoes/`).
4. Para cada artigo, copie o registro de `data/articles.json` (sem `score`) e acrescente:
   - `tema`: rótulo curto (2 a 4 palavras);
   - `quando`: dia sugerido, começando por `Seg`, `Ter`, `Qua`, `Qui` ou `Sex` (ou `Opcional`). Distribua 4 por dia, de segunda a sexta, misturando temas no mesmo dia e deixando os mais longos para a sexta. Não use `Opcional`;
   - `nota`: 2 ou 3 frases em português dizendo o que o artigo faz e por que vale a leitura;
   - `tema_en` e `nota_en`: as mesmas coisas em inglês (o site abre em inglês por padrão).
5. **As notas são públicas.** Escreva só sobre o tema e o método. Nunca cite projetos, manuscritos, submissões, revisores, editais, prazos, alunos ou qualquer informação pessoal.
6. Grave o resultado em `data/selection.json` e uma cópia em `data/selecoes/AAAA-MM-DD.json` (data da segunda-feira), no formato:

```json
{"semana": "2026-12-14", "titulo": "14 a 18 de dezembro", "gerado": "2026-12-14", "picks": [ ... ]}
```

7. Faça commit em `main` com a mensagem `Seleção da semana AAAA-MM-DD` e push.

## Revista da semana

Depois da seleção, escreva a revista da semana, que aparece em https://bastoscmo.github.io/journal-club/revista/. Ela usa só artigos da seleção (referenciados pelo `id`), então título, autores, link, resumo e BibTeX vêm de `data/selection.json`.

1. Escolha o **top 5** entre os 20: os mais relevantes para o grupo e com resumo completo (prefira os que têm `abstract` longo ou `resumo`). Varie os temas.
2. Para cada um, escreva uma matéria curta em português e em inglês:
   - `chapeu`: tema em 2 ou 3 palavras (ex.: "Métodos · Éxcitons");
   - `titulo`: título de revista, curto e atraente, sem exagerar o resultado;
   - `linha_fina`: uma frase que explica a matéria;
   - `materia`: 3 ou 4 parágrafos (pergunta do trabalho, método, resultado principal, por que importa);
   - `ficha`: `metodo` e `sistema`, curtos;
   - `conexoes`: 1 a 3 `id` de outros artigos da seleção que conversam com este.
3. Escreva a `manchete` da capa (uma frase leve sobre a semana) e a `abertura` (2 ou 3 frases que resumem a edição).
4. Distribua os outros 15 no `giro`, agrupados em 4 a 6 temas, com uma `linha` curta por artigo.
5. Todos os textos são objetos `{"pt": ..., "en": ...}` (em `materia`, listas de parágrafos). A regra das notas públicas vale aqui também: só tema e método, e não invente números que não estejam no resumo.
6. Grave em `data/revista.json` e em `data/revistas/AAAA-MM-DD.json`, no formato:

```json
{"semana": "2026-12-14", "titulo": "14 a 18 de dezembro", "gerado": "2026-12-14",
 "manchete": {"pt": "...", "en": "..."}, "abertura": {"pt": "...", "en": "..."},
 "top": [{"id": "...", "chapeu": {}, "titulo": {}, "linha_fina": {}, "materia": {"pt": ["..."], "en": ["..."]},
          "ficha": {"metodo": {}, "sistema": {}}, "conexoes": ["..."]}],
 "giro": [{"tema": {}, "itens": [{"id": "...", "linha": {}}]}]}
```

Confira que os 20 `id` aparecem exatamente uma vez (5 no `top`, 15 no `giro`). O GitHub Actions gera `data/revistas/index.json` e apaga revistas com mais de `dias_selecoes` dias. Faça o commit da revista junto com a seleção.

Não preencha `resumo` nem `bibtex`: depois do push, o GitHub Actions (`scripts/enrich.py`) busca o resumo completo e o BibTeX de cada artigo selecionado no Crossref/OpenAlex e atualiza o índice de semanas (`data/selecoes/index.json`).
