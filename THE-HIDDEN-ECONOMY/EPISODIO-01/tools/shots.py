"""Genera src/HiddenEconomy/doc/shots.json: la lista de planos del EP01, sincronizada
frase a frase con la narración (timeline.json).

Cada frase i tiene uno o varios planos: (escena, params[, fracción de inicio dentro de la frase]).
En los params, "@N" (o "@N+0.5") = instante de la frase N en segundos locales del plano.
"""
import json, re, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
T = json.load(open(f"{ROOT}/src/HiddenEconomy/doc/timeline.json"))
S = T["sentences"]

CH = {
    "S02": ("ident", {}),
    "S03": ("chapter", {"num": "I", "title": "Pounds you could never hold"}),
    "S04": ("chapter", {"num": "II", "title": "The king who built a castle to watch one man"}),
    "S04B": ("chapter", {"num": "III", "title": "How a king counted his money"}),
    "S05": ("chapter", {"num": "IV", "title": "The price of the big ones"}),
    "S05B": ("chapter", {"num": "V", "title": "What the money actually bought"}),
    "S06": ("chapter", {"num": "VI", "title": "Building it was the cheap part"}),
    "S07": ("hold", {}),
    "S08": ("chapter", {"num": "VII", "title": "The money machine outside the walls"}),
    "S09": ("chapter", {"num": "VIII", "title": "When the castle ruins you"}),
    "S10": ("chapter", {"num": "IX", "title": "Let’s close the books"}),
    "S11": ("hold", {}),
}

ROCH = dict(castle="rochester", tod="night", siege=True, tents=False, flags="rebel", seed="roch")
ORF = dict(castle="orford", sea=True, cx=1000, cs=0.7, seed="orf")
FRAM = dict(castle="fram", flags="bigod", seed="fram", cs=1.0, cy=720)
CASTLES = [["ORFORD", 1414, "@100", None, "1160s"], ["DOVER", 6000, "@101", None, "1180s"], ["GAILLARD", 12000, "@102", None, "1196–98"], ["CONWY", 15000, "@103", None, "1280s"]]

