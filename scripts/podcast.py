"""Gera o áudio do podcast semanal a partir do roteiro em data/podcast/AAAA-MM-DD.json.

Usa o Kokoro (voz grátis, roda na CPU). Para cada roteiro sem áudio (ou com o texto mudado):
sintetiza fala por fala, grava podcast/AAAA-MM-DD.mp3 e anota no JSON o início de cada fala e
de cada bloco. Mantém só os últimos N episódios (data/podcast/index.json lista os que ficam).
Também gera data/podcast/feed.xml (RSS) para apps de podcast.

Uso: python scripts/podcast.py [--so-indice]
"""
import datetime as dt
import email.utils
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
PD = ROOT / "data" / "podcast"
OUT = ROOT / "podcast"
SITE = "https://bastoscmo.github.io"
AUDIO_URL = SITE + "/reader/podcast/{semana}.mp3"
MANTER = 8
SR = 24000
PAUSA_FALA, PAUSA_BLOCO = 0.35, 1.2


def roteiros():
    return sorted((f for f in PD.glob("*.json") if re.fullmatch(r"\d{4}-\d{2}-\d{2}\.json", f.name)), reverse=True)


def pronuncia():
    import yaml
    regras = yaml.safe_load((ROOT / "scripts" / "pronuncia.yml").read_text(encoding="utf-8")) or {}
    return [(re.compile(k), v) for k, v in regras.items()]


def para_fala(t, regras):
    t = re.sub(r"<[^>]+>", "", t)
    for rx, v in regras:
        t = rx.sub(v, t)
    return t


def assinatura(d):
    """Muda só quando muda o que este episódio fala (texto já com a pronúncia aplicada), a voz ou a velocidade."""
    regras = pronuncia()
    txt = json.dumps([[[f["q"], para_fala(f["t"], regras)] for f in b["falas"]] for b in d["blocos"]], ensure_ascii=False)
    txt += json.dumps({k: v["voz"] for k, v in d["apresentadores"].items()}, sort_keys=True) + str(d.get("velocidade", 1.0))
    return hashlib.sha1(txt.encode()).hexdigest()[:12]


def sintetiza(d, mp3):
    import numpy as np
    import soundfile as sf
    from kokoro import KPipeline
    pipe = KPipeline(lang_code="p")
    regras = pronuncia()
    vozes = {k: v["voz"] for k, v in d["apresentadores"].items()}
    partes, t = [], 0.0
    sil = lambda s: np.zeros(int(SR * s), dtype=np.float32)
    for bi, b in enumerate(d["blocos"]):
        if bi:
            partes.append(sil(PAUSA_BLOCO)); t += PAUSA_BLOCO
        b["ini"] = round(t, 2)
        for f in b["falas"]:
            f["ini"] = round(t, 2)
            audio = [x.audio.numpy() for x in pipe(para_fala(f["t"], regras), voice=vozes[f["q"]], speed=d.get("velocidade", 1.0)) if x.audio is not None]
            a = np.concatenate(audio) if audio else sil(0.2)
            partes.append(a.astype(np.float32)); t += len(a) / SR
            partes.append(sil(PAUSA_FALA)); t += PAUSA_FALA
        print(f"bloco {bi + 1}/{len(d['blocos'])}: {t / 60:.1f} min", flush=True)
    wav = mp3.with_suffix(".wav")
    sf.write(wav, np.concatenate(partes), SR)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-ac", "1", "-b:a", "64k",
                    "-metadata", f"title={d['titulo']}", "-metadata", "artist=Journal club", str(mp3)], check=True)
    wav.unlink()
    return round(t, 1)


def feed(eps):
    itens = []
    for d in eps:
        a = d["audio"]
        pub = email.utils.format_datetime(dt.datetime.fromisoformat(d["semana"] + "T08:00:00-03:00"))
        itens.append(f"""  <item>
   <title>{escape(d['titulo'])}</title>
   <description>{escape(d.get('descricao', ''))}</description>
   <enclosure url="{AUDIO_URL.format(semana=d['semana'])}" length="{a['bytes']}" type="audio/mpeg"/>
   <guid isPermaLink="false">journal-club-podcast-{d['semana']}</guid>
   <pubDate>{pub}</pubDate>
   <link>{SITE}/journal-club/podcast/#{d['semana']}</link>
   <itunes:duration>{int(a['duracao'])}</itunes:duration>
  </item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
 <channel>
  <title>Journal club · Conversa da semana</title>
  <link>{SITE}/journal-club/podcast/</link>
  <language>pt-br</language>
  <description>Conversa semanal sobre os cinco artigos mais relevantes da seleção do Journal club, com a física de base explicada de forma didática. Roteiro e vozes gerados com IA.</description>
  <itunes:category text="Science"/>
  <itunes:explicit>false</itunes:explicit>
{chr(10).join(itens)}
 </channel>
</rss>
"""
    (PD / "feed.xml").write_text(xml, encoding="utf-8")


def main():
    so_indice = "--so-indice" in sys.argv
    OUT.mkdir(exist_ok=True)
    todos = roteiros()
    for f in todos[MANTER:]:
        f.unlink()
        print(f"episódio antigo apagado: {f.name}")
    eps = []
    for f in todos[:MANTER]:
        d = json.loads(f.read_text(encoding="utf-8"))
        h = assinatura(d)
        mp3 = OUT / f"{d['semana']}.mp3"
        if not so_indice and d.get("audio", {}).get("hash") != h:
            print(f"gerando {mp3.name}…", flush=True)
            dur = sintetiza(d, mp3)
            d["audio"] = {"arquivo": f"podcast/{mp3.name}", "duracao": dur, "bytes": mp3.stat().st_size, "hash": h}
            f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        if d.get("audio"):
            eps.append(d)
    idx = [{"semana": d["semana"], "titulo": d["titulo"], "episodio": d.get("episodio"), "descricao": d.get("descricao", ""),
            "duracao": d["audio"]["duracao"], "arquivo": f"data/podcast/{d['semana']}.json", "audio": d["audio"]["arquivo"]} for d in eps]
    (PD / "index.json").write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
    feed(eps)
    print(f"{len(eps)} episódios no índice")


if __name__ == "__main__":
    main()
