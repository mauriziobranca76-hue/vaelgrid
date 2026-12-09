#!/usr/bin/env python3
"""Estrae le icone scelte da game-icons.net e le inserisce in index.html.

Uso: python3 risorse/icone.py   (dalla cartella mappe)
Le icone sono di game-icons.net, licenza CC BY 3.0 (vedi CREDITI in index.html).
"""
import json, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
SRC = BASE / "download" / "icons-master"
HTML = BASE.parent / "index.html"

# chiave usata nel codice -> file del repository
ICONE = {
    # comuni
    "persona": "delapouite/person", "lente": "lorc/magnifying-glass", "pergamena": "delapouite/scroll-quill",
    "teschio": "sbed/death-skull", "corona": "delapouite/imperial-crown",
    # locali: musica, spettacoli, gioco
    "note_musicali": "delapouite/musical-notes", "teatro": "delapouite/theater", "altoparlante": "delapouite/speaker",
    "dadi": "delapouite/rolling-dices", "tamburo": "delapouite/drum",
    # arredi e oggetti
    "forziere": "lorc/locked-chest", "barile": "delapouite/barrel", "bara": "lorc/coffin",
    "sarcofago_i": "delapouite/sarcophagus", "altare_i": "delapouite/star-altar", "trono_i": "delapouite/throne-king",
    "libreria": "delapouite/bookshelf", "libro_maledetto": "lorc/evil-book", "libro_magia": "delapouite/spell-book",
    "rotolo": "lorc/scroll-unfurled", "calderone_i": "lorc/cauldron", "letto": "delapouite/bed",
    "tavolo_i": "delapouite/table", "sedia": "delapouite/wooden-chair", "torcia": "delapouite/torch",
    "candele": "delapouite/candles", "candela_teschio": "lorc/candle-skull", "gabbia": "delapouite/cage",
    "ceppi_i": "lorc/manacles", "incudine": "lorc/anvil", "spade": "lorc/crossed-swords", "monete": "delapouite/coins-pile",
    "ossa": "lorc/crossed-bones", "lapide": "lorc/tombstone", "alambicco": "lorc/bubbling-flask",
    "tentacolo": "delapouite/kraken-tentacle", "pentacolo": "lorc/pentagram-rose", "microscopio": "lord-berandas/microscope",
    "lampada": "lorc/desk-lamp", "scrivania": "delapouite/desk", "vino": "delapouite/wine-bottle",
    # Giappone
    "katana": "delapouite/katana", "elmo_samurai": "delapouite/samurai-helmet", "lanterna": "delapouite/asian-lantern",
    "teiera": "lorc/teapot", "sake": "seregacthtuf/sake-bottle", "gong": "delapouite/gong", "incenso": "lorc/incense",
    "bonsai": "delapouite/bonsai-tree", "tempietto": "delapouite/shinto-shrine", "kimono": "delapouite/kimono",
    "riso": "caro-asercion/bowl-of-rice", "shuriken": "lorc/shuriken",
    # moderno
    "divano": "delapouite/sofa", "poltrona": "caro-asercion/armchair", "frigo": "caro-asercion/fridge",
    "tv": "delapouite/tv", "telecamera": "delapouite/cctv-camera", "pianoforte": "caro-asercion/grand-piano",
    "vasca": "delapouite/bathtub", "sangue": "skoll/blood", "cestino": "delapouite/trash-can",
    "cassa_legno": "delapouite/wooden-crate", "generatore": "delapouite/power-generator",
    # cyberpunk
    "server": "delapouite/server-rack", "portatile": "delapouite/laptop", "container": "delapouite/cargo-crate",
    "munizioni": "sbed/ammo-box", "siringa": "lorc/syringe", "flebo": "delapouite/medical-drip",
    "biohazard": "lorc/biohazard", "occhio_cyber": "delapouite/cyber-eye",
    # creature e personaggi
    "goblin": "caro-asercion/goblin", "orco": "delapouite/orc-head", "scheletro": "skoll/skeleton",
    "drago": "lorc/dragon-head", "lich": "delapouite/wizard-face", "fantasma": "lorc/ghost",
    "ninja": "darkzaitzev/ninja-head", "oni": "delapouite/oni", "bushi": "delapouite/samurai-helmet",
    "vampiro": "delapouite/vampire-dracula", "zombie": "delapouite/shambling-zombie", "cacciatore": "delapouite/police-officer-head",
    "lupo": "lorc/werewolf", "pipistrello": "delapouite/swamp-bat",
    "cultista": "lorc/cultist", "profondo": "delapouite/fish-monster", "cervello_tentacoli": "delapouite/brain-tentacle",
    "ganger": "delapouite/bandit", "guardia_corp": "delapouite/robot-helmet", "drone": "delapouite/delivery-drone",
    "cyborg": "delapouite/cyborg-face",
    # spaziale gotico
    "alieno": "lorc/alien-skull", "xeno_insetto": "delapouite/alien-bug", "uovo_alieno": "delapouite/alien-egg",
    "tuta_spaziale": "lorc/space-suit", "elmo_pesante": "lorc/heavy-helm", "ingranaggio": "lorc/cog",
    "torretta": "lorc/sentry-gun", "fucile_bolt": "lorc/bolter-gun", "criocapsula": "delapouite/cryo-chamber",
    "reattore": "sbed/reactor", "teletrasporto": "lorc/teleport", "maschera_teschio": "lorc/skull-mask",
    "calice": "lorc/jeweled-chalice", "reliquia": "lorc/relic-blade", "astronave": "delapouite/spaceship",
    # creature e personaggi extra (scelta icona pedine)
    "minotauro": "lorc/minotaur", "grifone": "delapouite/griffin-symbol", "viverna": "lorc/wyvern", "idra": "lorc/hydra",
    "melma": "delapouite/slime", "mummia": "delapouite/mummy-head", "diavoletto": "lorc/imp-laugh", "demone": "lorc/daemon-skull",
    "lupo_testa": "lorc/wolf-head", "ratto": "delapouite/rat", "serpente": "lorc/snake", "gargoyle": "delapouite/gargoyle",
    "golem_robot": "lorc/robot-golem", "incappucciato": "lorc/hood", "nano": "delapouite/dwarf-face", "barbaro": "delapouite/barbarian",
    "cavaliere": "lorc/visored-helm", "re_non_morto": "lorc/crowned-skull", "monaco_oscuro": "lorc/cowled", "ciclope": "lorc/cyclops",
    "serpente_marino": "lorc/sea-serpent", "drago_fuoco": "lorc/dragon-breath", "spettro": "lorc/spectre", "infestazione": "lorc/haunting",
    "pipistrello_2": "delapouite/bat", "alieno_occhi": "lorc/alien-stare", "robot": "delapouite/robot-grab", "mech": "delapouite/mecha-head",
    "androide": "lorc/android-mask", "maschera_gas": "lorc/gas-mask", "monaco": "delapouite/monk-face", "kitsune": "lorc/fox-head",
    "maschera_ninja": "lorc/ninja-mask", "bocca_mostruosa": "lorc/mouth-watering", "occhi_peduncolo": "lorc/eyestalk",
    "tentacoli": "lorc/tentacle-strike", "servitore_malvagio": "lorc/evil-minion", "ghigno": "lorc/sharp-smile", "bruto": "delapouite/brute",
    "scrigno": "delapouite/chest", "chiave": "lorc/key", "obiettivo": "delapouite/flag-objective", "fuoco": "lorc/campfire",
    "cuore": "lorc/heart-organ", "pozione": "lorc/potion-ball", "porta_i": "delapouite/door", "castello": "lorc/castle",
    "cavallo": "lorc/horse-head", "corvo": "lorc/raven", "scorpione": "lorc/scorpion",
    # caverne, edifici, quartieri
    "funghi": "delapouite/mushrooms", "cristalli": "lorc/crystal-cluster", "stalattiti": "delapouite/stalactites",
    "masso": "lorc/rock", "mucchio_pietre": "delapouite/stone-pile", "ragnatela_i": "lorc/spider-web", "ragno": "carl-olsen/spider-alt",
    "carrello_miniera": "delapouite/mine-wagon", "miniera": "delapouite/gold-mine", "pozzo_i": "delapouite/well", "fontana": "lorc/fountain",
    "negozio": "delapouite/shop", "casa": "delapouite/house", "chiesa": "delapouite/church", "quercia": "lorc/oak", "pino": "lorc/pine-tree",
    "fienile": "delapouite/barn", "pentola": "delapouite/cooking-pot", "camino": "delapouite/fireplace", "lampione": "delapouite/street-light",
    "distributore": "delapouite/vending-machine", "panchina": "delapouite/park-bench", "boccale": "lorc/beer-stein", "tempio": "delapouite/greek-temple",
    "ponte_giapponese": "delapouite/japanese-bridge", "pagoda": "delapouite/pagoda", "torre_controllo": "delapouite/control-tower", "radar": "lorc/radar-dish",
    "sedia_ufficio": "delapouite/office-chair", "vaso_fiori": "lorc/flower-pot", "ascensore": "delapouite/elevator", "doccia": "delapouite/shower",
    "ingresso_grotta": "delapouite/cave-entrance", "auto": "delapouite/city-car", "tenda": "delapouite/camping-tent", "lavello": "delapouite/kitchen-tap",
    "legna": "delapouite/wood-pile", "braciere": "lorc/fire-bowl", "lava": "sbed/lava", "sgabello": "delapouite/bar-stool",
    "barricata": "delapouite/barricade", "catene": "lorc/crossed-chains", "palma": "delapouite/palm-tree",
    # scenari: porti, deserti, neve, paludi, industria, guerra, Giappone
    "barca": "delapouite/sailboat", "drakkar": "delapouite/drakkar", "ancora": "lorc/anchor", "gru": "delapouite/crane",
    "cactus": "delapouite/cactus", "cammello": "delapouite/camel", "faro_i": "delapouite/lighthouse", "fusto": "skoll/oil-drum",
    "carro_armato": "lorc/tank", "elicottero": "delapouite/helicopter", "ciliegio": "delapouite/cherry", "ramen": "delapouite/noodles",
    "carro_i": "delapouite/old-wagon", "mulino_vento": "delapouite/windmill", "spaventapasseri": "lorc/scarecrow", "ruota": "delapouite/car-wheel",
    "parabola": "delapouite/satellite-communication", "rete": "lorc/fishing-net", "peschereccio": "delapouite/fishing-boat",
    "filo_spinato": "lorc/barbed-wire", "serbatoio": "delapouite/water-tower", "pupazzo_neve": "lorc/snowman", "igloo": "delapouite/igloo",
    "ninfee": "delapouite/lily-pads", "canne": "delapouite/reed", "mais": "delapouite/corn", "grano": "lorc/wheat", "bambu": "delapouite/bamboo",
    "capanna_i": "delapouite/hut", "tipi": "delapouite/tipi", "cartello": "lorc/wooden-sign", "torre_pietra": "lorc/stone-tower",
    "torretta_legno": "delapouite/watchtower", "esplosione": "lorc/mine-explosion", "sushi": "delapouite/sushis", "slot": "caro-asercion/slot-machine",
    "fabbrica": "delapouite/factory", "braccio_robot": "delapouite/factory-arm", "muletto": "delapouite/forklift", "fulmine": "lorc/power-lightning",
    "banca": "delapouite/bank", "ospedale": "delapouite/hospital", "croce_medica": "lorc/hospital-cross", "albero_bruciato": "lorc/burning-tree",
    "legno_morto": "lorc/dead-wood", "muro_rotto": "delapouite/broken-wall", "muro_pietra": "delapouite/stone-wall", "pompa": "delapouite/gas-pump",
    "nave_cargo": "delapouite/cargo-ship", "molo_i": "delapouite/harbor-dock", "canna_pesca": "delapouite/fishing-pole", "secchio_pesce": "delapouite/fish-bucket",
    "corda": "delapouite/rope-coil", "recinto": "lorc/wooden-fence", "recinto_spine": "lorc/spiked-fence", "alveare": "delapouite/beehive",
    "oasi": "delapouite/oasis", "jeep": "delapouite/jeep", "camion": "delapouite/truck", "lanciamissili": "delapouite/missile-launcher",
    "torretta_tesla": "lorc/tesla-turret", "antenna_radio": "delapouite/radio-tower", "fiocco_neve": "lorc/snowflake-1", "montagne": "lorc/mountains",
    "grotta_monte": "delapouite/mountain-cave", "pagoda_i": "delapouite/pagoda",
    # pedine per ambientazione
    "goblin": "delapouite/goblin-head", "troll": "skoll/troll", "ogre": "delapouite/ogre", "re_nano": "kier-heyl/dwarf-king",
    "elfa": "delapouite/woman-elf-face", "mago": "delapouite/wizard-face", "strega": "cathelineau/witch-face",
    "cavaliere_nero": "delapouite/black-knight-helm", "arciere": "delapouite/archer", "bandito": "delapouite/bandit",
    "testa_drago": "faithtoken/dragon-head", "centauro": "delapouite/centaur", "arpia": "lorc/harpy", "gigante": "delapouite/giant",
    "fata": "delapouite/fairy", "golem": "delapouite/golem-head", "mimic": "delapouite/mimic-chest", "orso": "delapouite/bear-head",
    "lupo_crudele": "lorc/direwolf", "uomo_lucertola": "lorc/lizardman", "mietitore": "lorc/grim-reaper", "imp": "lorc/imp",
    "unicorno": "delapouite/unicorn", "pirata": "delapouite/pirate-captain", "assassino": "darkzaitzev/hooded-assassin",
    "boia": "delapouite/executioner-hood", "giullare": "delapouite/jester-hat", "sirena": "delapouite/mermaid",
    "cinghiale": "caro-asercion/boar", "albero_vivente": "lorc/ent-mouth",
    "ninja_volto": "darkzaitzev/ninja-head", "shinobi": "delapouite/ninja-armor", "tengu": "lorc/bird-mask",
    "drago_celeste": "lorc/dragon-spiral", "tsuchigumo": "carl-olsen/spider-face", "spadaccina": "cathelineau/swordwoman",
    "naga": "lorc/snake-totem", "yurei": "delapouite/floating-ghost", "maschera_oni": "delapouite/king-ju-mask", "ferro_mascherato": "lorc/iron-mask",
    "vampiro_antico": "delapouite/vampire-dracula", "lupo_mannaro": "lorc/werewolf", "lupo_ululante": "lorc/wolf-howl",
    "nosferatu": "delapouite/bat-mask", "maschera_veneziana": "delapouite/carnival-mask", "suora": "cathelineau/nun-face",
    "poliziotto": "delapouite/police-officer-head", "gangster": "lorc/fedora", "principe_vampiro": "delapouite/vampire-cape",
    "cacciatore_occhi": "delapouite/hunter-eyes", "creatura": "lorc/frankenstein-creature", "maschera_hockey": "delapouite/jason-mask",
    "ladro": "delapouite/robber-mask",
    "uomo_pesce": "delapouite/fish-monster", "ibrido": "delapouite/frog-prince", "shoggoth": "lorc/fleshy-mass", "melma_informe": "lorc/gloop",
    "calamaro": "delapouite/giant-squid", "medico": "lorc/doctor-face", "medico_peste": "delapouite/plague-doctor-profile",
    "teschio_tentacoli": "lorc/tentacles-skull", "orrore_tentacoli": "delapouite/floating-tentacles", "artiglio_buio": "lorc/monster-grasp",
    "sacerdote": "delapouite/sun-priest", "polpo": "lorc/octopus",
    "cyborg_volto": "delapouite/cyborg-face", "drone_volante": "delapouite/delivery-drone", "ragno_robot": "delapouite/spider-bot",
    "motociclista": "delapouite/full-motorcycle-helmet", "robot_sicurezza": "delapouite/robot-helmet", "torretta_laser": "delapouite/laser-turret",
    "robot_cingolato": "delapouite/tracked-robot", "distintivo": "andymeneely/police-badge", "antisommossa": "lorc/riot-shield",
    "tecnico": "delapouite/steampunk-goggles", "maschera_ragno": "delapouite/spider-mask", "mech_missili": "lorc/missile-mech",
    "teschio_alieno": "lorc/alien-skull", "insetto_alieno": "delapouite/alien-bug", "dreadnought": "cathelineau/dreadnought",
    "signore_guerra": "delapouite/overlord-helm", "divoratore": "lorc/insect-jaws", "lanciafiamme": "delapouite/flamethrower-soldier",
    "pilota": "delapouite/astronaut-helmet", "angelo": "lorc/angel-wings", "psionico": "lorc/brain-stem", "templare": "lorc/skull-shield",
    "mente_alveare": "delapouite/hive-mind", "ufo": "delapouite/ufo", "robot_antico": "lorc/vintage-robot", "robot_ruota": "delapouite/mono-wheel-robot",
    # clan, gang e famiglie (icone generiche, non i simboli ufficiali)
    "granchio": "lorc/crab", "gru_uccello": "delapouite/crane", "leone": "lorc/lion", "fenice": "lorc/condor-emblem",
    "coda_scorpione": "lorc/scorpion-tail", "testa_cavallo": "delapouite/horse-head", "mantide": "delapouite/praying-mantis",
    "passero": "lorc/sparrow", "scimmia": "lorc/monkey", "tartaruga": "lorc/turtle", "corna_bue": "lorc/bull-horns", "lepre": "delapouite/rabbit-head",
    "libellula": "lorc/dragonfly", "millepiedi": "lorc/centipede", "tasso": "caro-asercion/badger", "falco": "lorc/hawk-emblem", "gufo": "caro-asercion/barn-owl",
    "tigre": "delapouite/tiger-head", "rosa": "lorc/rose", "collana_cuore": "delapouite/heart-necklace", "aquila": "lorc/eagle-emblem",
    "gorilla": "delapouite/gorilla", "bambola_voodoo": "lorc/voodoo-doll", "maschera_tribale": "lorc/tribal-mask", "gatto": "lorc/cat",
    "reni": "delapouite/kidneys", "bisturi": "lorc/scalpel", "teschio_deserto": "lorc/desert-skull", "testa_aquila": "delapouite/eagle-head",
    "pagliaccio": "delapouite/clown", "pugno": "lorc/fist", "maschere_teatro": "lorc/drama-masks", "pentacolo_rosa": "lorc/pentagram-rose",
    "lingua_serpente": "delapouite/snake-tongue", "spada_insanguinata": "lorc/bloody-sword", "artigli_luna": "lorc/moon-claws",
    "tentacolo_spirale": "lorc/spiral-tentacle", "sfera_cristallo": "lorc/crystal-ball", "funghi_branchie": "lorc/mushroom-gills",
    "ala_pipistrello": "lorc/bat-wing", "emblema_alato": "lorc/winged-emblem", "occhio_horus": "delapouite/eye-of-horus",
    # classi e ruoli dei personaggi (scelta icona pedine)
    "cl_barbaro": "delapouite/barbarian",
    "cl_bardo": "delapouite/harp",
    "cl_chierico": "delapouite/sun-priest",
    "cl_druido": "cathelineau/holy-oak",
    "cl_guerriero": "delapouite/sword-brandish",
    "cl_ladro": "lorc/rogue",
    "cl_mago": "lorc/wizard-staff",
    "cl_monaco": "delapouite/monk-face",
    "cl_paladino": "delapouite/cross-shield",
    "cl_ranger": "delapouite/robin-hood-hat",
    "cl_stregone": "lorc/concentration-orb",
    "cl_warlock": "delapouite/warlock-hood",
    "cl_artefice": "delapouite/steampunk-goggles",
    "cl_cacciastreghe": "delapouite/pilgrim-hat",
    "cl_accalappiaratti": "delapouite/rat",
    "cl_soldato_vm": "delapouite/sharp-halberd",
    "cl_erudito": "delapouite/book-pile",
    "cl_ammazzatroll": "lorc/crossed-axes",
    "cl_sacerdote_vm": "delapouite/holy-water",
    "cl_mendicante": "delapouite/kneeling",
    "cl_barcaiolo": "delapouite/boat-fishing",
    "cl_mago_vm": "delapouite/magic-hat",
    "cl_shugenja": "delapouite/prayer-beads",
    "cl_cortigiano": "delapouite/handheld-fan",
    "cl_artigiano": "delapouite/blacksmith",
    "cl_ronin": "delapouite/scabbard",
    "cl_magistrato": "delapouite/bird-scepter",
    "cl_brujah": "delapouite/sleeveless-jacket",
    "cl_gangrel": "lorc/wolf-head",
    "cl_malkavian": "lorc/brainstorm",
    "cl_nosferatu": "delapouite/rat",
    "cl_toreador": "delapouite/carnival-mask",
    "cl_tremere": "lorc/book-aura",
    "cl_ventrue": "delapouite/jewel-crown",
    "cl_lasombra": "delapouite/vampire-cape",
    "cl_tzimisce": "delapouite/devil-mask",
    "cl_hecata": "delapouite/dead-head",
    "cl_ravnos": "caro-asercion/tarot-00-the-fool",
    "cl_setita": "delapouite/rattlesnake",
    "cl_investigatore": "delapouite/spy",
    "cl_professore": "delapouite/book-cover",
    "cl_antiquario": "delapouite/old-lantern",
    "cl_giornalista": "delapouite/newspaper",
    "cl_fotografo": "delapouite/photo-camera",
    "cl_archeologo": "delapouite/outback-hat",
    "cl_occultista": "lorc/book-storm",
    "cl_dilettante": "delapouite/bow-tie",
    "cl_reduce": "badges/sergeant",
    "cl_scienziato": "lorc/mad-scientist",
    "cl_alienista": "lorc/brain",
    "cl_solitario": "delapouite/crosshair",
    "cl_rocker": "lorc/guitar",
    "cl_netrunner": "delapouite/vr-headset",
    "cl_tech": "delapouite/monkey-wrench",
    "cl_medtech": "delapouite/first-aid-kit",
    "cl_media": "delapouite/microphone",
    "cl_sbirro": "andymeneely/police-badge",
    "cl_corporativo": "delapouite/briefcase",
    "cl_fixer": "delapouite/money-stack",
    "cl_nomade": "delapouite/western-hat",
    "cl_soldato_s": "delapouite/flamethrower-soldier",
    "cl_tecnoprete": "delapouite/mecha-mask",
    "cl_inquisitore": "delapouite/jerusalem-cross",
    "cl_psionico": "lorc/psychic-waves",
    "cl_esploratore": "delapouite/astronaut-helmet",
    "cl_mercante_s": "delapouite/captain-hat-profile",
    "cl_assassino_s": "darkzaitzev/hooded-assassin",
    "cl_medicae": "delapouite/lab-coat",
    "cl_nobile_s": "delapouite/winged-scepter",
}

