#!/usr/bin/env python3
"""Prepara la grafica dipinta di Vaelgrid.

- Texture CC0 di ambientCG: entrano in index.html, tra /*FA-INIZIO*/ e /*FA-FINE*/ (si possono ridistribuire).
- Asset di Forgotten Adventures (uso personale, non ridistribuibili): diventano un pacchetto grafico
  separato, risorse/pacchetti/forgotten-adventures.json, da caricare nell'app con «Aggiungi pacchetto».

Uso: python3 -I risorse/asset_fa.py   (dalla cartella mappe)
Sorgenti: ../asset-scaricati/fa/Core_Mapmaking_Pack_Webp_v1.05.zip e ../asset-scaricati/ambientcg/colore
"""
import base64, io, json, re, zipfile
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
HTML = BASE.parent / "index.html"
SRC = BASE.parent.parent / "asset-scaricati"
ZIP = SRC / "fa" / "Core_Mapmaking_Pack_Webp_v1.05.zip"
ACG = SRC / "ambientcg" / "colore"
PX = 64  # pixel per casella (oggetti e alberi)
PX_TEX = 128  # pixel per casella delle texture: il doppio, per vederle nitide da vicino
FA_PX = 200  # pixel per casella negli asset di FA

ANTICO = ["fantasy", "l5r", "vampiri", "cthulhu"]  # giochi in cui gli oggetti "medievali" stanno bene
# chiave: (regex sul percorso, quante varianti, giochi o None = tutti)
SPRITE = {
    "tavolo": (r"Table_Round_Wood_(Dark|Red)_[A-E]1?_1x1", 2, ANTICO),
    "tavolo_i": (r"Table_Round_Wood_(Dark|Red)_[A-E]1?_1x1", 1, ANTICO),
    "cassa": (r"Crates/Crate_Wood_(Red|Dark|Light)_[A-C]_1x1", 3, None),
    "cassa_legno": (r"Crates/Crate_Wood_Light_[A-B]_1x1", 1, None),
    "barili": (r"Barrels/Barrel_Wood_(Red|Dark)_[A-B]_1x1", 2, ANTICO),
    "barile": (r"Barrels/Barrel_Wood_(Walnut|Light)_[A-B]_1x1", 2, ANTICO),
    "fusto": (r"Barrels/Barrel_Metal_(Rusty|Black|Gray)_A1_1x1", 3, None),
    "lanterna": (r"Lanterns/Lantern_Metal_Gray_A1_1x1", 1, ANTICO),
    "candele": (r"Arranged_Candles/Candles_(Red|White|Yellow)_Arranged_A1_1x1", 2, ANTICO),
    "letto": (r"Single_Beds/Single_Bed_(Green|Red|Blue)_Dark_A_AA_2x2", 2, ANTICO),
    "giaciglio": (r"Bedroll.*_A_1x1", 2, None),
    "altare": (r"Altars/Altar_Stone_Slate_.*_2x1", 1, ANTICO),
    "ossa": (r"Humanoid_Skeletons/Bones_White_Arranged_A[1-3]_2x2", 2, None),
    "teschio": (r"Skulls/Skull_Decor_(Black|Moss)_1x1", 1, None),
    "divano": (r"Couches/Couch_.*_A1_2x2", 1, ANTICO),
    "masso": (r"Boulders/Boulder_Stone_Slate_C1[0-5]_2x2", 2, None),
    "mucchio_pietre": (r"Rubble_Pile_Stone_Slate_[A-D]1_1x1|Rubble_Pile_Stone_Slate_.*_1x1", 2, None),
    "macerie": (r"Rubble_Pile_Stone_Slate_.*_2x2", 1, None),
    "muro_rotto": (r"Rubble_Pile_Stone_Slate_.*_2x1", 1, None),
    "statua": (r"Statues/Statue_Stone_Slate_(Standing_Man|Pitcher_Woman|Death)_2x2", 2, ANTICO),
    "scaffale": (r"Shelves/.*Shelf_Wood_Dark_[A-F]_2x1", 1, ANTICO),
    "libreria": (r"Bookshelf_Wood_Dark_B1_2x1", 1, ANTICO),
    "tenda": (r"Tents/Tent_Cloth_(Red|Green|Brown|Tan)_B1_2x2", 2, ANTICO),
    "braciere": (r"Lit/Brazier_Red_[A-B]_Lit_1x1", 1, None),
    "spade": (r"Weapon_Rack_Wood_(Walnut|Red)_F[23]_1x2", 1, ANTICO),
    "pozzo_i": (r"Wells/Well_Wood_(Red|Dark)_A1_2x2", 1, ANTICO),
    "pozzo": (r"Wells/Well_Wood_(Red|Dark)_A1_2x2", 1, ANTICO),
    "legna": (r"Firewood/Firewood_Wood_(Red|Dark)_A_1x1", 1, None),
    "barricata": (r"Barricades/Barricade_Spike_Dark_A1_2x2", 1, ANTICO),
    "incudine": (r"Anvil_Metal_Rusty_A1_1x1", 1, ANTICO),
    "bara": (r"Coffin_Wood_.*_Top_.*_1x2", 1, ANTICO),
    "funghi": (r"Mushrooms/Mushroom_Red_A[1-3]_1x1", 2, None),
    "trono": (r"Throne_Leather_(Green|Red).*_1x2", 1, ANTICO),
    "trono_i": (r"Throne_Leather_Red.*_1x2", 1, ANTICO),
    "lapide": (r"Tombstone_Stone_Slate_B1_1x1", 1, ANTICO),
    "sedia": (r"Chairs/Chair_Wood_(Red|Dark)_A_1x1", 1, ANTICO),
    "sgabello": (r"Stool_Fabric_.*_A1_1x1", 1, ANTICO),
    "panchina": (r"Benches/Bench_Wood_(Red|Dark)_A1_2x1", 1, ANTICO),
    "scrigno": (r"Chests/Chest_Wood_(Red|Dark)_A_1x1", 1, None),
    "monete": (r"Coin_Piles/Coin_Pile_Gold_A[1-2]_1x1", 1, None),
    "corda": (r"Ropes/Rope_Ashen_A1_1x1", 1, None),
    "rete": (r"Nets/Net_01_A1_2x2", 1, None),
    "carro_i": (r"Carts_and_Wagons/Cart_Wood_Red_A1_2x3", 1, ANTICO),
    "ruota": (r"Wheels/Wheel_Wood_(Red|Dark)_A1_2x2", 1, ANTICO),
    "sarcofago": (r"Sarcophagus_Stone_Slate_Lid_A1_2x3", 1, None),
    "sarcofago_i": (r"Sarcophagus_Stone_(Sandstone|Slate)_Lid_A1_2x3", 1, None),
    "gabbia": (r"Cages/Cage_Metal_Gray_D_2x2", 1, None),
    "rotolo": (r"Scrolls/Scroll_Pile_A1_1x1", 1, ANTICO),
    "gong": (r"Gong_Metal_Gold_A_1x1", 1, ANTICO),
    "calderone": (r"Alchemy/Cauldron_Metal_Gray_A_1x1", 1, None),
    "calderone_i": (r"Alchemy/Cauldron_Metal_Gray_A_1x1", 1, None),
    "pentola": (r"Pottery/Pot_Metal_Gold_B_1x1|Cooking_Pot.*_1x1", 1, ANTICO),
    "libro_magia": (r"Books_and_Tomes/Book_J1_1x1", 1, None),
    "libro_maledetto": (r"Books_and_Tomes/Book_J2_1x1", 1, None),
    "boccale": (r"Mugs/Dark/Mug_Wood_Dark_A_1x1", 1, ANTICO),
    "colonna": (r"Pillars?/.*Pillar_Stone_Slate_A1_1x1", 1, ANTICO),
    "cristalli": (r"Crystals/Blue/Crystal_Blue_Top_A[1-2]_1x1", 2, None),
    "sangue": (r"Gore/Blood/Blood_Puddle_A1_1x1", 1, None),
    "ragnatela_i": (r"Cobwebs/Cobweb_Black_A1_1x1", 1, None),
    "vasca": (r"Bathtubs/Bath_Tub_Oval_White_B1_2x2", 1, ANTICO),
    "fienile": (r"Hay/Hay_Bale_A_0[12]_1x1", 1, ANTICO),
    "alveare": (r"Beekeeping/Beehive_Wicker_01_B1_1x1", 1, ANTICO),
    "cartello": (r"Signs_and_Boards/Sign_Post_A1_Shadow_2x2", 1, ANTICO),
    "barca": (r"Rowboat_Wood_Dark_A7_1x3", 1, ANTICO),
    "torcia": (r"Lit/Wall_Torch_01_A_Lit_1x1", 1, ANTICO),
    "fuoco": (r"Campfire_Wood_Red_Lit_A1_1x1", 1, None),
    "secchio_pesce": (r"Fishing_Basket_Wicker_Dark_A1_1x1", 1, ANTICO),
    "canna_pesca": (r"Fishing_Rods/Fishing_Rod_Wood_Red_C3_1x1", 1, ANTICO),
    "spaventapasseri": (r"Scarecrows/Scarecrow_Red_A2_2x2", 1, ANTICO),
    "ceppi": (r"Stocks_Wood_Red_A1_1x1", 1, ANTICO),
    "legno_morto": (r"Logs/Log_Dark_A1_", 1, None),
    "lampione": (r"Lamp_Posts/Lamp_Post_Wood_Red_A_1x1", 1, ["fantasy", "l5r"]),
    "fontana": (r"Drinking_Fountains/Drinking_Fountain_Stone_Slate_B1_1x1", 1, ANTICO),
    "vino": (r"Barrels/Barrel_Wood_Walnut_F_RUM_1x1", 1, ANTICO),
    "cesto": (r"Baskets/.*_A1_1x1", 1, ANTICO),
}
# alberi e rocce per le mappe all'aperto: gruppo -> (regex, varianti)
ALBERI = {
    "verde": (r"Woodlands/!Wilderness/Flora/Trees/Tree_Green_[B-D][1-5]_5x5", 8),
    "autunno": (r"Woodlands/!Wilderness/Flora/Trees/Tree_(Red|Yellow)_[B-C][1-4]_5x5", 6),
    "spoglio": (r"Bare_Trees/Bare_Tree_Dark_A[1-6]_", 5),
    "abete": (r"Mountain/!Wilderness/Flora/Trees/Fir_Tree_Green_(Large|Medium)_A[1-4]_", 6),
    "palma": (r"Palm_Trees/Palm_Tree_Green1_A[1-4]_", 4),
    "giungla": (r"Palm_Trees/Palm_Tree_(Green2|Multicolor1)_A[1-4]_", 5),
    "cespuglio": (r"Bushes/Bush_Green_[A-F][1-2]_1x1", 6),
    "roccia": (r"Boulders/Boulder_Stone_Slate_C1[0-5]_2x2", 4),
    "roccia_sabbia": (r"Boulders/Boulder_Stone_Earthy_C1[0-5]_2x2", 4),
    "ninfee": (r"Swamp/!Wilderness/Flora/Water_Plants/Lilypads/Lilypad_Green_A[1-4]_1x1", 3),
}
# texture: chiave -> (sorgente, celle per lato)
TEXTURE = {
    "lastre": ("fa", r"Stone_Square_Tiles/Stone_Square_Tiles_01_A\.jpg"),
    "lastre_viola": ("fa", r"Stone_Floors/Large_Flagstone_A[^/]*\.jpg"),
    "lastre_ocra": ("fa", r"Stone_Floors/Rock_Tiles_A[_0-9]*\.jpg"),
    "assi": ("fa", r"Wooden_Floors/Wooden_Flooring_F_Red\.jpg"),
    "parquet": ("fa", r"Wooden_Floors/Wooden_Flooring_A_Dark\.jpg"),
    "acciottolato": ("fa", r"Stone_Floors/Cobblestone_A_01\.jpg"),
    "terra": ("fa", r"Woodlands/!Wilderness/Textures/Dirt/Dirt_D_01\.jpg"),
    "erba": ("fa", r"Woodlands/!Wilderness/Textures/Grass/Grass_F_02\.jpg"),
    "roccia_terra": ("fa", r"Dirt/Cave_Floor_06_A\.jpg"),
    "acqua": ("fa", r"Aquatic/!Wilderness/Textures/Water/Water_Still_A[_0-9]*\.(jpg|webp)"),
    "roccia": ("acg", "Rock030"), "mattoni": ("acg", "Bricks097"), "metallo": ("acg", "MetalPlates006"),
    "metallo_blu": ("acg", "MetalPlates013"), "roccia_metallo": ("acg", "MetalPlates013"),
    "sabbia": ("acg", "Ground054"), "neve": ("acg", "Snow015"), "asfalto": ("acg", "Asphalt033"),
    "ghiaia": ("acg", "Gravel040"), "fango": ("acg", "Ground109"), "lava": ("acg", "Lava004"), "ghiaccio": ("acg", "Ice003"),
    "lastre_grandi": ("acg", "PavingStones128"),
    "tetto_tegole": ("fa", r"Roof/Roof_Texture_Tile_Red_A1\."), "tetto_tegole_m": ("fa", r"Roof/Roof_Texture_Tile_Brown_A1\."),
    "tetto_tegole_g": ("fa", r"Roof/Roof_Texture_Tile_Gray_A1\."), "tetto_ardesia": ("fa", r"Roof/Roof_Texture_Slate_Black_A1\."),
    "tetto_paglia": ("fa", r"Roof/Roof_Texture_Hay_01_A1\."), "tetto_legno": ("fa", r"Roof/Roof_Texture_Wood_Dark_Shingle_A1\."),
    "tetto_lamiera": ("fa", r"Roof/Corrugated_Metal_Rusty_A1\."), "tetto_lamiera_g": ("fa", r"Roof/Corrugated_Metal_Gray_A1\."),
    # pavimenti per gli stili aggiuntivi
    "marmo_bianco": ("fa", r"Marble/Marble_Tiles_A_White\."), "marmo_nero": ("fa", r"Marble/Marble_Tiles_A_Black\."),
    "marmo_verde": ("fa", r"Marble/Marble_Tiles_A_Green\."), "scacchiera": ("fa", r"Marble/Marble_Tiles_B1_01\."),
    "drow_grigio": ("fa", r"Drow_Stone_Patterned_Tiles_01_A1\."), "drow_sabbia": ("fa", r"Drow_Stone_Patterned_Tiles_03_A1\."),
    "drow_ocra": ("fa", r"Drow_Stone_Patterned_Tiles_04_A1\."), "drow_nero": ("fa", r"Drow_Stone_Patterned_Tiles_05_A1\."),
    "drow_viola": ("fa", r"Drow_Stone_Patterned_Tiles_06_A1\."),
    "mattoni_pav": ("fa", r"Brick/Brick_Floor_01_D1\."), "mattoni_rossi": ("fa", r"Brick/Brick_Floor_04_D1\."),
    "esagoni": ("fa", r"Stone_Hexagonal_Tiles_01_A1\."), "esagoni_sabbia": ("fa", r"Stone_Hexagonal_Tiles_03_A1\."),
    "diagonali": ("fa", r"Stone_Diagonal_Tiles_01_B1\."), "diagonali_scuri": ("fa", r"Stone_Diagonal_Tiles_05_B1\."),
    "spina": ("fa", r"Stone_Floors/Herringbone_A_04\."),
    "rett_grigie": ("fa", r"Rectangular_Tiles_01_B1\."), "rett_sabbia": ("fa", r"Rectangular_Tiles_03_B1\."), "rett_scure": ("fa", r"Rectangular_Tiles_05_B1\."),
    "nanica": ("fa", r"Dwarven_Stone_A_01\."), "pietra_liscia": ("fa", r"Smooth_Stone_Floor_Terrain_A_01\."), "muschio": ("fa", r"Rock_Tiles_A_Mossy_01\."),
    "met_esag": ("fa", r"Metal_Hexagon_Panels_01_A1\."), "met_esag_rugg": ("fa", r"Metal_Hexagon_Panels_02_A1\."),
    "met_pannelli": ("fa", r"Metal_Square_Panels_05_A1\."), "met_scuro": ("fa", r"Metal_Square_Panels_01_A1\."),
    "met_rugg": ("fa", r"Metal_Rectangle_Panels_02_A1\."), "grata": ("fa", r"Metal/Metal_Floor_01_A1\."),
    "capanna": ("fa", r"Shack_Floor_Wood_Light_A1\."), "capanna_scura": ("fa", r"Shack_Floor_Wood_Dark_A1\."),
    "legno_chiaro": ("fa", r"Wooden_Flooring_A_Light\."), "legno_rosso": ("fa", r"Wooden_Flooring_A_Red\."),
    "roccia_buia": ("fa", r"Underdark/!Wilderness/Textures/Rock/Underdark_Rock_Texture_A_06\."),
    "roccia_vulc": ("fa", r"Volcanic/!Wilderness/Textures/Rock/Rock_Texture_05_C\."),
    "foglie": ("fa", r"Forest_Floor_Leaves_A_01\."), "aghi": ("fa", r"Forest_Floor_Needles_A_01\."),
    "fango_umido": ("fa", r"Wet_Mud_A_01\."), "terra_crepata": ("fa", r"Cracked_Dirt_A_01\."),
    "campo": ("fa", r"Crops/Crops_Wheat_Green_A\."), "campo_secco": ("fa", r"Crops/Crops_Wheat_Yellow_A\."), "arato": ("fa", r"Cultivated_Soil/Cultivated_A[_0-9]*\."),
}
ACG_CELLE = 1.6  # un materiale di ambientCG copre circa 2,5 m

