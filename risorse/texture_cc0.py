#!/usr/bin/env python3
"""Aggiunge a index.html altre texture CC0 di ambientCG (tetti giapponesi, tatami...).

Le unisce al blocco /*FA-INIZIO*/ ... /*FA-FINE*/ senza toccare le texture già presenti.
Leggero filtro "dipinto": meno dettaglio fotografico, colori un po' più spenti.

Uso: python3 -I risorse/texture_cc0.py   (dalla cartella mappe)
Sorgenti: ../asset-scaricati/ambientcg/colore/<Materiale>_1K-JPG_Color.jpg
"""
import base64, io, json, re
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

BASE = Path(__file__).resolve().parent
HTML = BASE.parent / "index.html"
ACG = BASE.parent.parent / "asset-scaricati" / "ambientcg" / "colore"
PX_TEX = 128  # pixel per casella, come in asset_fa.py

# chiave: (materiale, caselle coperte da un'immagine, saturazione, luminosità)
NUOVE = {
    "tetto_kawara": ("RoofingTiles010", 1.3, 0.55, 0.95),   # coppi grigi, file dal colmo alla gronda
    "tetto_kawara_s": ("RoofingTiles009", 1.3, 0.6, 1.05),  # coppi scuri
    "tetto_kawara_m": ("RoofingTiles007", 1.3, 0.75, 1.0),  # coppi bruni (autunno)
    "tatami": ("Tatami005", 1.6, 0.6, 0.92),                # stuoie con i bordi scuri
    "tetto_squame": ("RoofingTiles001", 1.4, 0.7, 1.0),     # ardesia a squame (gotico)
    "tetto_squame_v": ("RoofingTiles005", 1.4, 0.7, 1.0),   # squame con muschio
    "tetto_coppi": ("RoofingTiles008", 1.3, 0.75, 1.05),    # coppi rossi anneriti
    "tetto_ondulata": ("CorrugatedSteel009", 1.6, 0.7, 1.0),  # lamiera ondulata
    "assi_scure": ("Planks023A", 1.6, 0.8, 1.0),            # assi scure (veranda giapponese)
    "acciottolato@cthulhu": ("PavingStones138", 1.6, 0.6, 0.85),  # ciottoli con il muschio
}

def webp(im, q=80):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

def dipinto(im, sat, lum):
    im = im.filter(ImageFilter.SMOOTH_MORE).filter(ImageFilter.ModeFilter(3))
    im = ImageEnhance.Color(im).enhance(sat)
    return ImageEnhance.Brightness(im).enhance(lum)

html = HTML.read_text(encoding="utf-8")
m = re.search(r"/\*FA-INIZIO\*/\nconst FA_BASE=(.*?);\n/\*FA-FINE\*/", html, re.S)
if not m: raise SystemExit("Blocco FA_BASE non trovato in index.html")
dati = json.loads(m.group(1))
for k, (mat, celle, sat, lum) in NUOVE.items():
    f = ACG / f"{mat}_1K-JPG_Color.jpg"
    if not f.exists(): raise SystemExit("Manca " + str(f))
    lato = int(round(celle * PX_TEX))
    im = dipinto(Image.open(f).convert("RGB"), sat, lum).resize((lato, lato), Image.LANCZOS)
    dati["tex"][k] = {"s": webp(im), "c": celle}
    print(k, mat, f"{len(dati['tex'][k]['s']) // 1024} KB")
blocco = "/*FA-INIZIO*/\nconst FA_BASE=" + json.dumps(dati, separators=(",", ":")) + ";\n/*FA-FINE*/"
HTML.write_text(html[:m.start()] + blocco + html[m.end():], encoding="utf-8")
print(f"FA_BASE: {len(dati['tex'])} texture")
