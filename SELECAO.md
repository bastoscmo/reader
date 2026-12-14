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

Não preencha `resumo` nem `bibtex`: depois do push, o GitHub Actions (`scripts/enrich.py`) busca o resumo completo e o BibTeX de cada artigo selecionado no Crossref/OpenAlex e atualiza o índice de semanas (`data/selecoes/index.json`).
