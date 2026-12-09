#!/usr/bin/env python3
"""Dà un'immagine dipinta agli oggetti che nelle ambientazioni non fantasy erano disegnati come icone piatte
(lampioni, auto, poltrone, lampade, panchine, filo spinato, tende...), negli interni e negli esterni.

- Forgotten Adventures (zip in asset-scaricati/fa): aggiunge le chiavi a risorse/pacchetti/forgotten-adventures.json
- 2-Minute Tabletop (asset-scaricati/2mt): aggiunge le chiavi a risorse/pacchetti/2-minute-tabletop.json
- COPIE: riusa per un gioco l'immagine che un pacchetto ha già per un altro (es. le auto cyberpunk per Vampiri).
Aggiorna anche le copie installate nell'app desktop, se ci sono.

Uso: python3 -I risorse/sprite_ambienti.py   (dalla cartella mappe)
"""
import base64, io, json, re, zipfile
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent.parent / "asset-scaricati"
FA_ZIP = ROOT / "fa" / "Core_Mapmaking_Pack_Webp_v1.05.zip"
SRC_2MT = ROOT / "2mt"
INST = Path.home() / ".config" / "Tavolo GdR" / "pacchetti"
PAC = {"fa": (BASE / "pacchetti" / "forgotten-adventures.json", INST / "forgotten-adventures-core-mapmaking-pack.json"),
       "2mt": (BASE / "pacchetti" / "2-minute-tabletop.json", INST / "2-minute-tabletop.json")}
PX, DPI = 64, 300
TUTTI = ["fantasy", "l5r", "vampiri", "cthulhu", "cyberpunk", "spaziale"]
ANTICHI = ["fantasy", "l5r", "vampiri", "cthulhu"]
FUTURO = ["cyberpunk", "spaziale"]

# Forgotten Adventures: chiave -> [(regex sul percorso, quante varianti, giochi)]
FA = {
    "lampione": [(r"Lamp_Posts/Lamp_Pillar_Stone_Earthy_[A-C]_Gray_1x1", 3, ["vampiri", "cthulhu"])],
    "poltrona": [(r"Armchairs/Armchair_Fabric_Green_Wood_Dark_[C-F]1_1x1", 2, ["fantasy", "l5r"]),
                 (r"Armchairs/Armchair_Fabric_Red_Wood_Dark_[C-F]1_1x1", 2, ["vampiri"]),
                 (r"Armchairs/Armchair_Fabric_Green_Wood_Walnut_[C-F]1_1x1", 2, ["cthulhu"]),
                 (r"Armchairs/Armchair_Fabric_Black_Wood_Dark_[C-F]1_1x1", 2, FUTURO)],
    "filo_spinato": [(r"Barbwire/Barbwire_Metal_Gray_[A-C][0-9]_1x1", 3, TUTTI)],
    "tenda": [(r"Arranged_Tent_Canvas/Arranged_Tent_Canvas_Cloth_Olive", 1, FUTURO)],
    "uovo_alieno": [(r"Eggs/Egg_Huge_Teal_(Cracked_)?[A-C]1_1x1", 3, ["spaziale"]),
                    (r"Eggs/Egg_Huge_Black_(Cracked_)?[A-C]1_1x1", 3, ["cthulhu", "fantasy"])],
    "canne": [(r"Cattails/Cattail_Brown_A[1-6]_1x1", 3, TUTTI)],
    "ninfee": [(r"Lilypads/Lilypad_Green_A[1-6]_1x1", 3, TUTTI)],
    "microscopio": [(r"Microscope_and_Slides/Microscope_Wood_Walnut_Metal_Brass", 1, ["cthulhu", "vampiri"])],
    "candela_teschio": [(r"Skull_Decor_Candle_1x1", 1, ANTICHI)],
    "incenso": [(r"Incense_Stick_(A1|Glass_Holder_White_A1)_1x1", 2, ["l5r", "fantasy"])],
    "riso": [(r"Cloth/Sack_Cloth_(White|Tan)_A_1x1", 2, ["l5r"])],
    "carrello_miniera": [(r"Mine_Carts/MineCart_Metal_Gray_A[1-4]_1x1", 2, TUTTI)],
    "cestino": [(r"Baskets/Basket_Bin_Wicker_Dark_[A-C]1_1x1", 2, ["cthulhu", "fantasy", "l5r"])],
    "recinto": [(r"Fence_Wood_Dark_C_Picket_Straight_A1_1x1", 1, ANTICHI)],
    "pentola": [(r"Outdoor_Cooking/BBQ_Pot_Metal_Gray_A1_Holder_1x1", 1, FUTURO)],
    "auto": [(r"Carts_and_Wagons/Cart_Wood_Walnut_[A-D]1_2x3", 2, ["cthulhu"])],
    # oggetti che erano ancora icone piatte
    "stalattiti": [(r"Rocks/Stalagmites/Stalagmite_Rock_Mossy_A1[0-2]_1x1", 3, TUTTI)],
    "grano": [(r"Crops_Wheat_Dry_Bundle_A[1-3]_1x1", 3, TUTTI)],
    "canna_pesca": [(r"Fishing_Rod_Stand_Wood_Dark_A1_1x1", 1, TUTTI)],
    "vaso_fiori": [(r"Potted_Plants/Potted_Plant_[ABD]1_1x1", 3, ["fantasy"])],
    "scrivania": [(r"School_Desk_Wood_Dark_A[1-3]_1x1", 2, ["fantasy"])],
    "munizioni": [(r"Arrow_Quiver_A_0[1-3]_1x1", 3, ["fantasy", "l5r"])],
    "tentacolo": [(r"Ceremorph_Tentacle_Winged_Green_C1_1x4", 1, ["cthulhu", "fantasy"])],
    "elmo_pesante": [(r"Helmet_Kettle_A[12]_1x1", 2, ["spaziale"])],
    "maschera_teschio": [(r"Skull_Decor_Candle_1x1", 1, ["spaziale"])],
    "gru": [(r"Cranes/Crane_Wood_Dark_A_2x4", 1, ANTICHI)],
    "alambicco": [(r"Alchemy_Arrangement_.*_1x1", 2, ["fantasy", "cthulhu"])],
    "reliquia": [(r"Chalice_Metal_Gold_A_(Red|Purple)_1x1", 2, ["spaziale"])],
    # Vecchio Mondo: patiboli, gogne e roghi
    "forca": [(r"Beam_Gallow_Wood_Ashen_Metal_Gray_A1_(Bloody_)?1x2", 2, TUTTI)],
    "gogna": [(r"Stocks_Wood_Ashen_A[12]_1x1", 2, TUTTI)],
    "ghigliottina": [(r"Guillotine_Wood_Ashen_Metal_Gray_A1_2x2", 1, TUTTI)],
    "rogo": [(r"Bonfire_Pyre_Wood_Ashen_Lit_B1_3x3", 1, TUTTI)],
    "stendardo": [(r"Flag_A_(Black|Red)_2x1", 2, TUTTI)],
    "ingranaggio": [(r"Cog_Metal_(Brass|Gray)_Inner_Giant_A1_7x7", 2, TUTTI)],
}

