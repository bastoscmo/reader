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
   Teoria e experimento valem igual: um trabalho experimental (síntese, caracterização, espectroscopia, dispositivo, teste eletroquímico) entra se for sobre um desses temas. Busque um equilíbrio entre os dois na semana e prefira trabalhos que tragam resultado novo, comparação entre teoria e experimento ou método reutilizável. Pré-prints do arXiv e do ChemRxiv podem entrar (no máximo 4 por semana, somando os dois); nesse caso comece o `tema` com "Pré-print ·" e `tema_en` com "Preprint ·". Evite repetir artigos de seleções anteriores (`data/selecoes/`).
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

Depois da seleção, escreva a revista da semana, que aparece em https://bastoscmo.github.io/journal-club/revista/ como um livro de páginas viradas (capa, carta, sumário, tendências, números, cinco matérias em página dupla, giro rápido por tema, quiz e contracapa). Ela usa só artigos da seleção, referenciados pelo `id`; título, autores, link e BibTeX vêm de `data/selection.json`. Os números e o gráfico da semana são calculados pela página a partir de `data/articles.json`. Não repita as notas curtas da página principal: a revista explica com mais calma e liga os artigos entre si.

Todos os textos são objetos `{"pt": ..., "en": ...}`; onde há vários parágrafos, cada idioma é uma lista. Vale a regra das notas públicas: só tema e método, e não invente números que não estejam no resumo.

1. **Capa**: `manchete` (frase leve sobre a semana), `abertura` (2 ou 3 frases), `capa.arte` e `edicao` (número da edição, contando a partir de 1 em 2026-12-14).
2. **Top 5**: escolha os 5 mais relevantes entre os 20, de preferência com resumo completo, e varie os temas. Para cada um:
   - `chapeu` (2 ou 3 palavras), `titulo` (de revista, curto, sem exagerar o resultado), `linha_fina` (uma frase);
   - `materia`: 4 parágrafos (pergunta, método, resultado, por que importa);
   - `destaque`: uma frase curta para citação em destaque;
   - `ficha`: `metodo` e `sistema`; `conexoes`: 1 a 3 `id` de outros artigos da seleção;
   - `arte`: estilo da ilustração gerada (ver lista abaixo), que combine com o assunto.
3. **Tendências**: `tendencias.titulo` e `tendencias.texto`, com 3 parágrafos. Cada parágrafo começa com uma frase curta terminada em ponto (vira o título do parágrafo) e explica um fio que liga vários artigos da semana.
4. **Giro rápido (o resumão)**: os outros 15 artigos em 4 a 6 temas. Cada tema tem `tema`, `arte`, `texto` (2 ou 3 parágrafos que explicam o que cada artigo faz, citando os sistemas e métodos, e um último parágrafo começando com "A tendência:" / "The trend:") e `itens` (`id` + `linha`, um rótulo de 2 a 4 palavras).
5. **Quiz**: `quiz` com 4 perguntas sobre os artigos da edição, cada uma com `id`, `pergunta`, 3 `opcoes`, `certa` (índice da correta) e `explica`. Varie a posição da resposta certa.

Estilos de `arte`: `moire` (rede moiré), `torcao` (camadas torcidas), `espectro` (picos espectrais), `rede` (rede neural), `luz` (cavidade e luz), `passeio` (passeio aleatório, estatística), `favo` (favo de mel, materiais 2D), `sensor` (moléculas sobre superfície), `ions` (íons em canais, baterias), `cristal` (cristais).

Grave em `data/revista.json` e em `data/revistas/AAAA-MM-DD.json`. Confira que os 20 `id` aparecem exatamente uma vez (5 no `top`, 15 no `giro`). O GitHub Actions gera `data/revistas/index.json` e apaga revistas com mais de `dias_selecoes` dias. Use `data/revistas/2026-12-14.json` como modelo de formato. Faça o commit da revista junto com a seleção.

## Tendências da semana

Por último, atualize `data/tendencias.json`, que alimenta a página https://bastoscmo.github.io/journal-club/tendencias/. Os gráficos (termômetro, corrida dos temas, rede de temas, palavras, editoras e o filtro do grupo) são calculados sozinhos a partir de `data/historico.json`, que o GitHub Actions atualiza todo dia com `scripts/stats.py`. O ChemRxiv entrou nas fontes em 1/1/2027: ao comparar com semanas anteriores, não trate como tendência uma alta de catálise, ML ou DFT que venha só dele. O texto é seu:

