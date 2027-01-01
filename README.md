# reader

Agregador de artigos científicos em materiais (teóricos e experimentais), com uma seleção comentada por semana.

Página: https://bastoscmo.github.io/journal-club/ (no site pessoal, repositório `bastoscmo.github.io`). Este repositório guarda os dados e a automação; o endereço antigo `/reader/` redireciona para lá.

## Como funciona

- **Coleta diária.** O GitHub Actions (`.github/workflows/fetch.yml`) roda `scripts/fetch.py` todo dia às 05:17 (Brasília). O script baixa os feeds RSS de `feeds.yml`, filtra pelos temas e grava `data/articles.json`, mantendo os últimos 90 dias.
- **Seleção semanal.** Toda segunda, o Claude lê os artigos da semana e grava `data/selection.json` seguindo `SELECAO.md`. As seleções dos últimos 2 anos (730 dias) ficam em `data/selecoes/` e aparecem no seletor de semanas da página. Depois de cada seleção, `scripts/enrich.py` completa os artigos escolhidos com o resumo inteiro e o BibTeX (Crossref, OpenAlex ou Semantic Scholar).
- **Página.** A página `/journal-club/` do site pessoal (`_pages/journal-club.html` no repositório do site) lê os arquivos de `data/` e mostra a seleção no topo e o feed completo, com busca e filtro por tema. Funciona bem no celular e pode ser instalada na tela inicial (no iPhone: Compartilhar → Adicionar à Tela de Início; no Android: menu do Chrome → Instalar app). Artigos que entraram desde a última visita aparecem com o selo "novo".

## Incluir uma revista

Adicione um item em `feeds.yml`:

```yaml
  - nome: J. Phys. Chem. C
    url: https://pubs.acs.org/action/showFeed?type=etoc&feed=rss&jc=jpccck
```

Aceita RSS 1.0, RSS 2.0 e Atom. Para editoras que bloqueiam o RSS, use `issn` no lugar de `url` (busca no Crossref); com os dois, tenta o RSS e usa o Crossref se falhar.

Hoje são 65 fontes: APS, ACS, RSC, IOP, Elsevier, Nature, Wiley, AIP, Science, Cell Press, Springer, o arXiv (cond-mat.mtrl-sci, cond-mat.mes-hall, physics.comp-ph; o feed do arXiv só tem itens nos dias de anúncio, de segunda a sexta) e o ChemRxiv (via Crossref, só a primeira versão de cada pré-print). Para ajustar o filtro, edite os `temas` e o `minimo` no mesmo arquivo. Para rodar a coleta na hora: aba Actions → Coletar feeds → Run workflow.

## Tendências

`scripts/stats.py` roda todo dia depois da coleta e acumula em `data/historico.json` quantos artigos entram por tema, editora, pares de temas e palavras dos títulos, por data de publicação, por até 2 anos. A página https://bastoscmo.github.io/journal-club/tendencias/ desenha os gráficos a partir dele, e a tarefa de segunda escreve o texto em `data/tendencias.json`.