D = {
    # ---------------------------------------------------------------- S01 COLD OPEN
    0: [("land", dict(ROCH, cam=[-60, 20, 1.18, 40, -10, 1.06], campfire=True, campfireX=1500, lt=["NOVEMBER 1215", ""], embers=True))],
    1: [("map", dict(from_="england", view="kent", pins=[["rochester", 0.6]], label="ROCHESTER", sub="south-east England", labelAt=0.9, zoomT=2.4))],
    2: [("land", dict(ROCH, tod="dusk", cam="panR", tre2=True, wallmen=4)),
        ("land", dict(ROCH, tod="dusk", cam=[180, -140, 1.55, 120, -160, 1.7], trePh=1.5, wallmen=3, days=42), 0.5)],
    3: [("king", dict(tent=True, act="dictate", label="25 NOVEMBER 1215")),
        ("writ", dict(head="Rex · 25 Nov. 1215", lines=[["To our officials, greeting.", 0.6]], size=60), 0.55)],
    4: [("writ", dict(lines=[["Send to us with all speed,", 0.1], ["by day and by night,", 0.7], ["forty of the fattest pigs…", 1.2]], cam=[1.12, 1.2, 140, 120, 70, 50], hl=[230, 470, 760, 1.5]))],
    5: [("pigs", dict(cam="panR", n=12, castle=True))],
    6: [("writ", dict(lines=[["…forty of the fattest pigs,", 0.0], ["of the sort least good for eating,", 0.4], ["to bring fire under the tower.", 1.6]], seal=2.2, cam=[1.12, 1.2, 0, 0, 0, -30]))],
    7: [("camp", dict(cam="push"))],
    8: [("land", dict(ROCH, cam=[0, -100, 1.6, 0, -140, 1.75], fire=True, embers=True, dark=0.15))],
    9: [("mine", dict(phase="dig", cam=[0, -260, 1.0, 0, 40, 1.05])),
        ("mine", dict(phase="props", cam=[260, 120, 1.5, 120, 110, 1.6]), 0.55)],
    10: [("mine", dict(phase="fat", cam=[-120, 120, 1.4, 60, 110, 1.5])),
         ("mine", dict(phase="fire", cam=[0, 60, 1.2, 0, 20, 1.3]), 0.5)],
    11: [("land", dict(ROCH, cam=[100, -60, 1.25, 120, -40, 1.32], collapse=0.6, siege=False, embers=True))],
    12: [("land", dict(ROCH, tod="dawn", fallen=True, siege=False, cam="pull", ash=True))],
    13: [("scale", dict(labels=["ONE CASTLE", "THE PRICE OF TAKING IT"])),
         ("ledger", dict(title="The cost of owning a castle", entries=[["To build", "£ ?", 0.4], ["To run, each year", "£ ?", 1.0]], left="Liber rationum\nanno Domini…"), 0.55)],
    14: [("title", dict(land=True, castle="keep", tod="dusk", text="COULD YOU GET RICH\nOWNING A MEDIEVAL CASTLE?", size=72))],
    # ---------------------------------------------------------------- S02
    15: [("pipe", dict(step="unroll", label="THE PIPE ROLLS", sub="royal accounts, 12th–13th c.")),
         ("ledger", dict(title="Expensae", entries=[["Stone", "", "@15+5.5"], ["Timber", "", "@15+6.2"], ["Wages", "", "@15+6.8"], ["Soldiers", "", "@15+7.6"]], left="what kings paid,\nline by line"), 0.35),
         ("ledger", dict(title="Expensae", entries=[["Stone", "", 0], ["Timber", "", 0], ["Wages", "", 0], ["Soldiers", "", 0]], left="what kings paid,\nline by line", cam=[1.3, 1.42, -260, -300, 0, -30]), 0.68)],
    16: [("build", dict(built=[0.15, 0.75], cam="push", fast=True))],
    17: [("garrison", dict(roles=["watch", "soldiers"], tod="dusk"))],
    18: [("manor", dict(mode="market", cam="panR"))],
    19: [("land", dict(castle="keep", tod="dusk", cam="pull", lord=True, lordX=420, seed="k1"))],
    20: [("ledger", dict(mode="open", cover="THE\nLEDGER", title="Anno Domini MCLXV", titleAt=1.5))],
    # ---------------------------------------------------------------- S03 MONEY
    21: [("coins", dict(mode="spin", speed=90))],
    22: [("manor", dict(mode="toll", cam="push"))],
    23: [("units", dict(step="lsd"))],
    24: [("units", dict(step="twenty"))],
    25: [("units", dict(step="twelve"))],
    26: [("units", dict(step="240"))],
    27: [("coins", dict(mode="spin", speed=40, cam="close", a0=30))],
    28: [("units", dict(step="ghost"))],
    29: [("ledger", dict(title="Compotus", entries=[["Summa", "xx li. vj s. viij d.", 0.4]], left="numbers on parchment,\nnot coins in a purse"))],
    30: [("coins", dict(mode="hand", cam="push", text="the silver penny", textAt=2.6))],
    31: [("coins", dict(mode="size", cam="push", text="a small, thin disc", textAt=0.6))],
    32: [("ledger", dict(title="j li.", entries=[["one pound", "= 240 pence", 0.6]], left="what the clerk wrote…")),
         ("coins", dict(mode="pile", counter=240, unit="PENNIES = £1", countT=2.8, fill=2.6), 0.42)],
    33: [("ledger", dict(cam=[1.25, 1.32, 0, -20, -30, -40], entries=[["Cautio", "", 0.5]]))],
    34: [("noconv", dict(step="slot"))],
    35: [("noconv", dict(step="cross"))],
    36: [("noconv", dict(step="fog", text="prices, wages and goods were not comparable"))],
    37: [("manor", dict(mode="market", cam="panL", label="PRICES · WAGES · GOODS", sub="a different economy"))],
    38: [("scale", dict(left="coins", right="coins2", labels=["MEDIEVAL MONEY", "MEDIEVAL MONEY"])),
         ("ledger", dict(full=True, title="We compare like with like", entries=[["What a king earned", "", "@38+3.4"], ["What a soldier was paid", "", "@38+5.4"], ["What other buildings cost", "", "@38+7.4"]], top=300, step=110), 0.45)],
    39: [("coins", dict(mode="pile", fill=3.5))],
    # ---------------------------------------------------------------- S04 ORFORD
    40: [("map", dict(from_="england", view="suffolk", glow="framlingham", region=["SUFFOLK", 2830, 2010], label="SUFFOLK", sub="eastern England", year="1160s", yearAt="@41"))],
    42: [("portrait", dict(who="bigod", note="POWERFUL · WEALTHY · INDEPENDENT", noteAt=3.0))],
    43: [("land", dict(castle="fram", flags="bigod", tod="day", riders=4, riderBanner="bigod", cam="panR", seed="big1"))],
    44: [("map", dict(from_="suffolk", view="suffolk", pins=[["framlingham", 1.4], ["bungay", 2.0]], label="BIGOD CASTLES", labelAt=1.2))],
    45: [("portrait", dict(who="henry", right=True))],
    46: [("king", dict(act="point", map=True, label="HENRY II", sub="sends a message"))],
    47: [("build", dict(castle="orford", built=[0.05, 0.9], sea=True, fast=True, cam="rise"))],
    48: [("map", dict(from_="suffolk", view="orford", pins=[["orford", 0.5], ["framlingham", 0.3]], year="1165", yearAt=0.9, zoomT=2.2)),
         ("build", dict(castle="orford", built=[0.1, 0.25], sea=True, cam="drift", cart=True), 0.6)],
    49: [("land", dict(ORF, tod="day", cam="push"))],
    50: [("exchequer", dict(mode="room", sheriff=True, label="THE EXCHEQUER", sub="royal treasury"))],
    51: [("pipe", dict(step="unroll", label="PIPE ROLLS")),
         ("pipe", dict(step="roll", cam=[1.2, 1.3, 0, 0, -40, -60]), 0.6)],
    52: [("ledger", dict(full=True, title="In operatione castelli de Oreford", entries=[["1165", "…", 0.5], ["1166", "…", 1.1], ["1167", "…", 1.7], ["1168–73", "…", 2.3]], top=280, step=100))],
    53: [("build", dict(castle="orford", built=0.92, sea=True, ditch=True, palisade=True, bridgeHi=True, cam="drift", labels=[["DITCH", 240, 880, 1.0], ["PALISADE", 260, 730, 1.9], ["BRIDGE", 1480, 700, 2.8]])),
         ("ledger", dict(title="Orford: total", entries=[["Castle, ditch,", "", 0.3], ["palisade & bridge", "", 0.7]], total=["Summa", "", 1.2], count=1413), 0.5)],
    54: [("ledger", dict(big="£1,414 9s 2d", bigAt=0.6, bigSize=110, bigSub="to the penny", title="Historic England", source="Source: Historic England, Orford Castle research")),
         ("ledger", dict(big="£1,414 9s 2d", bigAt=0, bigSize=110, bigSub="to the penny", cam=[1.45, 1.55, -250, -280, 0, -20]), 0.55)],
    55: [("coins", dict(mode="pile", counter=339470, approx=False, unit="SILVER PENNIES", countT=3.6, fill=3.4))],
    56: [("land", dict(ORF, tod="day", cam=[-200, 0, 1.0, 0, -20, 1.12], ships=True))],
    57: [("land", dict(ORF, tod="day", cam=[40, -140, 1.7, 40, -260, 1.85], fg=False))],
    58: [("plan", dict(step="square"))],
    59: [("plan", dict(step="orford"))],
    60: [("cutaway", {})],
    61: [("land", dict(ORF, tod="grey", wallmen=4, rain=True, cam="push"))],
    62: [("land", dict(ORF, tod="day", rival=True, cam=[200, -20, 1.2, 320, -40, 1.35]))],
    63: [("ledger", dict(big="£1,413", bigAt=0.1, lens=[1360, 470], cam=[1.1, 1.2, 0, -20, 0, 0]))],
    64: [("pipe", dict(step="unroll", cam=[1.1, 1.18, 0, 0, 0, -30]))],
    65: [("transport", dict(mode="cart", load="timber", note="royal timber · owed labour — not always in the accounts"))],
    66: [("bars", dict(items=[["ORFORD", 1414, 0.0]], max=2200, ext=0.6, bw=280))],
    67: [("ledger", dict(big="£1,400", bigAt=0.1))],
    68: [("scale", dict(q=True))],
    69: [("bars", dict(items=[["ORFORD", 1414, 0.0], ["?", 5000, 0.8, "ghost"], ["?", 9000, 1.4, "ghost"], ["?", 13000, 2.0, "ghost"]], max=15000))],
    # ---------------------------------------------------------------- S04B EXCHEQUER
    70: [("exchequer", dict(mode="room", cam="pull")),
         ("exchequer", dict(mode="top"), 0.5)],
    71: [("map", dict(view="westminster", from_="england", pins=[["london", 0.3]], routes=[["york", "london", 0.6], ["exeter", "london", 0.9], ["norwich", "london", 1.2], ["chester", "london", 1.5], ["lincoln", "london", 1.8]], label="TWICE A YEAR", sub="sheriffs come to account at Westminster", labelAt=0.4)),
         ("land", dict(castle="none", tod="dawn", riders=3, cam="panR", seed="rd1"), 0.6)],
    72: [("exchequer", dict(mode="room", cam=[0, 40, 1.15, 0, 20, 1.28]))],
    73: [("exchequer", dict(mode="word"))],
    74: [("exchequer", dict(mode="counters")),
         ("exchequer", dict(mode="counters", cam=[1.5, 1.6, 120, 160, -60, -80]), 0.5)],
    75: [("exchequer", dict(mode="top", cam=[1.35, 1.0, 0, 0, 0, 0]))],
    76: [("exchequer", dict(mode="room", sheriff=True, cam="drift")),
         ("exchequer", dict(mode="counters", cam=[1.3, 1.45, 60, 100, -40, -60]), 0.5)],
    77: [("writ", dict(lines=[["Receipt…", 0.4]], seal=1.6, cam=[1.0, 1.06, 0, 0, 0, 0]))],
    78: [("tally", dict(step="whole"))],
    79: [("tally", dict(step="notch")),
         ("tally", dict(step="split"), 0.5)],
    80: [("tally", dict(step="halves"))],
    81: [("tally", dict(step="sheriff"))],
    82: [("tally", dict(step="match", fake=True))],
    83: [("pipe", dict(step="sheets"))],
    84: [("pipe", dict(step="roll"))],
    85: [("pipe", dict(step="stack", title="THE PIPE ROLLS", titleAt=0.2))],
    86: [("pipe", dict(step="archive", label="THE NATIONAL ARCHIVES", sub="series E 372"))],
    87: [("ledger", dict(full=True, title="Oreford", entries=[["1165 …", "", 0.4], ["1166 …", "", 0.9], ["1167 …", "", 1.4]], top=300, step=100)),
         ("land", dict(ORF, tod="dawn", cam="pull", wind=90), 0.55)],
    # ---------------------------------------------------------------- S05 BIG ONES
    88: [("map", dict(from_="suffolk", view="south", pins=[["orford", 0.0], ["dover", 1.6]], routes=[["orford", "dover", 0.8]]))],
    89: [("land", dict(castle="dover", cliff=True, sea=True, ships=True, tod="day", cs=0.6, cy=640, cam="push", seed="dov", lt=["DOVER", "gateway from the continent"])),
         ("ledger", dict(title="Dover", entries=[["Henry II, late 1170s →", "", 0.3]], total=["Summa, c.", "", 1.0], count=6000), 0.5)],
    90: [("build", dict(castle="dover", built=[0.5, 0.85], cam="panL"))],
    91: [("bars", dict(items=[["GREAT TOWER", 3500, 0.3, None, "more than half"], ["REST", 2500, 0.8, "#7A6A54"]], max=4000, raw=True, title="DOVER · c. £6,000"))],
    92: [("portrait", dict(who="richard"))],
    93: [("map", dict(from_="channel", view="normandy", pins=[["rouen", 0.4], ["gaillard", 1.2]], riverHi="seine", year="1196–98", yearAt=1.6)),
         ("land", dict(castle="gaillard", rock=True, river=True, tod="dusk", cam="rise", cs=0.7, cy=600, seed="gai", lt=["CHÂTEAU GAILLARD", "above the Seine"])  , 0.45)],
    94: [("ledger", dict(title="Château Gaillard", entries=[["1196", "", 0.3], ["1197", "", 0.6], ["1198", "", 0.9]], total=["c.", "", 1.3], count=12000))],
    95: [("bars", dict(items=[["GAILLARD", 12000, 0.2, None, "c. 2 years"], ["?", 9000, 1.6, "ghost", "all his castles in England"]], max=13000, bw=300, gap=200))],
    96: [("portrait", dict(who="edward")),
         ("map", dict(from_="england", view="wales", pins=[["flint", 0.4], ["rhuddlan", 0.7], ["conwy", 1.0], ["beaumaris", 1.3], ["caernarfon", 1.6], ["harlech", 1.9]], label="NORTH WALES", labelAt=0.5), 0.4)],
    97: [("land", dict(castle="conwy", river=True, tod="day", cs=0.6, cam="panR", seed="cnw", lt=["CONWY", "castle + town walls"]))],
    98: [("ledger", dict(full=True, title="Conwy", entries=[["Castle and town walls, together", "c. £15,000", 0.3]], top=420))],
    99: [("ledger", dict(mode="open", cover="THE\nLEDGER", title="Castles", titleAt=1.4))],
    100: [("bars", dict(items=CASTLES, max=15000, title="CASTLE BUILDING COSTS (approx.)"))],
    102: [("bars", dict(items=CASTLES, max=15000, title="CASTLE BUILDING COSTS (approx.)", cam=[1.06, 1.12, -40, 20, 0, -20])), ],
    104: [("bars", dict(items=[[a, b, 0, c, d] for a, b, _, c, d in CASTLES], max=15000, notes=[["different kings · different decades", 0.4], ["prices rose in between", 2.6]]))],
    105: [("bars", dict(items=[[a, b, 0, c, d] for a, b, _, c, d in CASTLES], max=15000, trend=0.2))],
    106: [("land", dict(castle="conwy", river=True, tod="dusk", cs=0.6, cam="pull", seed="cnw")),
          ("portrait", dict(who="crown", name="ONLY ONE OWNER", title="could keep up"), 0.55)],
    107: [("title", dict(text="KINGS.", size=120))],
    # ---------------------------------------------------------------- S05B MATERIALS
    108: [("coins", dict(mode="scatter"))],
    109: [("three", dict(items=[["MATERIALS", "@109+1.3"], ["TRANSPORT", "@109+2.0"], ["PEOPLE", "@109+3.2"]]))],
    110: [("trades", dict(who="quarry", label="STONE"))],
    111: [("trades", dict(who="quarry", castle=True, cartSpeed=0, cam="pull"))],
    112: [("trades", dict(who="carver", label="DOORWAYS · WINDOWS · CARVING")),
          ("map", dict(from_="channel", view="channel", pins=[["caen", 0.3], ["dover", 0.6]], routes=[["caen", "dover", 0.8, "#C9A24A"]], label="FINE STONE FROM AFAR", sub="e.g. Caen stone, Normandy", labelAt=1.0), 0.5)],
    113: [("transport", dict(mode="both"))],
    114: [("transport", dict(mode="cart", stuck=True, cartSpeed=10, label="OVERLAND"))],
    115: [("transport", dict(mode="boat", boatSpeed=70))],
    116: [("map", dict(from_="england", view="ewc", pins=[["orford", 1.6], ["dover", 2.0], ["gaillard", 2.4], ["conwy", 2.8]], rivers=True, label="COASTS AND RIVERS", labelAt=0.5, zoomT=3)),
          ("land", dict(ORF, tod="day", cam="push", lt=["ORFORD", "on its estuary"]), 0.24),
          ("land", dict(castle="dover", cliff=True, sea=True, ships=True, tod="day", cs=0.6, cy=640, cam="pull", seed="dov", lt=["DOVER", "by the Channel"]), 0.42),
          ("land", dict(castle="gaillard", rock=True, river=True, tod="day", cam="drift", cs=0.7, cy=600, seed="gai", lt=["CHÂTEAU GAILLARD", "above the Seine"]), 0.58),
          ("land", dict(castle="conwy", river=True, tod="day", cs=0.6, cam="panR", seed="cnw", lt=["CONWY", "at the river mouth"]), 0.78)],
    117: [("build", dict(built=0.55, cam="drift", workers=4)),
          ("build", dict(built=0.55, cam=[520, -100, 1.6, 500, -160, 1.7], craneX=1460), 0.5)],
    118: [("trades", dict(who="roof", label="LEAD", sub="roofs and gutters"))],
    119: [("trades", dict(who="smith", label="IRON", sub="nails · hinges · bars · tools")),
          ("trades", dict(who="smith", items=True, cam="close"), 0.5)],
    120: [("build", dict(built=0.6, workers=9, cam="pull", cart=True))],
    121: [("trades", dict(who="master", label="MASTER MASONS", sub="designed and directed"))],
    122: [("trades", dict(who="hewer", label="HEWERS", sub="cut and shaped"))],
    123: [("trades", dict(who="layer", label="LAYERS", sub="set the stone"))],
    124: [("trades", dict(who="carpenter", label="CARPENTERS"))],
    125: [("trades", dict(who="smith", label="SMITHS", cam="close"))],
    126: [("trades", dict(who="lime", label="LIME-BURNERS"))],
    127: [("trades", dict(who="labour", label="LABOURERS", sub="carrying · digging · hauling", cam="panR"))],
    128: [("seasons", dict(season="autumn", label="THE BUILDING SEASON"))],
    129: [("seasons", dict(season="winter", cam="push"))],
    130: [("seasons", dict(season="spring", pay=True))],
    # ---------------------------------------------------------------- S06 RUNNING COSTS
    131: [("land", dict(castle="keep", tod="day", cam="push", seed="k2"))],
    132: [("ledger", dict(full=True, title="Building", entries=[["Once", "£ £ £", 0.4]], top=420))],
    133: [("ledger", dict(full=True, title="Owning", entries=[["Year 1", "£", 0.1], ["Year 2", "£", 0.4], ["Year 3", "£", 0.7], ["Year 4", "£", 1.0], ["…", "£", 1.3]], top=280, step=90))],
    134: [("land", dict(castle="keep", tod="grey", cam="drift", walkers=0, birdsN=8, seed="k3", lit=False, flags="none"))],
    135: [("garrison", dict(roles=["constable"], label="CONSTABLE", sub="commands the castle", tod="day"))],
    136: [("garrison", dict(roles=["porter"], label="PORTER", sub="keeps the gate", tod="day", cam="push"))],
    137: [("garrison", dict(roles=["watch"], label="WATCHMEN", tod="night"))],
    138: [("garrison", dict(roles=["servants"], label="SERVANTS", tod="day"))],
    139: [("garrison", dict(roles=["soldiers", "beacon"], tod="dusk", label="SOLDIERS", cam="pull"))],
    140: [("knight", dict(mode="refuse", label="NOT IN CASH…"))],
    141: [("knight", dict(mode="land", grant=True, label="…BUT IN LAND"))],
    142: [("knight", dict(mode="land", lord=True, cam="panR"))],
    143: [("knight", dict(mode="ride", label="CASTLE-GUARD")),
          ("garrison", dict(roles=["knight"], tod="day", days=40, daysT=4.2, daysLabel="DAYS ON THE WALLS"), 0.45)],
    144: [("garrison", dict(roles=["knight", "watch"], tod="dusk", cam="push"))],
    146: [("knight", dict(mode="pay", label="SCUTAGE-STYLE PAYMENT", cam="push"))],
    147: [("charter", {}),
          ("charter", dict(close=True), 0.45)],
    148: [("charter", dict(cam=[1.5, 1.0, -10, 0, -60, 0]))],
    149: [("machine", {})],
    150: [("garrison", dict(roles=["soldiers"], tod="day", days=365, daysT=5, cam="drift"))],
    151: [("map", dict(from_="england", view="midlands", pins=[["kenilworth", 0.4]], label="KENILWORTH", sub="the Midlands", labelAt=0.8)),
          ("land", dict(castle="kenilworth", river=True, tod="day", wallmen=6, cs=0.62, cam="push", seed="ken"), 0.42)],
    152: [("coins", dict(mode="two", text="2 pence a day", textAt=1.2))],
    153: [("calc", dict(lines=[["The clerks’ arithmetic", 0.3, "#8E2A1F"]], top=420))],
    154: [("calc", dict(lines=[["2d × 365 days", "@154"], ["= 730d", "@155"]]))],
    156: [("calc", dict(lines=[["2d × 365 days", 0], ["= 730d", 0], ["≈ £3 a year, per man", "@156"], ["× 6 men = £18 5s", "@157", "#8E2A1F"]], figs="@157"))],
    158: [("bars", dict(items=[["ORFORD", 1414, 0.2, None, "to build"], ["GARRISON", 18, 0.8, "#8E2A1F", "per year"]], max=1500, bw=280, gap=260))],
    159: [("bars", dict(items=[["Y1", 18, 0.1, "#8E2A1F"], ["Y2", 36, 0.4, "#8E2A1F"], ["Y3", 54, 0.7, "#8E2A1F"], ["Y4", 72, 1.0, "#8E2A1F"], ["Y5", 90, 1.3, "#8E2A1F"], ["Y6", 108, 1.6, "#8E2A1F"], ["Y7", 126, 1.9, "#8E2A1F"], ["Y8", 144, 2.2, "#8E2A1F"]], max=160, bw=120, gap=60, title="WAGES ALONE, YEAR AFTER YEAR"))],
    161: [("ledger", dict(full=True, title="Every year, also:", entries=[["Food", "", "@161"], ["Repairs: roofs, walls, gates", "", "@162"]], top=300, step=110))],
    163: [("land", dict(castle="keep", tod="day", riders=2, walkers=3, walkKits=[{"hat": "hood", "tool": "timber"}, {"hat": "cap", "tool": "sack"}, {"hat": "hood", "tool": "spear"}], cam="drift", seed="k11", lt=["WEAPONS · HORSES · FIREWOOD", ""]))],
    164: [("land", dict(castle="keep", tod="fire", siege=True, tre2=True, fire=True, embers=True, cam="push", seed="war"))],
    165: [("garrison", dict(roles=["soldiers"], many=True, tod="dusk", cam="pull", label="MORE MEN · HIGHER WAGES")),
          ],
    167: [("land", dict(castle="keep", tod="dusk", siege=True, army="royal", cam="panR", seed="war2", lt=["CROSSBOWMEN · ENGINEERS · SUPPLIES", ""]))],
    168: [("machine", dict(cam="pull"))],
    169: [("machine", dict(cam="hold", counter=True))],
    # ---------------------------------------------------------------- S07 RE-HOOK
    170: [("coins", dict(mode="flow")),
          ("land", dict(castle="keep", tod="dusk", cam="push", seed="rh"), 0.5)],
    171: [("land", dict(castle="keep", tod="dusk", cam=[0, -120, 1.6, 0, 0, 1.0], seed="rh"))],
    172: [("manor", dict(mode="overview", cam="panR", sheep=True))],
    # ---------------------------------------------------------------- S08 LORDSHIP
    173: [("ledger", dict(mode="close", title="The castle"))],
    174: [("ledger", dict(mode="open", cover="THE\nLORDSHIP", title="The lordship", titleAt=1.4, left="land · rents · mills\ncourts · markets", leftAt=1.8))],
    175: [("manor", dict(mode="overview", cam="pull", flows=True, label="LAND AND RIGHTS"))],
    176: [("manor", dict(mode="demesne", label="I · THE DEMESNE", sub="farmed with labour the peasants owed", sheep=True)),
          ("manor", dict(mode="plough"), 0.55)],
    177: [("manor", dict(mode="market", cam="push", label="GRAIN · WOOL · ANIMALS"))],
    178: [("ledger", dict(title="II · Rents", left="money · produce · labour", leftAt=0.6))],
    179: [("manor", dict(mode="rents", items=[["money", "@179+1.0"], ["produce", "@179+2.0"], ["days of work", "@179+3.0"]]))],
    180: [("manor", dict(mode="village", flows=True, cam="pull"))],
    181: [("ledger", dict(title="III · Monopolies", left="above all: the mill", leftAt=0.8))],
    182: [("manor", dict(mode="mill", cam="push", label="THE LORD’S MILL"))],
    183: [("manor", dict(mode="mill", queue=True, cam="panR"))],
    184: [("manor", dict(mode="millin", label="THE MILLER’S TOLL", sub="a share of the grain"))],
    185: [("manor", dict(mode="quern", label="HAND-MILLS")),
          ("manor", dict(mode="quern", seize=True, cam="pull"), 0.45)],
    186: [("manor", dict(mode="court", cam="push"))],
    187: [("manor", dict(mode="court", label="THE MANOR COURT"))],
    188: [("manor", dict(mode="court", items=[["boundaries", "@188"], ["debts", "@188+1.1"], ["stray animals", "@188+1.8"], ["bad ale", "@188+3.0"]], cam="drift"))],
    189: [("manor", dict(mode="court", fine=True, cam="push"))],
    190: [("ledger", dict(full=True, title="Perquisites of the court", big="the profits of justice", bigSize=80, bigAt=0.6))],
    191: [("manor", dict(mode="market", cam="panL"))],
    192: [("writ", dict(head="Royal charter", lines=[["…that he may hold a market", 0.4], ["and a fair…", 1.4]], seal=2.0)),
          ("manor", dict(mode="toll", label="TOLLS", sub="on everything sold"), 0.45)],
    193: [("manor", dict(mode="overview", castleS=0.4, castleX=1300, cam="pull"))],
    194: [("land", dict(castle="keep", tod="day", barns=True, cam="panR", seed="k4"))],
    195: [("land", dict(castle="keep", tod="dusk", cam=[0, -80, 1.2, 0, -140, 1.3], peasants=True, seed="k5"))],
    196: [("land", dict(castle="keep", tod="day", river=True, bridge=True, market=True, walkers=4, cam="drift", seed="k6"))],
    197: [("manor", dict(mode="hall", label="THE LORD’S HALL", sub="court and rents"))],
    198: [("manor", dict(mode="overview", flows=True, castleS=0.36, castleX=1300, cam="push"))],
    199: [("garrison", dict(roles=["soldiers", "constable"], tod="dusk", constableAct="point", cam="push"))],
    # ---------------------------------------------------------------- S09 RUIN
    200: [("land", dict(castle="keep", tod="grey", rain=True, cam="push", seed="k7"))],
    201: [("map", dict(from_="england", view="suffolk", pins=[["framlingham", 0.4]]))],
    202: [("armies", dict(label="1173", sub="the sons of Henry II rebel")),
          ("portrait", dict(who="bigod", note="JOINS THE REBELLION", noteAt=0.8), 0.55)],
    203: [("armies", dict(defeat=True, rain=True))],
    204: [("portrait", dict(who="henry", right=True))],
    205: [("writ", dict(head="Rex", lines=[["Framlingham", 0.4], ["to be pulled down.", 1.0]], seal=1.6)),
          ("land", dict(FRAM, tod="grey", ruin=[0, 0.8, 0.2, 3.0], cam="push", ash=True), 0.45)],
    206: [("ledger", dict(title="Bigod", left="his side of the ledger"))],
    207: [("build", dict(castle="fram", built=[0.2, 1.0], fast=True))],
    208: [("coins", dict(mode="flow"))],
    209: [("land", dict(FRAM, tod="grey", ruin=0.85, cam="pull")),
          ("ledger", dict(full=True, title="Bigod", entries=[["Years of building", "−", 0.2, "#8E2A1F"], ["Years of wages", "−", 0.6, "#8E2A1F"], ["Castle", "demolished", 1.2, "#8E2A1F"]], top=320, step=110), 0.45)],
    210: [("land", dict(ROCH, cam="push", tre2=False, siege=False))],
    211: [("map", dict(from_="south", view="kent", pins=[["rochester", 0.3]], year="1215", yearAt=0.5))],
    212: [("land", dict(ROCH, tod="dusk", wallmen=5, flags="rebel", siege=False, cam="push"))],
    213: [("land", dict(ROCH, tod="dusk", tre2=True, cam="panR"))],
    214: [("mine", dict(phase="dig", cam=[200, 120, 1.4, 260, 110, 1.5]))],
    215: [("pigs", dict(cam="panR", count=True))],
    216: [("land", dict(ROCH, cam=[100, -60, 1.25, 120, -40, 1.32], collapse=0.3, siege=False))],
    217: [("land", dict(ROCH, tod="dawn", fallen=True, siege=False, surrender=True, cam="pull"))],
    218: [("ledger", dict(full=True, title="Siege of Rochester", entries=[["Siege engines", "", 0.3], ["Miners", "", 0.8], ["Forty pigs", "", 1.3]], total=["Paid by", "the king", 2.0], top=300, step=100))],
    219: [("build", dict(castle="rochester", built=[0.6, 0.95], cam="drift"))],
    220: [("title", dict(text="THE HIDDEN ECONOMICS\nOF CASTLES", size=80))],
    221: [("map", dict(view="england", flows="london", label="A KINGDOM’S REVENUE")),
          ("portrait", dict(who="crown", name="FOR A KING", title="an investment in control"), 0.5)],
    222: [("scale", dict(tip=None, labels=["CASTLE", "RISK"]))],
    223: [("manor", dict(mode="overview", castleS=0.36, castleX=1300, label="IN PEACE", sub="it protected his income"))],
    224: [("land", dict(castle="keep", tod="fire", fire=True, embers=True, cam="push", seed="k8", lt=["IN WAR", "it could cost him everything"]))],
    # ---------------------------------------------------------------- S10 VERDICT
    225: [("ledger", dict(mode="close", title="Summa"))],
    227: [("title", dict(land=True, castle="keep", tod="dusk", text="COULD YOU GET RICH\nOWNING A MEDIEVAL CASTLE?", size=70))],
    228: [("land", dict(castle="keep", tod="dusk", cam="hold", birds=False, seed="k9"))],
    230: [("ledger", dict(full=True, title="A lord’s ledger", entries=[["The castle", "£ £ £ £ £", 0.4, "#8E2A1F"], ["Wages", "£", 1.0], ["Food", "£", 1.4], ["Repairs", "£", 1.8]], top=300, step=100))],
    231: [("land", dict(ORF, tod="dawn", cam="push", lt=["ORFORD", "c. £1,400"]))],
    232: [("bars", dict(items=[[a, b, 0.1 + i * 0.3, c, d] for i, (a, b, _, c, d) in enumerate(CASTLES)], max=15000))],
    233: [("calc", dict(lines=[["Every single day:", 0.2], ["wages", "@233+3.1"], ["food", "@233+3.9"], ["repairs", "@233+4.5"]], top=300))],
    234: [("manor", dict(mode="overview", castleS=0.4, castleX=1300, cam="pull")),
          ("manor", dict(mode="mill", cam="drift", label="LAND · MILLS · COURTS · MARKETS"), 0.5)],
    235: [("scale", dict(left="coins", right="castle", labels=["WEALTH", "CASTLE"]))],
    236: [("land", dict(castle="keep", tod="dusk", lord=True, lordX=500, cam="pull", seed="k10"))],
    237: [("land", dict(FRAM, tod="grey", ruin=0.9, cam="push", birdsN=8))],
    238: [("title", dict(text="EVERY ERA HAD A PRICE", size=84))],
    239: [("coins", dict(mode="spin", speed=50)),
          ("pigs", dict(cam="panR", castle=True, tod="dawn"), 0.45)],
    # ---------------------------------------------------------------- S11 TEASER
    240: [("build", dict(built=[0.4, 0.6], workers=8))],
    241: [("trades", dict(who="smith", label="NEXT LEDGER", sub="the medieval blacksmith"))],
    242: [("coins", dict(mode="hand", text="how much did they take home?", textAt=0.3))],
    243: [("ledger", dict(mode="open", cover="THE\nSMITH", title="Next: the blacksmith", titleAt=1.4))],
    244: [("title", dict(text="EVERY ERA HAD A PRICE", size=84))],
    245: [("end", {})],
}

