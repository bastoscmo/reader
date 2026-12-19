#!/usr/bin/env python3
"""Completa os artigos selecionados com resumo completo e BibTeX.

Roda no GitHub Actions. Para cada artigo de data/selection.json e de
data/selecoes/*.json sem `resumo` ou sem `bibtex`, tenta:
  resumo: Crossref -> OpenAlex -> Semantic Scholar
  bibtex: Crossref (transform) -> doi.org (negociação de conteúdo)
Também apaga seleções com mais de `dias_selecoes` dias (feeds.yml) e gera
data/selecoes/index.json com a lista de semanas.
"""
import datetime as dt
import html
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEL = ROOT / "data" / "selection.json"
ARQ = ROOT / "data" / "selecoes"
UA = "reader-feed-aggregator/1.0 (+https://github.com/bastoscmo/reader)"


def get(url, accept="application/json"):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": accept})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def clean(s):
    s = re.sub(r"<jats:title>.*?</jats:title>", " ", s or "", flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\s+", " ", html.unescape(s)).strip()
    return re.sub(r"^(Abstract|ABSTRACT)\s*", "", s)


def from_crossref(doi):
    d = json.loads(get("https://api.crossref.org/works/" + urllib.parse.quote(doi)))
    return clean(d["message"].get("abstract", ""))


def from_openalex(doi):
    d = json.loads(get("https://api.openalex.org/works/https://doi.org/" + doi))
    inv = d.get("abstract_inverted_index") or {}
    pos = sorted((p, w) for w, ps in inv.items() for p in ps)
    return clean(" ".join(w for _, w in pos))


def from_s2(doi):
    d = json.loads(get("https://api.semanticscholar.org/graph/v1/paper/DOI:" + doi + "?fields=abstract"))
    return clean(d.get("abstract") or "")


def abstract(doi):
    for f in (from_crossref, from_openalex, from_s2):
        try:
            a = f(doi)
            if len(a) > 200 and not a.endswith("…"):
                return a
        except Exception as e:
            print(f"  {f.__name__} {doi}: {e}", file=sys.stderr)
    return ""


def tidy_bib(b):
    """Remove MathML/HTML e põe um campo por linha."""
    b = re.sub(r">\s+<", "><", b)
    b = re.sub(r">\s+(?=[-–])", ">", b)
    b = re.sub(r"<[^>]+>", "", b)
    b = re.sub(r"\s+", " ", html.unescape(b)).strip()
    b = b.replace("http://dx.doi.org/", "https://doi.org/")
    m = re.match(r"@(\w+)\s*\{\s*([^,]+),(.*)\}\s*$", b, re.S)
    if not m:
        return b
    kind, key, body = m.groups()
    fields, depth, cur = [], 0, ""
    for ch in body:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        if ch == "," and depth == 0:
            fields.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        fields.append(cur.strip())
    fields = [re.sub(r"\{\s+", "{", re.sub(r"\s+\}", "}", f)) for f in fields if f]
    return f"@{kind}{{{key},\n  " + ",\n  ".join(fields) + "\n}"


def bibtex(doi):
    urls = [
        ("https://api.crossref.org/works/" + urllib.parse.quote(doi) + "/transform/application/x-bibtex", "application/x-bibtex"),
        ("https://doi.org/" + doi, "application/x-bibtex"),
    ]
    for u, acc in urls:
        try:
            b = get(u, acc).strip()
            if b.startswith("@"):
                return tidy_bib(b)
        except Exception as e:
            print(f"  bibtex {doi}: {e}", file=sys.stderr)
    return ""


def find_doi(title):
    """Para feeds sem DOI (Elsevier): procura o título no Crossref."""
    try:
        q = urllib.parse.quote(title)
        d = json.loads(get(f"https://api.crossref.org/works?query.bibliographic={q}&rows=3&select=DOI,title"))
        norm = lambda t: re.sub(r"\W+", "", t).lower()
        for it in d["message"]["items"]:
            if it.get("title") and norm(it["title"][0]) == norm(title):
                return it["DOI"]
    except Exception as e:
        print(f"  find_doi {title[:40]}: {e}", file=sys.stderr)
    return ""


def enrich(path, cache):
    data = json.loads(path.read_text(encoding="utf-8"))
    changed = False
    for p in data.get("picks", []):
        doi = p.get("doi")
        if not doi:
            doi = find_doi(p.get("title", ""))
            if not doi:
                continue
            p["doi"], p["url"] = doi, "https://doi.org/" + doi
            changed = True
        c = cache.setdefault(doi, {})
        if not p.get("resumo"):
            c.setdefault("resumo", abstract(doi))
            if c["resumo"]:
                p["resumo"] = c["resumo"]
                changed = True
        if p.get("bibtex") and tidy_bib(p["bibtex"]) != p["bibtex"]:
            p["bibtex"] = tidy_bib(p["bibtex"])
            changed = True
        if not p.get("bibtex"):
            c.setdefault("bibtex", bibtex(doi))
            if c["bibtex"]:
                p["bibtex"] = c["bibtex"]
                changed = True
    if changed:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    return data


def load_cfg():
    try:
        import yaml
        return yaml.safe_load((ROOT / "feeds.yml").read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def revistas(cutoff):
    """Apaga revistas antigas e gera data/revistas/index.json."""
    rd = ROOT / "data" / "revistas"
    if not rd.exists():
        return
    ed = []
    for f in sorted(rd.glob("*.json")):
        if f.name == "index.json":
            continue
        if f.stem < cutoff:
            f.unlink()
            print(f"revista antiga apagada: {f.name}")
            continue
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        ed.append({"semana": d.get("semana", f.stem), "titulo": d.get("titulo", f.stem),
                   "manchete": d.get("manchete", {}), "arquivo": f"data/revistas/{f.name}"})
    ed.sort(key=lambda w: w["semana"], reverse=True)
    (rd / "index.json").write_text(json.dumps(ed, ensure_ascii=False, indent=1), encoding="utf-8")


def estudos(cutoff):
    """Apaga estudos antigos e gera data/estudos/index.json (só estudos de artigos selecionados)."""
    ed_dir = ROOT / "data" / "estudos"
    if not ed_dir.exists():
        return
    picks = {}
    for f in sorted(ARQ.glob("*.json")):
        if f.name == "index.json":
            continue
        try:
            for p in json.loads(f.read_text(encoding="utf-8")).get("picks", []):
                picks[p["id"]] = p
        except Exception:
            pass
    out = []
    for f in sorted(ed_dir.glob("*.json")):
        if f.name == "index.json":
            continue
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        if d.get("semana", "") < cutoff:
            f.unlink()
            print(f"estudo antigo apagado: {f.name}")
            continue
        p = picks.get(d.get("id"))
        if not p:
            continue
        out.append({"id": p["id"], "slug": f.stem, "arquivo": f.name, "semana": d.get("semana", ""),
                    "title": p.get("title", ""), "authors": p.get("authors", ""), "journal": p.get("journal", ""),
                    "url": p.get("url", ""), "tema": p.get("tema", ""), "tema_en": p.get("tema_en", ""),
                    "fonte": d.get("fonte", {})})
    out.sort(key=lambda e: (e["semana"], e["slug"]), reverse=True)
    (ed_dir / "index.json").write_text(json.dumps({"estudos": out}, ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    cache = {}
    weeks = []
    keep_days = load_cfg().get("dias_selecoes", 180)
    cutoff = (dt.date.today() - dt.timedelta(days=keep_days)).isoformat()
    for f in sorted(ARQ.glob("*.json")):
        if f.name == "index.json":
            continue
        if f.stem < cutoff:
            f.unlink()
            print(f"seleção antiga apagada: {f.name}")
            continue
        d = enrich(f, cache)
        weeks.append({"semana": d.get("semana", f.stem), "titulo": d.get("titulo", f.stem),
                      "arquivo": f"data/selecoes/{f.name}", "n": len(d.get("picks", []))})
    if SEL.exists():
        enrich(SEL, cache)
    weeks.sort(key=lambda w: w["semana"], reverse=True)
    revistas(cutoff)
    estudos(cutoff)
    (ARQ / "index.json").write_text(json.dumps(weeks, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = sum(1 for c in cache.values() if c.get("resumo"))
    bb = sum(1 for c in cache.values() if c.get("bibtex"))
    print(f"{len(cache)} artigos consultados: {ok} com resumo, {bb} com BibTeX; {len(weeks)} semanas no arquivo")


if __name__ == "__main__":
    main()
