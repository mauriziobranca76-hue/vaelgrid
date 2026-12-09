#!/usr/bin/env python3
"""Aggiunge varianti agli oggetti dei pacchetti grafici già creati (Forgotten Adventures e 2-Minute Tabletop),
senza rifare i pacchetti e senza toccare index.html.

- Forgotten Adventures: per gli oggetti più usati cerca nello zip con regole più larghe (colori e modelli simili).
- 2-Minute Tabletop: riusa le regole di pacchetto_2mt.py, ma prende fino a VARIANTI file invece di 1-3.
Un oggetto viene aggiornato solo se le varianti trovate sono più di quelle che ha già.
Aggiorna i pacchetti in risorse/pacchetti e le copie installate nell'app desktop, se ci sono.

Uso: python3 -I risorse/varianti.py   (dalla cartella mappe)
"""
import ast, base64, io, json, re, zipfile
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent / "asset-scaricati"
INST = Path.home() / ".config" / "Tavolo GdR" / "pacchetti"
PAC = {"fa": (BASE / "pacchetti" / "forgotten-adventures.json", INST / "forgotten-adventures-core-mapmaking-pack.json"),
       "2mt": (BASE / "pacchetti" / "2-minute-tabletop.json", INST / "2-minute-tabletop.json")}
PX, DPI, VARIANTI = 64, 300, 6

# Forgotten Adventures: chiave senza @gioco -> regex più larga (legni scuri e rossi, misure fisse)
FA_PIU = {
    "sedia": r"Chairs/Chair_Wood_(Red|Dark|Walnut)_[A-Z]_1x1",
    "tavolo": r"Table_Round_Wood_(Dark|Red|Walnut)_[A-Z]1?_1x1",
    "letto": r"Single_Beds/Single_Bed_(Green|Red|Blue|Purple)_(Dark|Walnut|Red)_[A-Z]_AA_2x2",
    "scaffale": r"Shelves/.*Shelf_Wood_(Dark|Walnut|Red)_[A-Z]_2x1",
    "libreria": r"Bookshelf_Wood_(Dark|Walnut|Red)_[A-Z]1?_2x1",
    "cassa": r"Crates/Crate_Wood_(Red|Dark|Light|Walnut)_[A-Z]_1x1",
    "barili": r"Barrels/Barrel_Wood_(Red|Dark)_[A-Z]_1x1",
    "barile": r"Barrels/Barrel_Wood_(Walnut|Light)_[A-Z]_1x1",
    "panchina": r"Benches/Bench_Wood_(Red|Dark|Walnut)_[A-Z]1_2x1",
    "scrigno": r"Chests/Chest_Wood_(Red|Dark|Walnut)_[A-Z]_1x1",
    "candele": r"Arranged_Candles/Candles_(Red|White|Yellow)_Arranged_[A-Z]1_1x1",
    "statua": r"Statues/Statue_Stone_Slate_[A-Za-z_]+_2x2",
    "spade": r"Weapon_Rack_Wood_(Walnut|Red|Dark)_[A-Z][0-9]_1x2",
    "sgabello": r"Stools/Stool_(Fabric_[A-Za-z]+|Wood_(Red|Dark))_[A-Z]1?_1x1",
    "legna": r"Firewood/Firewood_Wood_(Red|Dark|Walnut)_[A-Z]_1x1",
    "lanterna": r"Lanterns/Lantern_Metal_(Gray|Black|Brass)_[A-Z]1_1x1",
}

def webp(im, q=80):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

