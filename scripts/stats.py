"""Acumula estatísticas para a página de tendências.

Lê data/articles.json e as seleções em data/selecoes/ e atualiza
data/historico.json:

- dias: para cada data de publicação, quantos artigos entraram no feed,
  por tema, por editora, pares de temas que aparecem juntos e as palavras
  mais frequentes nos títulos. As datas dentro da janela do feed são
  recalculadas a cada execução; as mais antigas ficam guardadas, então a
  série continua mesmo depois que o feed apaga os artigos.
- selecoes: quantos artigos escolhidos por tema em cada semana.

Guarda até `dias_selecoes` dias (feeds.yml).
"""
import datetime as dt
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "data" / "articles.json"
SEL = ROOT / "data" / "selecoes"
OUT = ROOT / "data" / "historico.json"

STOP = set("""
a an and are as at be by for from in into is it of on or the to with via its their this that these those
based using study first principles first-principles toward towards through effect effects properties enhanced
efficient performance high-performance insights induced driven enabling enables enabled materials material between
under novel design engineering application applications analysis investigation theoretical strategy control
approach improved within without large model highly stable structure structures electronic high multi
two-dimensional dimensional new role mechanism mechanisms recent advances simultaneously achieving toward
""".split())


def load_cfg():
    try:
        import yaml
        return yaml.safe_load((ROOT / "feeds.yml").read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def words(title):
    t = re.sub(r"<[^>]+>", " ", title.lower())
    t = re.sub(r"[^a-z0-9à-ú\- ]", " ", t)
    for w in t.split():
        w = w.strip("-")
        if len(w) > 3 and w not in STOP and not w[0].isdigit():
            yield w


def main():
    cfg = load_cfg()
    keep_days = cfg.get("dias_selecoes", 730)
    janela = cfg.get("dias", 90)
    hoje = dt.date.today()
    cutoff = (hoje - dt.timedelta(days=keep_days)).isoformat()
    inicio_janela = (hoje - dt.timedelta(days=janela)).isoformat()

    hist = {}
    if OUT.exists():
        try:
            hist = json.loads(OUT.read_text(encoding="utf-8"))
        except Exception:
            hist = {}
    dias = hist.get("dias", {})
    coleta = hist.get("coleta_inicio") or hoje.isoformat()

    arts = json.loads(ART.read_text(encoding="utf-8")).get("articles", []) if ART.exists() else []
    novo = {}
    for a in arts:
        d = str(a.get("date", ""))[:10]
        if not d or d < inicio_janela or d > hoje.isoformat():
            continue
        e = novo.setdefault(d, {"n": 0, "tags": Counter(), "editoras": Counter(), "pares": Counter(), "palavras": Counter()})
        e["n"] += 1
        tags = sorted(a.get("tags") or [])
        for t in tags:
            e["tags"][t] += 1
        for i in range(len(tags)):
            for j in range(i + 1, len(tags)):
                e["pares"][tags[i] + "|" + tags[j]] += 1
        if a.get("editora"):
            e["editoras"][a["editora"]] += 1
        e["palavras"].update(set(words(a.get("title", ""))))

    # dias dentro da janela: recalculados; fora dela: mantidos
    for d in list(dias):
        if d < cutoff or (d >= inicio_janela and d not in novo):
            del dias[d]
    for d, e in novo.items():
        dias[d] = {"n": e["n"], "tags": dict(e["tags"]), "editoras": dict(e["editoras"]),
                   "pares": dict(e["pares"]), "palavras": dict(e["palavras"].most_common(40))}

    sel = {}
    for f in sorted(SEL.glob("*.json")):
        if f.name == "index.json" or f.stem < cutoff:
            continue
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        c = Counter()
        for p in d.get("picks", []):
            for t in p.get("tags") or []:
                c[t] += 1
        sel[d.get("semana", f.stem)] = {"n": len(d.get("picks", [])), "tags": dict(c)}

    OUT.write_text(json.dumps({
        "atualizado": hoje.isoformat(),
        "coleta_inicio": coleta,
        "temas": [t["nome"] for t in cfg.get("temas", [])],
        "dias": dict(sorted(dias.items())),
        "selecoes": sel,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"histórico: {len(dias)} dias, {len(sel)} semanas de seleção")


if __name__ == "__main__":
    main()