1. Rode `python scripts/stats.py` e leia `data/historico.json`: compare a fatia de cada tema nos últimos 7 dias com as semanas anteriores, veja os pares de temas mais frequentes e as palavras que mais aparecem nos títulos. Semanas anteriores a `coleta_inicio` são incompletas: compare fatias, não contagens.
2. Escreva, em português e inglês:
   - `titulo`: uma frase curta sobre a semana;
   - `resumo`: 2 frases;
   - `leituras`: 3 itens (`titulo`, `texto`), cada um uma leitura dos dados (o que subiu, o que anda junto, a diferença entre o feed e a seleção);
   - `rumo`: 3 itens (`sinal`: `forte`, `medio` ou `fraco`; `titulo`; `texto`; opcional `arte`, com os mesmos estilos da revista), sobre para onde as coisas parecem ir. São leituras qualitativas, não previsões: diga em que se baseiam e não invente números.
3. Grave com `semana` e `gerado` (data desta segunda). Use a versão atual como modelo de formato e faça o commit junto com a seleção.

Não preencha `resumo` nem `bibtex`: depois do push, o GitHub Actions (`scripts/enrich.py`) busca o resumo completo e o BibTeX de cada artigo selecionado no Crossref/OpenAlex e atualiza o índice de semanas (`data/selecoes/index.json`).

## Estudo completo (só para os 20 selecionados com texto completo aberto)

Para cada artigo da seleção cujo texto completo esteja aberto, escreva um estudo longo, que aparece no site como "Versão completa" (página `/journal-club/estudo/?a=<slug>`). Artigos sem texto completo aberto ficam como estão.

1. **Descobrir o que está aberto.** Para cada DOI, consulte `https://api.openalex.org/works/doi:<DOI>` (`open_access.is_oa`, `best_oa_location`) e procure o título no arXiv (`https://export.arxiv.org/api/query?search_query=ti:...`). Pré-prints do arXiv sempre contam. O site do ChemRxiv bloqueia acesso automático: só faça o estudo de um pré-print dele se o texto estiver também em outra fonte aberta.
2. **Baixar o texto** só de fontes que permitem acesso automático: arXiv (`https://arxiv.org/pdf/<id>`), PMC (`https://pmc.ncbi.nlm.nih.gov/api/oai/v1/mh/?verb=GetRecord&identifier=oai:pubmedcentral.nih.gov:<PMCID>&metadataPrefix=pmc`; o PMCID vem do Europe PMC) ou o link aberto da editora, se ele responder normalmente. Se a editora bloquear (403), não tente contornar: pule o artigo. Converta PDF com `pdftotext`.
3. **Escrever** o estudo lendo o texto completo inteiro e grave em `data/estudos/<slug>.json`, com `slug` = DOI em minúsculas com tudo que não é letra ou número trocado por `-` (ex.: `10-1103-y1ns-h3ct`). `data/estudos/index.json` é gerado pelo `scripts/enrich.py` (rode-o depois); ele só lista estudos de artigos selecionados e apaga os com mais de 2 anos.

### Regras
- Baseie TUDO no texto completo. Não invente números, métodos, resultados ou citações que não estejam no
  texto. Números citados devem aparecer no artigo (com unidade). Conhecimento geral da área para o
  background é permitido, mas sem atribuir afirmações específicas a trabalhos que você não pode verificar
  (não invente referências; pode citar trabalhos que o próprio artigo cita, pelo nome dos autores/ano se o
  texto der).
- Não copie trechos longos do artigo: escreva com suas palavras (no máximo frases curtas entre aspas).
- Texto público: só tema e método. Nunca mencione projetos, manuscritos, submissões, revisores, editais,
  prazos, alunos ou dados pessoais. Não mencione "nosso grupo" com dados pessoais.
- Longo e completo: cada seção com vários parágrafos densos (a metodologia e os achados devem ser as mais
  longas; total por idioma da ordem de 3000–4500 palavras). Explique fórmulas/ideias com clareza;
  pode usar notação simples em texto (ex.: ε(q,ω), E_b, Δ). Não use LaTeX nem Markdown; use texto puro.
  Para destacar um termo use <b>...</b> e para itálico <i>...</i> (só essas tags).
- Português do Brasil, impecável, e inglês acadêmico, com o MESMO conteúdo (o inglês não é resumo do PT).
- Seja crítico onde fizer sentido: limitações, hipóteses, o que falta testar.