# 2-Minute Tabletop: stesse regole, ma sui file a 300 DPI
CS = "Cyberpunk Street Assets/"; SF = "Sci-Fi Map Assets/"; JF = "Japanese Furniture Map Assets/"; N9 = "1900s Misc. Map Assets/"
MT = {
    # lampioni cyberpunk e spaziale: disegnati dall'app (lo "Street light" 2MT dall'alto sembra un tubo)
    "panchina": [(CS + r".*/Bench - (Metal [12]|Concrete 1) - 1x1", 3, FUTURO)],
    "cestino": [(CS + r".*/Trash can", 2, ["vampiri", "spaziale"])],
    "lampada": [(N9 + r".*/Light - Lamp [1-6]\.png", 3, ["cthulhu", "vampiri", "fantasy"])],
    "bonsai": [(JF + r".*/Bonsai [1-3]\.png", 3, TUTTI)],
    "teiera": [(JF + r".*/Kettle [12]\.png", 2, ["l5r"]), (N9 + r".*/Misc - Teapot", 1, ["cthulhu", "vampiri", "fantasy"])],
    "kimono": [(JF + r".*/Kimono clothing [1-3]\.png", 3, ["l5r"])],
    "katana": [(JF + r".*/Weapons - Katanas", 1, ["l5r"])],
    "pentacolo": [(N9 + r".*/Ritual Circle - (Chalk 1|Candles 1)", 2, ["cthulhu", "vampiri", "fantasy"])],
    "trono": [(SF + r".*/Cockpit Chair [A-D]\.png", 2, ["spaziale"])],
    "scrivania": [(JF + r".*/Table [1-4]\.png", 2, ["l5r"])],
    # Cinque Anelli: arredi giapponesi per stanze meno spoglie
    "paravento": [(JF + r".*/Paper screen [12]\.png", 2, ["l5r"])],
    "ombrellino": [(JF + r".*/Parasol - (Open|Closed)\.png", 2, ["l5r"])],
    "ventaglio": [(JF + r".*/Hand fan [12]\.png", 2, ["l5r"])],
    "shamisen": [(JF + r".*/Shamisen instrument", 1, ["l5r"])],
    "vaso_jp": [(JF + r".*/Vase - (Large|Medium|Small)\.png", 3, ["l5r"])],
    "kotatsu": [(JF + r".*/Table - Kotatsu", 1, ["l5r"])],
    "armatura": [(JF + r".*/Samurai armor [1-3]\.png", 3, ["l5r"])],
    "taiko": [(JF + r".*/Taiko drum( - Big)?\.png", 2, ["l5r"])],
    "tatami_i": [(JF + r".*/Tatami mat - (Large|Small)\.png", 2, ["l5r"])],
    "daisho": [(JF + r".*/Weapons - (Daisho|Sword rack)", 2, ["l5r"])],
    "pantofole": [(JF + r".*/Slippers [12]\.png", 2, ["l5r"])],
    "flebo": [(r"Hospital - Infusion Stand [12]\.png", 2, ["cyberpunk", "spaziale", "vampiri", "cthulhu"])],
    "camion": [(r"Cyberpunk Cars/Car - Iron Giant", 1, ["cyberpunk", "vampiri", "spaziale"])],
    "jeep": [(r"Cyberpunk Cars/Car - Tagger", 1, ["cyberpunk", "vampiri", "spaziale"])],
    "torretta": [(SF + r".*/Armament [A-B]\.png", 2, FUTURO)],
    "lanciamissili": [(SF + r".*/Armament [C-D]\.png", 2, FUTURO)],
    "gru": [(SF + r".*/Robotic Arm - Huge", 1, FUTURO)],
}