LT_SCENES = {"land"}

shots = []
cards = {c["scene"]: c for c in T["cards"]}
done_cards = set()
prev_end_floor = 0.0
for i, s in enumerate(S):
    sc = s["scene"]
    if sc in cards and sc not in done_cards:
        c = cards[sc]
        k, p = CH[sc]
        shots.append(dict(s=c["start"], e=c["start"] + c["dur"], k=k, p=dict(p), x=0.6 if k != "hold" else 0.3, card=True))
        done_cards.add(sc)
        prev_end_floor = c["start"] + c["dur"]
    if i not in D:
        continue
    dur = s["end"] - s["start"]
    for j, spec in enumerate(D[i]):
        k, p = spec[0], dict(spec[1])
        frac = spec[2] if len(spec) > 2 else 0.0
        if j == 0:
            st = 0.0 if i == 0 else max(prev_end_floor, s["start"] - 0.3)
        else:
            st = s["start"] + frac * dur
        if "from_" in p:
            p["from"] = p.pop("from_")
        shots.append(dict(s=round(st, 3), e=None, k=k, p=p, x=None, sent=i))

# fin de cada plano = inicio del siguiente
for a, b in zip(shots, shots[1:]):
    if a["e"] is None:
        a["e"] = b["s"]
shots[-1]["e"] = T["total"]

