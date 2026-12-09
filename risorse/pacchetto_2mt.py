#!/usr/bin/env python3
"""Crea il pacchetto grafico di Vaelgrid dagli asset di 2-Minute Tabletop (CC BY-NC 4.0).

Gli zip vanno scaricati dal sito (2minutetabletop.com) ed estratti in asset-scaricati/2mt/<nome pacchetto>/.
Uso: python3 -I risorse/pacchetto_2mt.py  ->  risorse/pacchetti/2-minute-tabletop.json
Il pacchetto creato è per uso personale: non va ridistribuito.
"""
import base64, io, json, re
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
SRC = BASE.parent.parent / "asset-scaricati" / "2mt"
OUT = BASE / "pacchetti" / "2-minute-tabletop.json"
PX, PX_TEX, DPI = 64, 128, 300  # pixel per casella in Vaelgrid; gli asset a 300 DPI hanno 300 px per casella

CP, SP, JP, OLD = ["cyberpunk"], ["spaziale"], ["l5r"], ["cthulhu", "vampiri"]
SF = "Sci-Fi Map Assets/"
CS = "Cyberpunk Street Assets/"
JF = "Japanese Furniture Map Assets/"
N9 = "1900s Misc. Map Assets/"
FU = "Furniture Map Assets/"
# chiave Vaelgrid: [(regex sul percorso, quante varianti, giochi)]
SPRITE = {
    "scrivania": [(SF + r".*/Work Desk [A-G]\.png", 3, CP + SP), (N9 + r".*/Table - Desk \d", 2, OLD)],
    "tavolo": [(SF + r".*/Table [A-E]\.png", 2, CP + SP), (JF + r".*/Table( \d+)?\.png", 2, JP), (N9 + r".*/Table \d+\.png", 2, OLD)],
    "sedia": [(SF + r".*/Chair [A-Z]\.png", 2, CP + SP), (JF + r".*/Cushion", 2, JP), (N9 + r".*/Chair \d", 2, OLD)],
    "sedia_ufficio": [(SF + r".*/Chair [A-Z]\.png", 2, CP + SP)],
    "sgabello": [(SF + r".*/Chair - Stool", 1, CP + SP), (JF + r".*/Cushion", 1, JP), (N9 + r".*/Chair - Stool", 1, OLD)],
    "divano": [(SF + r".*/Chair - Couch", 1, CP + SP), (N9 + r".*/Chair - Couch", 2, OLD)],
    "trono": [(JF + r".*/Seat", 1, JP), (N9 + r".*/Chair - Armchair", 2, OLD)],
    "letto": [(SF + r".*/Bed", 1, CP + SP), (JF + r".*/Futon bed\.png", 1, JP), (FU + r".*/Bed - Pattern \d", 2, OLD)],
    "giaciglio": [(CS + r".*/Bedding - Mattress", 2, CP), (JF + r".*/Futon matress", 2, JP), (FU + r".*/Bed - Discarded mattress", 1, OLD)],
    "scaffale": [(SF + r".*/Shelving", 2, CP + SP), (JF + r".*/Shelves", 2, JP), (N9 + r".*/Shelves - Storage", 2, OLD)],
    "libreria": [(N9 + r".*/Shelves - Bookshelf", 2, OLD)],
    "vaso_fiori": [(CS + r".*/Potted plant \d", 2, CP), (SF + r".*/Planter", 2, SP), (JF + r".*/Bonsai", 2, JP), (N9 + r".*/Plant \d", 2, OLD)],
    "braccio_robot": [(SF + r".*/Robotic Arm - (Large|Small)", 2, CP + SP)],
    "biohazard": [(SF + r".*/Radioactive Canister", 2, CP + SP)],
    "generatore": [(SF + r".*/Tech Apparatus [A-F]\.png", 3, CP + SP)],
    "server": [(SF + r".*/Tech Apparatus [G-L]\.png", 3, CP + SP)],
    "reattore": [(SF + r".*/Engine Reactor", 1, SP)],
    "teletrasporto": [(SF + r".*/Teleportation Gate", 1, SP)],
    "tv": [(CS + r".*/Screen \d - (Red|Yellow)", 2, CP), (SF + r".*/Screen [A-C]", 2, SP)],
    "portatile": [(SF + r".*/Tablet", 2, CP + SP), (N9 + r".*/Typewriter", 1, OLD)],
    "distributore": [(CS + r".*/Vending machine", 3, CP), (SF + r".*/Vending Machine", 2, SP)],
    "muletto": [(SF + r".*/Forklift", 1, CP + SP)],
    "doccia": [(SF + r".*/Bathroom Shower", 1, CP + SP)],
    "container": [(SF + r".*/Cargo [A-Z]?\.png", 2, CP + SP)],
    "cassa": [(CS + r".*/Crates? \d - (Blue|Orange)", 3, CP), (SF + r".*/Crate", 2, SP), (JF + r".*/Boxes", 2, JP), (FU + r".*/Storage - Crate [1-4] - Dark", 2, OLD)],
    "cassa_legno": [(CS + r".*/Wooden pallet", 1, CP), (JF + r".*/Box \d", 1, JP), (FU + r".*/Storage - Crate [5-8]", 1, OLD)],
    "barili": [(CS + r".*/Barrels [12]", 2, CP), (JF + r".*/Barrels", 1, JP), (FU + r".*/Storage - Barrel [1-3] - Dark", 2, OLD)],
    "barile": [(JF + r".*/Barrel \d", 2, JP)],
    "fusto": [(CS + r".*/Barrel 1", 2, CP), (SF + r".*/Canister", 1, SP)],
    "cestino": [(CS + r".*/Trash can", 2, CP)],
    "munizioni": [(SF + r".*/Armament [A-Z]\.png", 1, CP + SP)],
    "fucile_bolt": [(SF + r".*/Armament [A-Z]\.png", 1, SP)],
    "auto": [(r"Cyberpunk Cars/Car - ", 4, CP)],
    "telecamera": [(CS + r".*/Surveilance camera tree", 1, CP)],
    "ramen": [(CS + r".*/Noodle lunch", 1, CP)],
    "barricata": [(CS + r".*/Barrier - Concrete", 2, CP), (SF + r".*/Warped Metal", 2, SP)],
    "mucchio_pietre": [(CS + r".*/Cinder blocks?", 1, CP)],
    "radar": [(CS + r".*/Satelite dish", 1, CP + SP)],
    "lanterna": [(JF + r".*/Paper Lantern", 2, JP), (N9 + r".*/Light - Lamp", 2, OLD)],
    "candele": [(JF + r".*/Paper lamp", 1, JP), (FU + r".*/Light - Candle cluster - Lit", 1, OLD)],
    "altare": [(JF + r".*/Shrine", 1, JP), (N9 + r".*/Ritual Circle - Glowing", 1, ["cthulhu"]), (FU + r".*/Feature - Altar - Gold", 1, ["vampiri"])],
    "tempietto": [(JF + r".*/Shrine", 1, JP)],
    "spade": [(JF + r".*/Weapons - (Sword rack|Katanas|Daisho)", 2, JP)],
    "gong": [(JF + r".*/Taiko drum( - Big)?\.png", 1, JP)],
    "rotolo": [(JF + r".*/Scroll", 1, JP)],
    "pentola": [(JF + r".*/Kettle", 1, JP)],
    "braciere": [(JF + r".*/Cooking pit - Medium", 1, JP)],
    "fuoco": [(JF + r".*/Cooking pit - Small", 1, JP)],
    "incudine": [(JF + r".*/Forge anvil", 1, JP)],
    "statua": [(JF + r".*/Samurai armor rack", 1, JP), (FU + r".*/Feature - Statue", 2, OLD)],
    "sangue": [(JF + r".*/Blood", 2, JP)],
    "bara": [(N9 + r".*/Coffin", 1, OLD)],
    "ossa": [(N9 + r".*/Skeleton", 2, OLD)],
    "teschio": [(FU + r".*/Clutter - Skull - Human", 1, OLD)],
    "vasca": [(N9 + r".*/Bathroom - Bathtub", 1, OLD)],
    "pianoforte": [(FU + r".*/Feature - Piano", 1, OLD)],
    "flebo": [(N9 + r".*/Hospital - Infusion Stand", 1, OLD)],
    "scrigno": [(N9 + r".*/Safe", 1, OLD)],
    "vino": [(N9 + r".*/Liquor Bottle", 2, OLD)],
    "monete": [(N9 + r".*/Jewelry", 2, OLD)],
    "calice": [(N9 + r".*/Cup \d", 1, OLD)],
    "camino": [(FU + r".*/Cooking - Oven fireplace", 1, OLD)],
    "ragnatela_i": [(FU + r".*/Clutter - Webs \d+ - Full", 2, OLD)],
    "libro_maledetto": [(FU + r".*/Clutter - Book pile", 1, OLD)],
}
# pavimenti: chiave di Vaelgrid -> [(regex, giochi)]; il lato in caselle viene dal nome ("- 4x4")
TEXTURE = {
    "met_pannelli": [(r"Sci-Fi Floor Texture - Standard", CP + SP)],
    "met_esag": [(r"Sci-Fi Floor Texture - Exemplar", SP)],
    "met_scuro": [(r"Sci-Fi Floor Texture - Informant", SP)],
    "met_rugg": [(r"Sci-Fi Floor Texture - Steampunk", SP)],
    "parquet": [(N9 + r".*Floorboards A", OLD)],
    "legno_chiaro": [(N9 + r".*Floorboards B", OLD)],
    "legno_rosso": [(N9 + r".*Floorboards C", OLD)],
    "assi": [(r"Medieval Building Map Assets/.*Floorboards B", OLD)],
    "spina": [(N9 + r".*Carpet A", OLD)],
    "marmo_verde": [(N9 + r".*Carpet C", OLD)],
    "marmo_bianco": [(N9 + r".*Tiling A", OLD)],
    "scacchiera": [(N9 + r".*Tiling B", OLD)],
    "rett_scure": [(N9 + r".*Concrete A", OLD)],
}