# copie dentro lo stesso pacchetto: chiave sorgente -> chiavi nuove
COPIE = {
    "2mt": {"auto@cyberpunk": ["auto@vampiri"],
            "generatore@cyberpunk": ["generatore@vampiri"], "tv@cyberpunk": ["tv@vampiri"],
            "munizioni@cyberpunk": ["munizioni@vampiri", "munizioni@cthulhu"], "barili@cyberpunk": ["barili@spaziale"],
            "cestino@cyberpunk": ["cestino@vampiri"], "telecamera@cyberpunk": ["telecamera@vampiri"], "vino@vampiri": ["vino@cyberpunk"],
            "calice@vampiri": ["calice@spaziale"], "armatura@l5r": ["elmo_samurai@l5r"], "muletto@cyberpunk": ["muletto@vampiri", "muletto@cthulhu"],
            "distributore@cyberpunk": ["distributore@vampiri", "distributore@cthulhu"],
            "container@cyberpunk": ["container@vampiri", "container@cthulhu", "container@fantasy", "container@l5r"]},
    "fa": {**{k: [f"{k}@{g}" for g in FUTURO] for k in ("colonna", "statua", "fontana", "ruota")},
           "candele": ["candele@spaziale"], "spade": ["spade@spaziale"], "pozzo_i": ["pozzo_i@spaziale"], "rotolo": ["pergamena@fantasy", "pergamena@cthulhu"], "vino": ["sake@l5r"],
           "auto@cthulhu": ["camion@cthulhu", "camion@fantasy", "camion@l5r"]},
}

zf = zipfile.ZipFile(FA_ZIP)
NOMI_FA = sorted(n for n in zf.namelist() if n.endswith(".webp"))
FILE_2MT = sorted(str(p.relative_to(SRC_2MT)) for p in SRC_2MT.rglob("*.png") if "300 DPI" in str(p) or p.parent.name == "Cyberpunk Cars")

def webp(im, q=80):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

def scegli(lista, rx, n):
    r = re.compile(rx); m = [x for x in lista if r.search(x)]
    if not m: print("  NESSUNO:", rx); return []
    return m[::max(1, len(m) // n)][:n]

def sprite_fa(nome):
    w, h = map(int, re.search(r"_(\d+)x(\d+)\.webp$", nome).groups())
    im = Image.open(io.BytesIO(zf.read(nome))).convert("RGBA").resize((w * PX, h * PX), Image.LANCZOS)
    return {"s": webp(im), "w": w, "h": h}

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

def nuove(tabella, lista, fn):
    out = {}
    for k, voci in tabella.items():
        for rx, n, giochi in voci:
            fs = scegli(lista, rx, n)
            if not fs: continue
            v = [fn(f) for f in fs]
            for g in giochi: out[f"{k}@{g}"] = {"v": v, "g": None}
            print(k, giochi, [f.rsplit("/", 1)[1] for f in fs])
    return out

AGGIUNTE = {"fa": nuove(FA, NOMI_FA, sprite_fa), "2mt": nuove(MT, FILE_2MT, sprite_2mt)}
for chi, (pac, inst) in PAC.items():
    for f in (pac, inst):
        if not f.exists(): continue
        d = json.loads(f.read_text(encoding="utf-8"))
        for k, v in AGGIUNTE[chi].items():
            if k not in d["spr"] or k.split("@")[0] in MT or k.split("@")[0] in FA: d["spr"][k] = v
        for src, dst in COPIE[chi].items():
            if src in d["spr"]:
                for k in dst: d["spr"].setdefault(k, {"v": d["spr"][src]["v"], "g": None})
            else: print("  manca la sorgente", src, "in", f.name)
        f.write_text(json.dumps(d, separators=(",", ":")), encoding="utf-8")
        print("Aggiornato:", f, f"({f.stat().st_size // 1024} KB)")