def scegli(lista, rx, n):
    r = re.compile(rx); m = sorted(x for x in lista if r.search(x))
    return m[::max(1, len(m) // n)][:n] if m else []

zf = zipfile.ZipFile(ROOT / "fa" / "Core_Mapmaking_Pack_Webp_v1.05.zip")
NOMI_FA = sorted(n for n in zf.namelist() if n.endswith(".webp"))
def sprite_fa(nome):
    g = re.search(r"_(\d+)x(\d+)(_[A-Za-z]+)?\.webp$", nome)
    im = Image.open(io.BytesIO(zf.read(nome))).convert("RGBA")
    w, h = (int(g.group(1)), int(g.group(2))) if g else (max(1, round(im.width / 200)), max(1, round(im.height / 200)))
    tw, th = w * PX, h * PX
    if max(tw, th) > 4 * PX: s = 4 * PX / max(tw, th); tw, th = int(tw * s), int(th * s)
    return {"s": webp(im.resize((tw, th), Image.LANCZOS)), "w": w, "h": h}

SRC_2MT = ROOT / "2mt"
FILE_2MT = sorted(str(p.relative_to(SRC_2MT)) for p in SRC_2MT.rglob("*")
                  if p.suffix.lower() == ".png" and ("300 DPI" in str(p) or p.parent.name == "Cyberpunk Cars"))
def sprite_2mt(f, maxpx=4 * PX):
    im = Image.open(SRC_2MT / f).convert("RGBA")
    bb = im.getbbox()
    if bb: im = im.crop(bb)
    g = re.search(r" - (\d+)x(\d+)\.png$", f)
    w, h = (int(g.group(1)), int(g.group(2))) if g else (im.width / DPI, im.height / DPI)
    if g and im.width < im.height and w > h: w, h = h, w
    tw, th = max(1, round(w * PX)), max(1, round(h * PX))
    if max(tw, th) > maxpx: s = maxpx / max(tw, th); tw, th = max(1, int(tw * s)), max(1, int(th * s))
    return {"s": webp(im.resize((tw, th), Image.LANCZOS)), "w": round(w, 2), "h": round(h, 2)}

# le regole di pacchetto_2mt.py: solo le costanti e il dizionario SPRITE (assegnazioni semplici, nessun codice eseguito)
albero = ast.parse((BASE / "pacchetto_2mt.py").read_text(encoding="utf-8"))
amb = {}
for nodo in albero.body:
    if isinstance(nodo, ast.Assign) and all(isinstance(t, (ast.Name, ast.Tuple)) for t in nodo.targets):
        nomi = [n.id for t in nodo.targets for n in (t.elts if isinstance(t, ast.Tuple) else [t])]
        if set(nomi) <= {"CP", "SP", "JP", "OLD", "SF", "CS", "JF", "N9", "FU", "SPRITE"}:
            exec(compile(ast.Module([nodo], []), "pacchetto_2mt", "exec"), {"__builtins__": {}}, amb)
SPRITE_2MT = amb["SPRITE"]

def aggiorna(chi, nuove):
    for f in PAC[chi]:
        if not f.exists(): continue
        d = json.loads(f.read_text(encoding="utf-8")); n = 0
        for k, v in nuove.items():
            vecchio = d["spr"].get(k)
            if vecchio and len(v["v"]) > len(vecchio["v"]):
                d["spr"][k] = {"v": v["v"], "g": vecchio.get("g")}; n += 1
        f.write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
        print(f"Aggiornato {f} ({n} oggetti, {f.stat().st_size // 1024} KB)")

fa = {}
for k, rx in FA_PIU.items():
    fs = scegli(NOMI_FA, rx, VARIANTI)
    if len(fs) > 1: fa[k] = {"v": [sprite_fa(x) for x in fs]}; print("FA", k, len(fs))
mt = {}
for k, voci in SPRITE_2MT.items():
    for rx, n, giochi in voci:
        fs = scegli(FILE_2MT, rx, max(n, VARIANTI))
        if len(fs) <= n: continue
        v = [sprite_2mt(x) for x in fs]
        for g in giochi: mt[f"{k}@{g}"] = {"v": v}
        print("2MT", k, giochi, len(fs))
aggiorna("fa", fa)
aggiorna("2mt", mt)