def estrai(nome):
    f = SRC / (nome + ".svg")
    if not f.exists():
        sys.exit(f"Icona mancante: {nome}")
    svg = f.read_text(encoding="utf-8")
    paths = re.findall(r'<path fill="#fff" d="([^"]+)"', svg)
    if not paths:
        sys.exit(f"Nessun tracciato in {nome}")
    return " ".join(paths)

dati = {k: estrai(v) for k, v in ICONE.items()}
autori = sorted({v.split("/")[0] for v in ICONE.values()})
blocco = ("/*ICONE-INIZIO*/\nconst ICONE=" + json.dumps(dati, separators=(",", ":")) +
          ";\nconst ICONE_AUTORI=" + json.dumps(autori) + ";\n/*ICONE-FINE*/")

html = HTML.read_text(encoding="utf-8")
nuovo, n = re.subn(r"/\*ICONE-INIZIO\*/.*?/\*ICONE-FINE\*/", lambda m: blocco, html, flags=re.S)
if n != 1:
    sys.exit("Segnaposto /*ICONE-INIZIO*/ ... /*ICONE-FINE*/ non trovato in index.html")
HTML.write_text(nuovo, encoding="utf-8")
print(f"{len(dati)} icone inserite ({sum(len(v) for v in dati.values())//1024} KB), autori: {', '.join(autori)}")