zf = zipfile.ZipFile(ZIP)
nomi = sorted(n for n in zf.namelist() if not n.endswith("/"))

def trova(rx, n):
    r = re.compile(rx)
    m = [x for x in nomi if r.search(x)]
    if not m: print("  NESSUNO:", rx); return []
    # varianti diverse: prima un file per sottocartella/colore, poi gli altri
    m.sort()
    passo = max(1, len(m) // n)
    return m[::passo][:n]

def dim(nome):
    g = re.search(r"_(\d+)x(\d+)(_[A-Za-z]+)?\.webp$", nome)
    return (int(g.group(1)), int(g.group(2))) if g else None

def webp(im, q=80):
    b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()

def sprite(nome, maxpx=None):
    im = Image.open(io.BytesIO(zf.read(nome))).convert("RGBA")
    d = dim(nome) or (max(1, round(im.width / FA_PX)), max(1, round(im.height / FA_PX)))
    w, h = d
    tw, th = w * PX, h * PX
    if maxpx and max(tw, th) > maxpx: s = maxpx / max(tw, th); tw, th = int(tw * s), int(th * s)
    im = im.resize((tw, th), Image.LANCZOS)
    bb = im.getbbox()
    return {"s": webp(im), "w": w, "h": h}

out_spr, out_alb, out_tex, base_tex = {}, {}, {}, {}
for k, (rx, n, giochi) in SPRITE.items():
    fs = trova(rx, n)
    if fs: out_spr[k] = {"v": [sprite(f, 4 * PX) for f in fs], "g": giochi}
    print(k, [f.rsplit("/", 1)[1] for f in fs])
for k, (rx, n) in ALBERI.items():
    fs = trova(rx, n)
    if fs: out_alb[k] = [sprite(f, 5 * PX) for f in fs]
    print("albero", k, [f.rsplit("/", 1)[1] for f in fs])
for k, (fonte, chi) in TEXTURE.items():
    if fonte == "fa":
        fs = trova(chi, 1)
        if not fs: continue
        im = Image.open(io.BytesIO(zf.read(fs[0]))).convert("RGB"); celle = im.width / FA_PX
    else:
        f = next(ACG.glob(chi + "_*Color.jpg"), None)
        if not f: print("  manca", chi); continue
        im = Image.open(f).convert("RGB"); celle = ACG_CELLE
    lato = int(round(celle * PX_TEX))
    im = im.resize((lato, lato), Image.LANCZOS)
    (out_tex if fonte == "fa" else base_tex)[k] = {"s": webp(im, 78), "c": round(celle, 2)}
    print("texture", k, celle)

# texture CC0 dentro la pagina
blocco = "/*FA-INIZIO*/\nconst FA_BASE=" + json.dumps({"tex": base_tex}, separators=(",", ":")) + ";\n/*FA-FINE*/"
html = HTML.read_text(encoding="utf-8")
html = re.sub(r"/\*FA-INIZIO\*/.*?/\*FA-FINE\*/", lambda m: blocco, html, flags=re.S)
HTML.write_text(html, encoding="utf-8")

# Forgotten Adventures in un pacchetto a parte
pacchetto = {"vaelgrid": "pacchetto", "versione": 1, "nome": "Forgotten Adventures – Core Mapmaking Pack",
             "crediti": "Oggetti, alberi e texture dipinte: Forgotten Adventures. Uso personale, con obbligo di citazione.",
             "link": "https://www.forgotten-adventures.net", "spr": out_spr, "alberi": out_alb, "tex": out_tex}
OUT = BASE / "pacchetti" / "forgotten-adventures.json"
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(pacchetto, separators=(",", ":")), encoding="utf-8")
print(f"Pagina: {len(base_tex)} texture CC0 ({len(blocco)//1024} KB)")
print(f"Pacchetto: {OUT} — {len(out_spr)} oggetti, {len(out_alb)} gruppi di alberi, {len(out_tex)} texture ({OUT.stat().st_size//1024} KB)")
