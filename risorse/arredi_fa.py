#!/usr/bin/env python3
"""Aggiunge al pacchetto Forgotten Adventures i mobili lunghi dipinti (banconi, tavolate, panche,
librerie) e i tavoli tondi con le sedie, nel legno adatto a ogni gioco.

Non rifà il resto del pacchetto: legge risorse/pacchetti/forgotten-adventures.json, aggiunge le chiavi
e lo riscrive. Se l'app desktop ha già il pacchetto installato, aggiorna anche quella copia.

Uso: python3 -I risorse/arredi_fa.py   (dalla cartella mappe)
"""
import base64, io, json, re, zipfile
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
ZIP = BASE.parent.parent / "asset-scaricati" / "fa" / "Core_Mapmaking_Pack_Webp_v1.05.zip"
PAC = BASE / "pacchetti" / "forgotten-adventures.json"
INSTALLATO = Path.home() / ".config" / "Tavolo GdR" / "pacchetti" / "forgotten-adventures-core-mapmaking-pack.json"
PX = 64  # pixel per casella, come in asset_fa.py

# legno per gioco: (banconi, tavoli e panche, tavoli tondi con le sedie)
LEGNO = {"fantasy": ("Red", "Red", "Dark"), "l5r": ("Light", "Light", "Light"),
         "vampiri": ("Dark", "Dark", "Dark"), "cthulhu": ("Walnut", "Walnut", "Ashen")}
# chiave: (modello del nome con {c} = colore, indice del legno, quante varianti)
MOBILI = {
    "bancone_fa": (r"Bars_and_Counters/Bar_Wood_{c}_A1_5x1\.webp", 0, 1),         # pezzo di bancone, il capo sinistro sfumato
    "sgabello": (r"Stools/Stool_Wood_{c}_A_1x1\.webp", 0, 1),                    # sgabelli tondi di legno
    "tavolata_fa": (r"Rectangle_Tables/Table_Rectangle_Wood_{c}_[E-K]_2x1\.webp", 1, 4),
    "panca_fa": (r"Benches/Bench_Wood_{c}_[AB]1_2x1\.webp", 1, 2),
    "libreria_fa": (r"Bookshelves/Bookcase_Wood_{c}_[AB]1?_2x1\.webp", 1, 2),
    "tavolo_sedie": (r"Arranged_Tables_with_Chairs/Table_Round_Arrangement_Wood_{c}_Filled_[A-C]1_2x2\.webp", 2, 3),
}

# camini e scale: modello per gioco (anche cyberpunk e spaziale per le scale di metallo)
PER_GIOCO = {
    "camino": ({"fantasy": r"Fireplaces/Fireplace_(Filled_A1|Chimneyless_Stone_Slate_A1_Wood_Dark)_1x2\.webp",
                "vampiri": r"Fireplaces/Fireplace_(Filled_A1|Chimneyless_Stone_Slate_B1_Wood_Dark)_1x2\.webp",
                "cthulhu": r"Fireplaces/Fireplace_(Filled_A1|Chimneyless_Stone_Earthy_A1_Wood_Dark)_1x2\.webp"}, 2),
    "scale_fa": ({"fantasy": r"/Stairs_Stone_Slate_B_1x2\.webp", "l5r": r"/Stairs_Wood_Light_B_1x2\.webp",
                  "vampiri": r"/Stairs_Stone_Slate_B_1x2\.webp", "cthulhu": r"/Stairs_Wood_Walnut_B_1x2\.webp",
                  "cyberpunk": r"/Stairs_Metal_Gray_B_1x2\.webp", "spaziale": r"/Stairs_Metal_Rusty_B_1x2\.webp"}, 1),
    "scale_legno": ({g: r"/Stairs_Wood_%s_B_1x2\.webp" % c for g, c in
                     {"fantasy": "Red", "l5r": "Light", "vampiri": "Dark", "cthulhu": "Walnut"}.items()}, 1),
}

zf = zipfile.ZipFile(ZIP)
nomi = sorted(n for n in zf.namelist() if n.endswith(".webp"))

def webp(im, q=80):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

def sprite(nome):
    w, h = map(int, re.search(r"_(\d+)x(\d+)\.webp$", nome).groups())
    im = Image.open(io.BytesIO(zf.read(nome))).convert("RGBA").resize((w * PX, h * PX), Image.LANCZOS)
    return {"s": webp(im), "w": w, "h": h}

dati = json.loads(PAC.read_text(encoding="utf-8"))
for k, (modello, i, n) in MOBILI.items():
    for gk, legni in LEGNO.items():
        r = re.compile(modello.format(c=legni[i]))
        fs = [x for x in nomi if r.search(x)]
        if not fs: print("  NESSUNO:", k, gk); continue
        passo = max(1, len(fs) // n); fs = fs[::passo][:n]
        dati["spr"][f"{k}@{gk}"] = {"v": [sprite(f) for f in fs], "g": None}
        print(k, gk, [f.rsplit("/", 1)[1] for f in fs])
for k, (modelli, n) in PER_GIOCO.items():
    for gk, modello in modelli.items():
        r = re.compile(modello); fs = [x for x in nomi if r.search(x)][:n]
        if not fs: print("  NESSUNO:", k, gk); continue
        dati["spr"][f"{k}@{gk}"] = {"v": [sprite(f) for f in fs], "g": None}
        print(k, gk, [f.rsplit("/", 1)[1] for f in fs])
testo = json.dumps(dati, separators=(",", ":"))
PAC.write_text(testo, encoding="utf-8")
print(f"Pacchetto: {PAC} ({PAC.stat().st_size // 1024} KB)")
if INSTALLATO.exists():
    inst = json.loads(INSTALLATO.read_text(encoding="utf-8"))
    inst["spr"].update({k: v for k, v in dati["spr"].items() if "@" in k and k.split("@")[0] in MOBILI or k.split("@")[0] in PER_GIOCO})
    INSTALLATO.write_text(json.dumps(inst, separators=(",", ":")), encoding="utf-8")
    print("Aggiornato anche il pacchetto installato:", INSTALLATO)