### Formato (JSON UTF-8, `ensure_ascii=False`)
```
{
 "id": "<DOI>", "semana": "<segunda da seleção>", "gerado": "<data>",
 "fonte": {"tipo": "arXiv" ou "acesso aberto", "url": "<url do texto completo usado>", "versao": "pré-print" | "versão publicada"},
 "pt": { ...bloco... }, "en": { ...mesmo bloco em inglês... }
}
Bloco (chaves idênticas nos dois idiomas):
{
 "subtitulo": "uma frase que resume o artigo e o que ele muda (máx. 30 palavras)",
 "em_uma_frase": "a mensagem central em 1 frase",
 "numeros": [ {"valor": "ex.: 0,47 eV", "rotulo": "o que esse número é (curto)"} ]  (3 a 5, todos do texto),
 "secoes": [
   {"id": "background",   "titulo": "Background da área", "paragrafos": [...]},
   {"id": "problema",     "titulo": "O problema e sua relevância", "paragrafos": [...]},
   {"id": "importancia",  "titulo": "Por que importa para a área", "paragrafos": [...]},
   {"id": "metodologia",  "titulo": "Metodologia em detalhe", "paragrafos": [...], "itens": [ {"nome": "ex.: código / funcional / modelo / técnica", "detalhe": "parâmetros e escolhas relevantes"} ]},
   {"id": "contexto",     "titulo": "Contextualização", "paragrafos": [...]}   (como o trabalho se posiciona frente ao que existia),
   {"id": "achados",      "titulo": "Principais achados", "paragrafos": [...], "itens": [ {"nome": "achado curto", "detalhe": "evidência/números/figura"} ]},
   {"id": "conclusoes",   "titulo": "Conclusões", "paragrafos": [...]},
   {"id": "limites",      "titulo": "Limitações e pontos de atenção", "paragrafos": [...]},
   {"id": "implicacoes",  "titulo": "O que isso implica para a área", "paragrafos": [...]}
 ],
 "glossario": [ {"termo": "...", "def": "definição curta"} ] (6 a 10 termos),
 "perguntas": [ "perguntas para discussão no journal club" ] (4 a 6)
}
```
Títulos das seções em inglês: "Background", "The problem and why it matters", "Why it matters for the field",
"Methodology in detail", "Context", "Main findings", "Conclusions", "Limitations and caveats",
"Implications for the field".

## Podcast da semana (conversa sobre o top 5)

Um episódio em áudio, só em português, com cerca de **30 minutos** (5.000 palavras; o Kokoro fala ~180 palavras por minuto). Dois apresentadores conversam: **Dora** (`pf_dora`) explica e **Alex** (`pm_alex`) faz as perguntas de quem está aprendendo, e também contribui. O foco é a **física de base** por trás de cada artigo, de forma didática.

Grave o roteiro em `data/podcast/AAAA-MM-DD.json` (data da segunda). O GitHub Actions ("Gerar podcast") sintetiza o áudio com `scripts/podcast.py`, publica o MP3 como release `podcast-AAAA-MM-DD`, anota os tempos de cada fala e bloco no JSON, atualiza `data/podcast/index.json` e `data/podcast/feed.xml` e mantém só os **últimos 8** episódios. Não preencha `audio` nem `ini`: o script faz isso.

```json
{"semana": "AAAA-MM-DD", "episodio": 2, "titulo": "Ep. 2 · ...", "descricao": "1 a 2 frases",
 "gerado": "AAAA-MM-DD", "velocidade": 1.0,
 "apresentadores": {"D": {"nome": "Dora", "voz": "pf_dora"}, "A": {"nome": "Alex", "voz": "pm_alex"}},
 "blocos": [
  {"titulo": "Abertura", "artigo": null, "falas": [{"q": "D", "t": "..."}, {"q": "A", "t": "..."}]},
  {"titulo": "...", "artigo": "<id do artigo do top 5>", "falas": [...]},
  {"titulo": "Fechamento", "artigo": null, "falas": [...]}
 ]}
```

Estrutura: abertura (~1 min, com o fio da semana e o aviso de que roteiro e vozes são gerados com IA), um bloco por artigo do top 5 da revista (~5 min cada: primeiro a física de base, com analogias e perguntas de aluno; depois o que o artigo fez, os números principais, as limitações e por que importa) e fechamento (~2 min, ligando os cinco e a tendência da semana; mencione quais têm estudo completo).

Regras:
- Fontes: a revista da semana, os estudos completos (`data/estudos/`) e os resumos. Números só se estiverem nessas fontes. Física de base pode vir do conhecimento geral, sem atribuir afirmações específicas a trabalhos não verificados.
- Mesmas regras de privacidade dos outros textos.
- Escreva para o ouvido: frases curtas, sem fórmulas, sem tabelas, sem parênteses longos, sem abreviações como "ex." ou "eq.". Números por extenso quando ajudar ("seis graus e meio"). Fórmulas químicas por extenso ("dissulfeto de molibdênio", não "MoS2").
- Pronúncia: siglas e termos em inglês são trocados só no áudio pelo `scripts/pronuncia.yml` (expressão regular → grafia fonética). Se aparecer um termo novo, acrescente lá. Para siglas use letras soletradas com hífen ("bê-ésse-é"); nunca deixe uma letra acentuada isolada ("ê" vira "e circunflexo").
- Episódio = anterior + 1 (veja `data/podcast/index.json`).