# solo le versioni a 300 DPI (nelle cartelle "300 DPI" o, per le auto, nella radice del pacchetto)
FILE = sorted(str(p.relative_to(SRC)) for p in SRC.rglob("*")
              if p.suffix.lower() in (".png", ".jpg") and ("300 DPI" in str(p) or p.parent.name == "Cyberpunk Cars"))

def trova(rx, n):
    r = re.compile(rx)
    m = [x for x in FILE if r.search(x)]
    if not m: print("  NESSUNO:", rx); return []
    passo = max(1, len(m) // n)
    return m[::passo][:n]

def webp(im, q=80):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

def sprite(f, maxpx=4 * PX):
    im = Image.open(SRC / f).convert("RGBA")
    bb = im.getbbox()
    if bb: im = im.crop(bb)
    g = re.search(r" - (\d+)x(\d+)\.png$", f)
    w, h = (int(g.group(1)), int(g.group(2))) if g else (im.width / DPI, im.height / DPI)
    if g and im.width < im.height and w > h: w, h = h, w  # il nome dice "2x4" anche per immagini verticali
    tw, th = max(1, round(w * PX)), max(1, round(h * PX))
    if max(tw, th) > maxpx: s = maxpx / max(tw, th); tw, th = max(1, int(tw * s)), max(1, int(th * s))
    return {"s": webp(im.resize((tw, th), Image.LANCZOS)), "w": round(w, 2), "h": round(h, 2)}

spr, tex = {}, {}
for k, voci in SPRITE.items():
    for rx, n, giochi in voci:
        fs = trova(rx, n)
        if not fs: continue
        v = [sprite(f) for f in fs]
        for gk in giochi: spr[f"{k}@{gk}"] = {"v": v, "g": None}
        print(k, giochi, [f.rsplit("/", 1)[1] for f in fs])
for k, voci in TEXTURE.items():
    for rx, giochi in voci:
        fs = trova(rx, 1)
        if not fs: continue
        g = re.search(r" - ([\d.]+)x[\d.]+\.(jpg|png)$", fs[0])
        celle = float(g.group(1)) if g else 4
        im = Image.open(SRC / fs[0]).convert("RGB")
        lato = int(round(celle * PX_TEX))
        t = {"s": webp(im.resize((lato, lato), Image.LANCZOS), 78), "c": celle}
        for gk in giochi: tex[f"{k}@{gk}"] = t
        print("texture", k, giochi, fs[0].rsplit("/", 1)[1])

pacchetto = {"vaelgrid": "pacchetto", "versione": 1, "nome": "2-Minute Tabletop",
             "crediti": "Oggetti e pavimenti per Cyberpunk, fantascienza, L5R, Cthulhu e Vampiri: 2-Minute Tabletop. Licenza CC BY-NC 4.0 (uso non commerciale, con citazione).",
             "link": "https://2minutetabletop.com", "spr": spr, "alberi": {}, "tex": tex}
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(pacchetto, separators=(",", ":")), encoding="utf-8")
print(f"Pacchetto: {OUT} — {len(spr)} oggetti, {len(tex)} texture ({OUT.stat().st_size // 1024} KB)")
