#!/usr/bin/env python3
"""Aggiunge al pacchetto 2-Minute Tabletop i mobili lunghi per le altre ambientazioni:
banconi e scaffalature fantascientifici (cyberpunk, spaziale) e scaffali giapponesi (Cinque Anelli).

Legge risorse/pacchetti/2-minute-tabletop.json, aggiunge le chiavi e lo riscrive; aggiorna anche la copia
installata nell'app desktop, se c'è.
Uso: python3 -I risorse/arredi_2mt.py   (dalla cartella mappe)
"""
import base64, io, json
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
SRC = BASE.parent.parent / "asset-scaricati" / "2mt"
PAC = BASE / "pacchetti" / "2-minute-tabletop.json"
INSTALLATO = Path.home() / ".config" / "Tavolo GdR" / "pacchetti" / "2-minute-tabletop.json"
PX, DPI = 64, 300
SF = "Sci-Fi Map Assets/Assets - 300 DPI (Print)/"
JF = "Japanese Furniture Map Assets/Assets - 300 DPI/"
# chiave: {gioco: [file]}
MOBILI = {
    "bancone_fa": {g: [SF + "Kitchen Bench A.png"] for g in ("cyberpunk", "spaziale")},
    "tavolata_fa": {g: [SF + "Kitchen Bench B.png"] for g in ("cyberpunk", "spaziale")},
    "libreria_fa": {**{g: [SF + "Shelving A.png", SF + "Shelving B.png"] for g in ("cyberpunk", "spaziale")},
                    "l5r": [JF + "Shelves 1.png", JF + "Shelves 2.png"]},
}

def webp(im, q=80):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

def sprite(f):
    im = Image.open(SRC / f).convert("RGBA")
    bb = im.getbbox()
    if bb: im = im.crop(bb)
    w, h = im.width / DPI, im.height / DPI
    return {"s": webp(im.resize((max(1, round(w * PX)), max(1, round(h * PX))), Image.LANCZOS)), "w": round(w, 2), "h": round(h, 2)}

nuove = {}
for k, per in MOBILI.items():
    for gk, fs in per.items():
        mancano = [f for f in fs if not (SRC / f).exists()]
        if mancano: print("  MANCA:", mancano); continue
        nuove[f"{k}@{gk}"] = {"v": [sprite(f) for f in fs], "g": None}
        print(k, gk, [f.rsplit("/", 1)[1] for f in fs])
for f in (PAC, INSTALLATO):
    if not f.exists(): continue
    d = json.loads(f.read_text(encoding="utf-8")); d["spr"].update(nuove)
    f.write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
    print("Aggiornato:", f)
