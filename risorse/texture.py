#!/usr/bin/env python3
"""Estrae una piastrella interna dalle texture di Screaming Brain Studios (CC0)
e la inserisce in index.html come immagine base64.

Uso: python3 -I risorse/texture.py   (dalla cartella mappe)
"""
import base64, glob, io, json, re, sys
from pathlib import Path
from PIL import Image, ImageStat

BASE = Path(__file__).resolve().parent
SRC = BASE / "download" / "sbs"
HTML = BASE.parent / "index.html"
TEX = {  # chiave -> file del pacchetto
    "lastre": "Floor-Stone_01", "lastre_viola": "Floor-Stone_03", "lastre_ocra": "Floor-Stone_04",
    "assi": "Floor-Wood_01", "parquet": "Floor-Wood_02", "metallo": "Floor-Metal_01", "metallo_blu": "Floor-Metal_02",
    "terra": "Floor-Dirt_01", "acciottolato": "Wall-Stone_01", "roccia": "Wall-Stone_02",
    "mattoni": "Wall-Brick_03", "roccia_metallo": "Wall-Metal_01", "roccia_terra": "Wall-Dirt_02", "erba": "Floor-Grass_01",
}

def piastrella(nome):
    f = next(iter(glob.glob(str(SRC / "**" / (nome + "-64x64.png")), recursive=True)), None)
    if not f: sys.exit("Texture mancante: " + nome)
    im = Image.open(f).convert("RGB"); cand = []
    for ty in range(im.height // 64):
        for tx in range(im.width // 64):
            t = im.crop((tx*64, ty*64, tx*64+64, ty*64+64)); g = t.convert("L")
            r, gg, b = ImageStat.Stat(t).mean
            if ImageStat.Stat(g).mean[0] < 45 or (r > 200 and b > 200 and gg < 80): continue  # vuote o magenta
            c = ImageStat.Stat(g.crop((16, 16, 48, 48))).mean[0]
            e = min(ImageStat.Stat(g.crop(bx)).mean[0] for bx in [(0,0,64,6),(0,58,64,64),(0,0,6,64),(58,0,64,64)])
            cand.append((abs(c - e), ImageStat.Stat(g).stddev[0], t))
    cand.sort(key=lambda a: (a[0], a[1]))
    buf = io.BytesIO(); cand[0][2].save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

dati = {k: piastrella(v) for k, v in TEX.items()}
blocco = "/*TEXTURE-INIZIO*/\nconst TEXTURE=" + json.dumps(dati, separators=(",", ":")) + ";\n/*TEXTURE-FINE*/"
html = HTML.read_text(encoding="utf-8")
if "/*TEXTURE-INIZIO*/" not in html:
    html = html.replace("/*ICONE-FINE*/", "/*ICONE-FINE*/\n/*TEXTURE-INIZIO*//*TEXTURE-FINE*/", 1)
html = re.sub(r"/\*TEXTURE-INIZIO\*/.*?/\*TEXTURE-FINE\*/", lambda m: blocco, html, flags=re.S)
HTML.write_text(html, encoding="utf-8")
print(f"{len(dati)} texture inserite ({sum(len(v) for v in dati.values())//1024} KB)")
