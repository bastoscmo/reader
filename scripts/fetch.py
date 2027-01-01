#!/usr/bin/env python3
"""Baixa os feeds de feeds.yml, pontua pelos temas e grava data/articles.json.

Aceita RSS 1.0 (APS), RSS 2.0 (ACS, Elsevier, RSC, Wiley, arXiv) e Atom.
Mantém os artigos já coletados até completarem `dias` dias.
"""
import datetime as dt
import email.utils
import html
import json
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "articles.json"
UA = "reader-feed-aggregator/1.0 (+https://github.com/bastoscmo/reader)"


def local(tag):
    return tag.rsplit("}", 1)[-1]


def child(el, *names):
    for c in el:
        if local(c.tag) in names:
            t = "".join(c.itertext()).strip()
            if t:
                return t
    for c in el:
        if local(c.tag) == "link" and "link" in names and c.get("href"):
            return c.get("href")
    return ""


def children(el, name):
    return [(c.text or "").strip() for c in el if local(c.tag) == name and (c.text or "").strip()]


def strip_html(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def tidy_tex(s):
    s = re.sub(r"\\(mathrm|mathit|text|mathbf|mathcal)\{([^{}]*)\}", r"\2", s)
    sub = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
    s = re.sub(r"_\{([^{}]*)\}", lambda m: m.group(1).translate(sub), s)
    s = re.sub(r"\^\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-zA-Z]+", "", s)
    return re.sub(r"\s+", " ", s.replace("$", "").replace("{", "").replace("}", "").replace("\\", "")).strip()


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        return dt.date.fromisoformat(s[:10])
    except ValueError:
        pass
    try:
        return email.utils.parsedate_to_datetime(s).date()
    except (TypeError, ValueError):
        return None


def doi_from(link, ident):
    m = re.search(r"10\.\d{4,9}/[^\s\"<>?#]+", link + " " + ident)
    if m:
        return m.group(0).rstrip(".")
    m = re.search(r"arxiv\.org/abs/([\w.\-/]+?)(v\d+)?$", link)
    if m:
        return "10.48550/arXiv." + m.group(1)
    m = re.search(r"pubs\.rsc\.org/.*/ArticleLanding/\d{4}/\w+/(\w+)", link, re.I)
    if m:
        return "10.1039/" + m.group(1).upper()
    m = re.search(r"nature\.com/articles/([\w.-]+)", link)
    if m:
        return "10.1038/" + m.group(1)
    return ""


def parse_feed(xml_bytes, nome, editora=""):
    root = ET.fromstring(xml_bytes)
    items = [e for e in root.iter() if local(e.tag) in ("item", "entry")]
    out = []
    for it in items:
        if "replace" in child(it, "announce_type"):  # arXiv: versão revisada, não é novidade
            continue
        title = tidy_tex(strip_html(child(it, "title")))
        link = child(it, "link", "id")
        doi = child(it, "doi")
        if not doi:
            doi = doi_from(link, child(it, "identifier"))
        authors = children(it, "creator") or [child(a, "name") for a in it if local(a.tag) == "author"]
        authors = ", ".join(a for a in authors if a)
        desc = strip_html(child(it, "encoded", "description", "summary", "content"))
        # Elsevier: "Publication date: ... Source: ... Author(s): A, B"
        m = re.search(r"Author\(s\):\s*(.+)$", desc)
        if m and not authors:
            authors = m.group(1).strip()
            desc = desc[:m.start()]
        desc = re.sub(r"Publication date:.*?(?=Source:|$)", "", desc)
        desc = re.sub(r"Source:\s*[^.]*?(?=\s{2,}|$)", "", desc).strip()
        desc = re.sub(r"^Author\(s\):\s*", "", desc)
        desc = re.sub(r"^arXiv:\S+\s+Announce Type:\s*\S+\s+Abstract:\s*", "", desc)  # arXiv
        desc = re.sub(r"^.{0,80}?Published online: [^;]{0,40}; doi:\S+\s*", "", desc)  # Nature
        if authors and desc.startswith(authors):
            desc = desc[len(authors):]
        desc = re.sub(r"\[Image credit[^\]]*\]", "", desc)
        desc = re.split(r"\[Phys\. Rev\. [^\]]*\]\s*Published", desc)[0]
        desc = tidy_tex(desc)
        date = parse_date(child(it, "date", "publicationDate", "pubDate", "published", "updated", "coverDate"))
        if not title:
            continue
        date = date or dt.date.today()
        out.append({
            "id": doi or link,
            "doi": doi,
            "title": title,
            "authors": authors,
            "abstract": desc[:900],
            "journal": nome,
            "editora": editora,
            "date": date.isoformat(),
            "url": link if (not doi or doi.startswith("10.48550/")) else f"https://doi.org/{doi}",
        })
    return out


def from_crossref(issn, nome, editora, days=10, prefixo=None):
    """Busca por ISSN (revistas) ou por prefixo de DOI (servidores de pré-prints, como o ChemRxiv)."""
    since = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    fonte, tipo, n = (f"prefixes/{prefixo}", "posted-content", 1000) if prefixo else (f"journals/{issn}", "journal-article", 400)
    url = (f"https://api.crossref.org/{fonte}/works?filter=from-created-date:{since},type:{tipo}"
           f"&sort=created&order=desc&rows={n}&select=DOI,title,author,abstract,created,published-online")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        items = json.loads(r.read())["message"]["items"]
    out = []
    for it in items:
        title = tidy_tex(strip_html(" ".join(it.get("title") or [])))
        if not title:
            continue
        if prefixo and re.search(r"[/-]v([2-9]|\d\d+)$", it["DOI"]):  # pré-print: versão revisada, não é novidade
            continue
        au = [" ".join(x for x in (a.get("given"), a.get("family")) if x) or a.get("name", "") for a in it.get("author", [])]
        au = [a for a in au if a]
        authors = ", ".join(au[:-1]) + (" and " if len(au) > 1 else "") + au[-1] if au else ""
        abstract = re.sub(r"^(Abstract|ABSTRACT)\s*", "", tidy_tex(strip_html(re.sub(r"<jats:title>.*?</jats:title>", " ", it.get("abstract", "")))))
        parts = (it.get("published-online") or it.get("created") or {}).get("date-parts", [[None]])[0]
        try:
            date = dt.date(*[int(x) for x in parts[:3]]) if len(parts) >= 3 else dt.date.fromisoformat(it["created"]["date-time"][:10])
        except Exception:
            date = dt.date.today()
        doi = it["DOI"]
        out.append({"id": doi, "doi": doi, "title": title, "authors": authors, "abstract": abstract[:900],
                    "journal": nome, "editora": editora, "date": date.isoformat(), "url": f"https://doi.org/{doi}"})
    return out


def score(art, temas, experimental=None):
    text = f"{art['title']} {art['abstract']}"
    total, tags = 0, []
    for t in temas:
        if any(re.search(p, text, re.I) for p in t["termos"]):
            total += t["peso"]
            tags.append(t["nome"])
    if tags and experimental and any(re.search(p, text, re.I) for p in experimental["termos"]):
        total += experimental["peso"]
    return total, tags


def main():
    cfg = yaml.safe_load((ROOT / "feeds.yml").read_text(encoding="utf-8"))
    dias, minimo = cfg.get("dias", 21), cfg.get("minimo", 0)
    cutoff = (dt.date.today() - dt.timedelta(days=dias)).isoformat()

    old = {}
    if OUT.exists():
        for a in json.loads(OUT.read_text(encoding="utf-8")).get("articles", []):
            old[a["id"]] = a

    status, fresh = [], {}
    for f in cfg["feeds"]:
        try:
            via, arts, err = "rss", None, None
            if f.get("url"):
                try:
                    req = urllib.request.Request(f["url"], headers={"User-Agent": UA})
                    with urllib.request.urlopen(req, timeout=60) as r:
                        raw = r.read()
                    arts = parse_feed(raw, f["nome"], f.get("editora", ""))
                    if not arts:
                        print(f"vazio: {f['nome']}: {len(raw)} bytes: {raw[:600]!r}", file=sys.stderr)
                except Exception as e:
                    err = e
            if arts is None and (f.get("issn") or f.get("prefixo")):
                via = "crossref"
                arts = from_crossref(f.get("issn"), f["nome"], f.get("editora", ""), prefixo=f.get("prefixo"))
            if arts is None:
                raise err or ValueError("sem url nem issn")
            status.append({"nome": f["nome"], "ok": True, "itens": len(arts), "via": via})
            for a in arts:
                fresh[a["id"]] = a
        except Exception as e:  # um feed fora do ar não derruba os outros
            status.append({"nome": f["nome"], "ok": False, "erro": str(e)[:200]})
            print(f"falhou: {f['nome']}: {e}", file=sys.stderr)

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    for k, a in fresh.items():
        a["seen"] = old.get(k, {}).get("seen", now)  # quando o artigo entrou na página
    merged = {**old, **fresh}
    excluir = cfg.get("excluir", [])
    mins = {f["nome"]: f.get("minimo", minimo) for f in cfg["feeds"]}
    keep = []
    for a in merged.values():
        if a["date"] < cutoff or any(re.search(p, a["title"], re.I) for p in excluir):
            continue
        a["score"], a["tags"] = score(a, cfg["temas"], cfg.get("experimental"))
        if a["score"] >= mins.get(a["journal"], minimo):
            keep.append(a)
    keep.sort(key=lambda a: (a["date"], a["score"]), reverse=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "updated": now,
        "feeds": status,
        "articles": keep,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(keep)} artigos gravados; feeds: {sum(s['ok'] for s in status)}/{len(status)} ok")
    if not any(s["ok"] for s in status):
        sys.exit(1)


if __name__ == "__main__":
    main()