# transiciones
for idx, sh in enumerate(shots):
    if sh["x"] is None:
        prev = shots[idx - 1] if idx else None
        if prev is None:
            sh["x"] = 0.0
        elif prev.get("card"):
            sh["x"] = 0.6
        elif prev["k"] == sh["k"]:
            sh["x"] = 0.0
        elif sh.get("sent", 99) < 15:
            sh["x"] = 0.15
        else:
            sh["x"] = 0.4

# resolver "@N" a segundos locales (t=0 al empezar a verse el plano, incluida la fusión)
def res(v, sh):
    if isinstance(v, str) and v.startswith("@"):
        m = re.match(r"@(\d+)([+-][\d.]+)?", v)
        n = int(m.group(1)); off = float(m.group(2) or 0)
        return round(S[n]["start"] + off - (sh["s"] - sh["x"]), 2)
    if isinstance(v, list):
        return [res(x, sh) for x in v]
    if isinstance(v, dict):
        return {k: res(x, sh) for k, x in v.items()}
    return v

out = []
for sh in shots:
    p = res(sh["p"], sh)
    if p.pop("lt", None) is not None:
        pass
    out.append(dict(s=sh["s"], e=round(sh["e"], 3), k=sh["k"], p=p, x=sh["x"]))

# rótulos (lower thirds) de "land": se pasan como labels estándar
for sh, orig in zip(out, shots):
    lt = orig["p"].get("lt")
    if lt:
        sh["p"]["lt"] = lt

json.dump(dict(total=T["total"], shots=out), open(f"{ROOT}/src/HiddenEconomy/doc/shots.json", "w"), ensure_ascii=False)
durs = [o["e"] - o["s"] for o in out]
print(len(out), "planos; media %.2fs; máx %.2fs" % (sum(durs) / len(durs), max(durs)))
for o, d in zip(out, durs):
    if d > 7.5 and o["k"] not in ("end",):
        print("  largo:", round(o["s"], 1), o["k"], round(d, 1))
    if d < 1.0:
        print("  corto:", round(o["s"], 1), o["k"], round(d, 2))
