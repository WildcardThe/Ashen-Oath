#!/usr/bin/env python3
"""Builds graftsworn_faction_prompts.txt + prompts_structures/structures_graft.txt in the house format."""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
ID = 'graft'
NAME = 'THE GRAFTSWORN'
SHORT = 'GRAFTSWORN'
SEP = '-' * 100
HSEP = '#' * 100

LOOK = ("Every Graftsworn thing is cold, heavy and half-machine: matte black armour plates, bare gunmetal and brushed steel "
        "bionic limbs with exposed pistons and copper cabling, riveted iron, soot and oil stains, a black anvil with a single "
        "glowing red lens set in its face, ringed by a broken half-gear, as their emblem, cold red lens-light in eyes and "
        "machines, white-blue electric arcs, white-hot orange forge glow and venting steam.")
STYLE = ("Everything in the style of cyborg warrior-smiths: matte black armour plate and riveted dark iron, bare gunmetal "
         "pistons, copper cables and pipes, smokestacks venting steam, the black-anvil-and-red-lens emblem, cold red lens-lights "
         "and orange forge glow.")
LIGHT = "cold grey storm light from the upper left, warm orange forge glow and small red lens-lights"
LAND = ("a black iron-sand plateau on a storm-lashed forge world: jagged rust-red ore crags, towering smokestacks and glowing "
        "orange slag rivers in the distance, a bruised grey-green storm sky with far lightning, black basalt causeways between "
        "the plots")
PLOT = "black iron sand with dark basalt slabs and a few rusted bolts"

out = []
w = out.append

# ------------------------------------------------------------------ header
w(f"ASHEN OATH — NEW FACTION: {NAME}  (code: {ID})")
w("=" * 100)
w("""
Names, emblems and designs are original (no trademarked names, symbols or logos), inspired by:
  - THE GRAFTSWORN — a clan-based brotherhood of grim armoured warrior-giants who despise the weakness of flesh and replace
    their own bodies, piece by piece, with machine parts: bionic arms and legs, steel faces with red lens eyes, mechanical
    servo-arms, and finally, when the body fails, a war-walker sarcophagus that carries the warrior on forever.

What the inspiration looks like (and what we keep from it):
  - black power armour with bare steel/gunmetal bionics — we keep: matte black plate + gunmetal limbs, copper cables
  - warriors with mechanical arms, legs and faces; leaders with servo-arm harnesses — we keep: grafts get heavier with rank
  - heavy shielded armour squads, tanks, ancient walker-sarcophagi — we keep: Anvil Guard, Furnace Tanks, the Entombed
  - a harsh iron world, clan companies, a creed that flesh is weak — we keep: Cinder Wastes homeland, clan halls, the creed
  - what we change: our own name, our own emblem (a black anvil with one red lens, ringed by a broken half-gear), our own
    clan names, colours with copper and red lens-light, and our own creatures and buildings.

Each part matches what the current factions have, in the order you would make it:
  1. Town design picture + the same town empty (the 13-plot plan, with Forge and Grail monument)
  2. 28 town building pictures, each copied from the design picture
  3. Creatures: 5 tiers, basic and upgraded, picture + movement sheet + attack sheet (2 of the 5 are ranged)
  4. Two commanders: avatar, map look, map movement, battlefield look, idle, casting
  5. Map town (3 levels: fort, citadel, castle) and faction crest
  6. Homeland terrain: ground texture (2), tree, tree cluster, mountain, rocks, log, river, lake, road
  7. Battle horizons (open field + siege), city wall strip (3 states), main keep, siege cannon
  8. Town music, mage guild room, closed mini-vault
  9. Grail puzzle window and cover
 10. Mines and map structures for the new homeland: a separate file, prompts_structures/structures_graft.txt
     (the same 71 objects as the other homelands)

Every prompt is complete on its own: copy and paste it as it is.

FILE NAMES
  Name each picture with the code in [brackets] (for example graft_hall1.jpg, graft_cr3u_attack.jpg). If you forget,
  send them anyway; I will sort them by eye.

HOW TO GENERATE (important for cutting the pictures into the game)
  - Town design picture and empty town: 16:9, 1376 x 768. Make the design picture first, then the empty one by EDITING it.
  - Buildings: attach the design picture to every building prompt. 1376 x 1376, one building on plain flat medium grey.
    Make the fully built level first (the one in the design picture), then the lower levels by EDITING it.
  - Creatures: make the PICTURE first and attach it as the reference for its movement and attack sheets; attach the basic
    creature as the reference for the upgraded one.
  - Sprite sheets: 5 columns x 5 rows = 25 frames, left to right, top to bottom, no grid lines, no text, the same size and
    the same ground line in every cell.
  - Commanders: make the avatar or battlefield look first and attach it as the reference for the others.
  - Map pictures (commander mount or vehicle, town) carry a PLAIN BLANK WHITE banner: the game paints it in the player's colour.
  - Black armour on grey: keep the medium grey background (#808080) plain and even; a thin rim light on the black armour
    helps me cut it out cleanly.
  - If you have two good versions of something, send both and I will pick.
""")

w(HSEP)
w(NAME)
w(HSEP)
w("")
w("Inspired by: a clan-based brotherhood of armoured warrior-giants who see the flesh as weakness and replace their bodies, piece by piece, with machines; the oldest of them live on inside war-walker sarcophagi.")
w("Lore: Their world is iron sand, acid storms and furnaces that never go out. When their first Forgefather fell, the clans swore that no weakness of the body would ever cost them a battle again. Since then every wound is an excuse for a graft: an arm of steel, a lens for an eye, a pump for a heart. The oldest are more machine than man. They do not laugh, they do not forget, and they do not stop. Creed: \"The flesh fails. The graft endures.\"")
w("Play style: Slow, very tough and relentless. Heavy armour everywhere, bionics that shrug off wounds, armour-melting fusion guns, shield-wall veterans that never break, furnace tanks, and an ancient walker that refuses to die.")
w("Home ground: Cinder Wastes (black iron sand, rust-red ore crags, slag rivers, acid storms) · rare resources: adamantium and plasteel · clans: Clan Varrow, Clan Druhm, Clan Askel · town names: Anvilhold, Draumund's Forge, Cinderdeep")
w("Look of the whole faction: " + LOOK)
w("")
w("Suggested faction trait: GRAFTS — after each battle the commander's surviving creatures heal fully (their machine parts are repaired), and each creature stack keeps 1 extra hit point per 5 creatures (iron bodies).")
w("Suggested faction skill: Augmetics (like the other faction skills): basic +5% / advanced +10% / expert +15% hit points to all Graftsworn creatures.")

# ------------------------------------------------------------------ 1. town design
w("")
w(SEP); w(f"{SHORT} 1. TOWN DESIGN PICTURE AND EMPTY TOWN"); w(SEP)
w("""The design picture is the whole town with its thirteen fully built buildings painted into the landscape. It fixes where every
building stands and how it looks; the building prompts below copy it. The empty town (picture 2) is the town before
anything is built: the game places the buildings back onto it.
THE PLAN (the same for every faction):
  BACK ROW   (ground line at 40% of the height):  Mage Guild 15% across · CASTLE 50% (widest) · GRAIL MONUMENT 85%
  MIDDLE ROW (ground line at 64%):  Town Hall 12% · Dwelling 5 31% · Dwelling 4 50% · Forge 69% · Recruitment Office 88%
  FRONT ROW  (ground line at 90%):  Dwelling 1 12% · Dwelling 2 31% · Trade Exchange 50% · Dwelling 3 69% · Supply Depot 88%
""")

# building data: code, label, plot name, ground line, size, top-level description, lower levels
B = {
 'mg':    ('BACK LEFT', '15%', '40%', 'MAGE GUILD (level 5)', 'tall and slim',
           'Cogitator Spire: a tall slim tower of black riveted iron wrapped in thick copper cables, rings of humming data-drums stacked up its length, crowned by a cage holding a huge glowing red lens and crackling white-blue arcs.'),
 'castle':('BACK CENTRE', '50%', '40%', 'CASTLE', 'the widest building in town, about a third of the town width',
           'Anvilhold: a massive black iron fortress built into a rust-red crag, three squat riveted towers topped with heavy cannons and smokestacks, a giant piston-driven gate shaped like an anvil face with a single red lens above it, steam venting from the walls.'),
 'grail': ('BACK RIGHT', '85%', '40%', 'GRAIL MONUMENT', 'tall and striking, the crowning monument',
           'The Heartforge Eternal: a colossal mechanical heart of brushed steel and copper held in a tall open cage-tower of black iron, pumping white-hot molten metal through glass pipes into the ground, red lens-lights around it, steam and slow white-blue arcs.'),
 'hall':  ('MIDDLE 1', '12%', '64%', 'TOWN HALL (Capitol)', 'large',
           'Clan Moot of the Forgefathers: a great black iron hall with a stepped riveted roof, three tall smokestacks, a huge round gear-window glowing red, iron statues of armoured cyborg ancestors flanking wide steps.'),
 'dw5':   ('MIDDLE 2', '31%', '64%', 'DWELLING 5: VAULT OF THE ETERNAL', 'large',
           'Vault of the Eternal, home of the Entombed: a tall armoured shrine-hangar of black iron with a huge armoured door, a giant war-walker sarcophagus visible inside under hanging chains and cranes, red lights and steel honour plaques.'),
 'dw4':   ('MIDDLE 3', '50%', '64%', 'DWELLING 4: HAMMERFALL ASSEMBLY', 'large',
           'Hammerfall Assembly, home of the Furnace Tanks: a wide tank-works hangar with a sliding iron door, a black tank on an assembly gantry inside, smokestacks and a big overhead crane.'),
 'forge': ('MIDDLE 4', '69%', '64%', 'FORGE (war machines)', 'medium',
           'War Machine Foundry: a squat foundry of dark iron with glowing orange furnace mouths and a tall chimney, cranes and rails, a half-built tracked bombard standing in front of its doors.'),
 'tavern':('MIDDLE 5', '88%', '64%', 'RECRUITMENT OFFICE', 'medium',
           'Clan Muster House: a sturdy iron hall with a smoking chimney, clan banners and steel honour plaques on the walls, a rack of spare bionic arms by the door and red lamps.'),
 'dw1':   ('FRONT 1', '12%', '90%', 'DWELLING 1: HALL OF THE STEELSWORN', 'medium',
           'Hall of the Steelsworn, home of the Grafted Brethren: an iron barracks with a grafting theatre under a glass skylight, surgical arms hanging inside, spare steel limbs on racks and a small training yard.'),
 'dw2':   ('FRONT 2', '31%', '90%', 'DWELLING 2: MELT RANGE', 'medium',
           'Melt Range, home of the Cinder Gunners: a firing range behind a scorched iron wall, molten target plates glowing orange, racks of heavy fusion guns and cooling tanks.'),
 'market':('FRONT 3', '50%', '90%', 'TRADE EXCHANGE', 'medium',
           'Salvage Exchange: an open iron yard under riveted canopies, stacks of salvaged armour plates, machine parts and ingots, a big hanging steel scale and a small crane.'),
 'dw3':   ('FRONT 4', '69%', '90%', 'DWELLING 3: HALL OF THE UNBROKEN', 'medium',
           'Hall of the Unbroken, home of the Anvil Guard: a heavy blockhouse of black iron with tall armoured doors, giant tower shields and massive piston hammers mounted on the walls.'),
 'depot': ('FRONT 5', '88%', '90%', 'SUPPLY DEPOT', 'small',
           'Ore Stockpile: a fenced iron yard with ore heaps, sealed crates, fuel drums and a squat storage silo.'),
}

design = ("Town screen panorama of a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty detail, in the style "
          "of a classic fantasy strategy town screen, 16:9, 1376 x 768, no text, no characters, no creatures. CAMERA: a fixed high "
          "three-quarter view looking slightly down onto the town, about 30 degrees above the ground, centred, horizon at about 22% "
          "from the top; every building faces the camera squarely, nearer buildings lower and larger, all on the same ground with "
          f"correct perspective and matching shadows, {LIGHT}. THE LAND: {LAND}. THE TOWN: thirteen buildings in the style of "
          "cyborg warrior-smiths: matte black armour plate and riveted dark iron, bare gunmetal pistons, copper cables and pipes, "
          "smokestacks venting steam, the black-anvil-and-red-lens emblem, cold red lens-lights and orange forge glow, standing on "
          "thirteen flat plots in three rows with open ground and paths around every building, no building touching or hiding another:")
w(f"[{ID}_town_design]   PICTURE 1 — the town with all 13 buildings")
w(design)
for k in ['mg', 'castle', 'grail', 'hall', 'dw5', 'dw4', 'forge', 'tavern', 'dw1', 'dw2', 'market', 'dw3', 'depot']:
    plot, x, g, lab, size, d = B[k]
    w(f" - {plot} ({x} across, ground line {g}): {lab} — {size}: {d}")
w("Keep the left and right edges calm. Even, readable lighting; every building clearly separated from its neighbours.")
w("")
w(f"[{ID}_town_empty]   PICTURE 2 — EDIT of picture 1")
w(f"Edit the attached town picture: remove every building and leave only the land — {LAND} — with the empty flat plots and the "
  f"paths exactly where they were, the same camera, light, colours and size (1376 x 768). Where a building stood, paint plain {PLOT}. "
  "No buildings, no ruins, no characters, no text.")

# ------------------------------------------------------------------ 2. buildings
w("")
w(SEP); w(f"{SHORT} 2. TOWN BUILDINGS (attach the design picture to every prompt)"); w(SEP)
w(f"""RULES FOR EVERY BUILDING (already inside every prompt)
 - One building alone on a plain flat medium grey background (#808080) reaching every edge, standing on a small patch of
   {PLOT}, the patch the size of its plot. No other buildings, no characters, no text.
 - CAMERA, identical for all: the same high three-quarter view as the design picture, about 30 degrees above the ground.
 - 1376 x 1376, the building centred and filling about 80 percent of the width; crisp outline, no smoke or glow haze
   spreading onto the grey (keep the steam short and close to the building).
 - Levels of the same building share the SAME footprint, ground point and turn. Make the top level first, then the
   lower levels by EDITING it.
""")

def bprompt(k, body):
    plot = B[k][0]
    return ("Single building for the town screen of a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty "
            "detail, isolated on a plain flat medium grey background (#808080) reaching every edge, standing on a small patch of "
            f"{PLOT} the size of its plot, no other buildings, no characters, no text. CAMERA: high three-quarter view about 30 degrees "
            f"above the ground, {LIGHT}; the building faces the camera squarely, front face parallel to the bottom of the picture, "
            f"exactly as it stands on the {plot} plot of the attached town picture. 1376 x 1376, centred, filling about 80 percent "
            "of the width; crisp outline, no glow haze or smoke spreading onto the grey. THE BUILDING: " + body + " " + STYLE)

def top(k):
    return "copy it from the attached picture — " + B[k][5]

blist = [
 ('castle', 'Castle — Anvilhold', None, top('castle')),
 ('citadel', 'Citadel — Black Rampart', 'castle', 'the same castle one level lower: the central anvil gate and walls with two squat towers, no cannons on the towers, fewer smokestacks, the same footprint.'),
 ('fort', 'Fort — Iron Bulwark', 'castle', 'the same castle at its first level: only the central anvil-faced gate and a low riveted iron wall, no towers, simpler and lower, the same footprint.'),
 ('hall3', 'Town Hall 3 (Capitol) — Clan Moot of the Forgefathers', None, top('hall')),
 ('hall2', 'Town Hall 2 (City Hall) — Hall of the Clan-Council', 'hall3', 'the same hall one level lower: the same footprint and front, a little smaller and plainer, only one smokestack and no ancestor statues.'),
 ('hall1', 'Town Hall 1 — Clan Hall', 'hall3', 'the same hall at its first level: a modest riveted iron building on the same footprint, only the ground floor, the door and one small chimney.'),
 ('mg5', 'Mage Guild level 5 — Cogitator Spire', None, top('mg')),
 ('mg4', 'Mage Guild level 4', 'mg5', 'the same tower one level lower: the same base and footprint, one ring of data-drums fewer, the red lens smaller.'),
 ('mg3', 'Mage Guild level 3', 'mg5', 'the same tower two levels lower: shorter, two rings of data-drums, a small red lens on top, no arcs.'),
 ('mg2', 'Mage Guild level 2', 'mg5', 'the same tower three levels lower: a short iron tower with one ring of data-drums and a red lamp on top.'),
 ('mg1', 'Mage Guild level 1 — Logic Engine', 'mg5', 'the same tower at its first level: a squat iron shrine-cabinet of humming data-drums with copper cables and one red lamp, on the same footprint.'),
 ('tavern', 'Recruitment Office — Clan Muster House', None, top('tavern')),
 ('market', 'Trade Exchange — Salvage Exchange', None, top('market')),
 ('depot', 'Supply Depot — Ore Stockpile', None, top('depot')),
 ('forge', 'Forge (War Machines) — War Machine Foundry', None, top('forge')),
 ('grail', 'Grail monument — The Heartforge Eternal', None, top('grail')),
 ('dw1u', 'Dwelling 1 upgraded — Hall of the Steelsworn', None, top('dw1')),
 ('dw1', 'Dwelling 1 — Grafting Theatre', 'dw1u', 'the same building one level lower: a low iron grafting theatre with a glass skylight and surgical arms inside, a few spare steel arms on a rack, no training yard.'),
 ('dw2u', 'Dwelling 2 upgraded — Melt Range', None, top('dw2')),
 ('dw2', 'Dwelling 2 — Cinder Range', 'dw2u', 'the same building one level lower: a short scorched iron wall with two glowing target plates and one gun rack, smaller and plainer.'),
 ('dw3u', 'Dwelling 3 upgraded — Hall of the Unbroken', None, top('dw3')),
 ('dw3', 'Dwelling 3 — Anvil Barracks', 'dw3u', 'the same building one level lower: a squat iron blockhouse with one armoured door and a single tower shield on the wall.'),
 ('dw4u', 'Dwelling 4 upgraded — Hammerfall Assembly', None, top('dw4')),
 ('dw4', 'Dwelling 4 — Furnace Works', 'dw4u', 'the same building one level lower: a smaller tank shed with an open iron door, a tank hull without its turret inside, one smokestack, no overhead crane.'),
 ('dw5u', 'Dwelling 5 upgraded — Vault of the Eternal', None, top('dw5')),
 ('dw5', 'Dwelling 5 — Sarcophagus Crypt', 'dw5u', 'the same building one level lower: a lower armoured crypt of black iron with a heavy door half open, an empty walker sarcophagus frame inside, chains and a single red light.'),
]
plotkey = {'citadel': 'castle', 'fort': 'castle', 'hall3': 'hall', 'hall2': 'hall', 'hall1': 'hall'}
for code, label, parent, body in blist:
    k = plotkey.get(code) or re.sub(r'\d$', '', code) if code.startswith(('mg', 'hall')) else plotkey.get(code, code.rstrip('u') if code.startswith('dw') else code)
    if code.startswith('mg'): k = 'mg'
    if code.startswith('hall'): k = 'hall'
    tag = '(copy it from picture 1: make this one first)' if parent is None else f'(EDIT of [{ID}_{parent}])'
    w(f"[{ID}_{code}]   {label}   {tag}")
    w(bprompt(k, body))
    w("")

# ------------------------------------------------------------------ 3. creatures
w(SEP); w(f"{SHORT} 3. CREATURES"); w(SEP)
w("Ranged units: Cinder Gunners / Meltwright Gunners, Furnace Tanks / Hammerfall Tanks.")
w("Black armour reads best with a thin cold rim light on its edges; keep the grey background plain.")
w("")

def still(d):
    return ("Single creature for a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty detail, realistic "
            f"proportions. {d} Full body, three-quarter side view facing right. Plain flat medium grey background, even light from "
            "the upper left, a thin cold rim light on the black armour, no ground, no shadow, no text.")
def sheet(kind, d, act):
    return (f"Sprite sheet for a game, 5 columns by 5 rows, 25 frames, one continuous {kind} of the same creature in every frame: "
            f"{d} {act} Same size and same ground line in every cell, three-quarter side view facing right, painted grimdark "
            "digital art, plain flat medium grey background, no grid lines, no text.")

C = [
 (1, 'GRAFTED BRETHREN', 'STEELSWORN BRETHREN', 'melee, walks, small',
  'Tier 1 · melee · tough for its tier · Graft: regenerates 3 hit points at the start of its turn · growth 10 a week · upgraded: +1 Attack, +2 Defence, regenerates 5.',
  'A huge warrior in matte black power armour, his left arm replaced by a bare gunmetal bionic arm with exposed pistons and copper cables, a helmet with round red eye-lenses and a grilled breathing mask, the black anvil emblem with a red lens on his shoulder pad, holding a heavy chain-toothed sword in the bionic hand and a short pistol in the other.',
  'A huge warrior more machine than man: both arms and one leg bare gunmetal bionics with pistons and copper cables, the left half of his face a riveted steel plate with a glowing red lens eye, matte black armour with extra steel plates bolted on, holding a heavy power axe whose head crackles with white-blue energy, thick cables running from his backpack into his spine.',
  'MELEE ATTACK', 'He steps in and brings the weapon down in a crushing overhead blow, then a backhand punch with the bionic fist, orange sparks and a flash of white-blue at the hit around frame 13, then returns to guard.',
  'A heavy, steady stomping march forward, the servos in the bionic limbs twitching, the weapon held low, steam puffing from the backpack.'),
 (2, 'CINDER GUNNERS', 'MELTWRIGHT GUNNERS', 'RANGED, walks, small',
  'Tier 2 · RANGED (10 shots) · fusion shots ignore 40% of the target\'s Defence · growth 7 a week · upgraded: 12 shots, +2 damage, ignore 60%.',
  'A huge warrior in matte black power armour with a steel bionic leg brace, his right arm a bare gunmetal bionic fused directly to a heavy fusion gun with glowing orange heat vents, a single red targeting lens over one eye of his helmet, ammo cables running from his backpack into the gun.',
  'A huge warrior in matte black power armour, both arms gunmetal bionics holding a twin-barrelled heavy fusion cannon with glowing orange coils, a cooling tank on his back venting white steam, a full steel faceplate with a cluster of three red targeting lenses.',
  'RANGED ATTACK', 'He plants his feet and braces, the gun\'s vents glow white-hot, then he fires a searing beam of white-orange fusion heat from frame 10 to 16, heat haze and recoil shaking him, then the vents cool back to dull red and steam hisses out.',
  'A heavy, steady march forward, the gun held across the body, its vents glowing softly, steam puffing from the backpack.'),
 (3, 'ANVIL GUARD', 'UNBROKEN ANVIL GUARD', 'melee, walks, big (two hexes)',
  'Tier 3 · melee · two-hex · Shield Wall: takes 25% less damage from ranged attacks · never loses morale · growth 4 a week · upgraded: +2 Attack, +3 Defence, 35% less ranged damage.',
  'A massive hulking warrior in towering slab-sided black armour much bulkier than normal power armour, riveted steel plates and exposed pistons at every joint, a heavy riveted tower shield in one hand and a huge piston-driven thunder hammer in the other, a small red-lensed helmet sunk between huge shoulders, steam venting from vents on the back.',
  'A massive hulking warrior in ornate slab-sided black armour edged with gunmetal and battle scars, a huge piston-driven power fist on one arm crackling with white-blue energy, a heavy tower shield bolted to the other forearm, a small rotary gun on one shoulder, a glowing red lens grille for a face, steel honour plaques chained to the armour.',
  'MELEE ATTACK', 'He raises the shield, steps in and smashes down with the hammer or fist, pistons firing, a white-blue shockwave and sparks bursting at the hit around frame 13, then he settles back behind the shield.',
  'A slow, very heavy march forward behind the raised shield, the ground jolting with each step, pistons pumping, steam venting.'),
 (4, 'FURNACE TANKS', 'HAMMERFALL TANKS', 'RANGED, rolls, big (two hexes)',
  'Tier 4 · RANGED (8 shots) · siege shells hit the target and its neighbours for half damage · two-hex · growth 2 a week · upgraded: +3 Attack, 10 shots, +4 Defence.',
  'A heavy tracked battle tank of riveted black armour plates and bare gunmetal, a squat turret with a short thick siege cannon whose muzzle glows orange, two smokestacks on the back pouring soot, the black anvil emblem with a red lens painted on the side, red lens searchlights at the front.',
  'A bigger, longer heavy tank on double tracks with extra bolted armour slabs, a large turret with twin heavy siege cannons glowing orange at the muzzles, small sponson guns on both sides, a folded mechanical crane arm on top, three smokestacks pouring soot, red lens searchlights.',
  'RANGED ATTACK', 'The turret steadies, the muzzle glows brighter orange, then it fires with a huge flash and a burning shell from frame 10 to 16, the tank rocking back on its tracks, thick smoke, then it settles.',
  'Tracks grinding forward steadily, the tank rocking slightly, smoke pouring from the stacks, the searchlights glowing.'),
 (5, 'THE ENTOMBED', 'ETERNAL ENTOMBED', 'melee, walks, big (two hexes)',
  'Tier 5 · melee · two-hex · Undying: the first time the stack would die each battle, its top creature stands back up with 30% hit points · immune to mind rites · growth 1 a week · upgraded: +4 Attack, +4 Defence, rises with 50% hit points.',
  'A towering armoured war-walker: a boxy black armoured sarcophagus body on two thick piston legs, a pale withered old warrior\'s face visible behind a small armoured glass window in the front, lit red from within, one arm a giant power claw crackling with white-blue energy, the other a heavy rotary cannon, copper cables, steam vents and battle-scarred riveted plates.',
  'An even larger, ancient and revered armoured war-walker: the black sarcophagus body covered in steel honour plaques, chains and clan marks, a pale withered warrior\'s face behind an armoured glass window glowing red, two giant power claws crackling with white-blue energy, a heavy missile pod on one shoulder and a smokestack on the other, thick copper cables and pistons on the legs.',
  'MELEE ATTACK', 'It stomps forward and swings a giant power claw in a crushing sweep, then crushes down, white-blue energy and orange sparks bursting at the hit around frame 13, then it steps back and steam vents from its body.',
  'A slow, very heavy walking stride forward, each piston leg slamming down, the body swaying, steam venting, the red window glowing.'),
]
for t, n, nu, kind, data, d, du, akind, act, mv in C:
    akw = 'shooting sheet' if akind.startswith('RANGED') else 'attack sheet'
    nn, nnu = n.title(), nu.title()
    w(f"···· Tier {t}: {n}  →  upgraded: {nu}   ({kind}) ····")
    w(f"Suggested data: {data}")
    w("")
    for code, label, desc, extra in [(f'cr{t}', nn, d, ''), (f'cr{t}u', nnu, du, ' (attach the basic creature as a reference)')]:
        w(f"{label} - picture{extra}   [file: {ID}_{code}]")
        w(still(desc)); w("")
        w(f"{label} - movement sheet   [file: {ID}_{code}_move]")
        w(sheet('looping MOVEMENT cycle', desc, mv)); w("")
        w(f"{label} - {akw}   [file: {ID}_{code}_attack]")
        w(sheet(akind, desc, act)); w("")

# ------------------------------------------------------------------ 4. commanders
w(SEP); w(f"{SHORT} 4. COMMANDERS"); w(SEP)
w("")
def mapl(d):
    return (f"{d} for a grimdark sci-fi strategy game map. Seen from a high three-quarter angle about 45 degrees from above, facing right, "
            "small readable silhouette, painted grimdark digital art, plain flat medium grey background, no text.")
def mapm(d, act):
    return ("Sprite sheet for a game, 5 columns by 5 rows, 25 frames, one continuous looping MOVEMENT cycle of the same vehicle or mount "
            f"in every frame: {d} {act} Seen from a high three-quarter angle about 45 degrees from above, facing right, same size and "
            "same position in every cell, painted grimdark digital art, plain flat medium grey background, no grid lines, no text.")
def bat(d):
    return ("Single figure for a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty detail, realistic "
            f"proportions: {d} Full body, three-quarter side view facing right. Plain flat medium grey background, even light from "
            "the upper left, a thin cold rim light on the black armour, no ground, no shadow, no text.")
def fig(kind, d, act):
    return (f"Sprite sheet for a game, 5 columns by 5 rows, 25 frames, one continuous {kind} of the same figure in every frame: {d} "
            f"{act} Same size and same ground line in every cell, three-quarter side view facing right, painted grimdark digital art, "
            "plain flat medium grey background, no grid lines, no text.")
H = [
 ('FORGEFATHER KAEL DRAUMUND', 'warlord',
  'Kael has had his heart replaced three times and his body twice over. He says he no longer remembers which parts he was born with. The clans follow him because nobody has ever seen him hesitate.',
  'class warlord · specialty: Anvil Guard +1 Attack and +1 Defence per 4 levels · start skill Armourer · start rite Ceramite Bulwark.',
  'Portrait of a grim old warrior, the left half of his face replaced by a riveted gunmetal plate with a glowing red lens eye, the right half pale scarred flesh with a short iron-grey beard, copper cables running from the back of his skull into a heavy black armour collar, the claw of a mechanical servo-arm folded over his shoulder, head and shoulders, painted grimdark digital art, realistic. Square image, dark smoky background with faint orange forge glow, dramatic rim light, no text.',
  'A heavy armoured tracked crawler of riveted black iron plates with two smokestacks and red lens headlights, a tall pole with a PLAIN BLANK WHITE banner, a grim cyborg warrior in black armour with a mechanical servo-arm standing in the open top hatch',
  'Tracks grinding forward steadily, the crawler rocking slightly, smoke puffing from the stacks, the banner waving, the red lights glowing.',
  'a huge warrior in ornate matte black power armour with gunmetal trim, a servo-harness on his back with two mechanical arms ending in a claw and a cutting torch, the left half of his face a steel plate with a red lens eye, both legs gunmetal bionics, a massive power axe with a gear-toothed crescent head crackling with white-blue energy, a short tattered black cloak and steel honour plaques.',
  'He stands upright and still, the axe resting on his shoulder, the servo-arms slowly flexing and turning, steam venting from his backpack, the red lens eye scanning left and right.',
  'He raises the axe high, the servo-arms spread wide, white-blue electricity crackling across all his bionics and arcing between the arms, a bright surge of lightning around frame 13, then the arcs die and steam bursts from his armour.'),
 ('MACHINE-SEER ODEN VARR', 'battle-mystic',
  'Oden thinks with two minds: the one he was born with, and the one bolted to his skull. Between them he hears the warp hum like a badly tuned reactor, and he fixes it the same way he fixes everything: patiently, and then all at once.',
  'class battle-mystic · specialty: Lightning Arc +damage per level · start skill Aeromancy · start rite Lightning Arc.',
  'Portrait of a gaunt warrior-mystic with a shaved head studded with small steel ports and copper cables, one eye replaced by a glowing red lens, his lower jaw a steel speaker grille, a psychic hood of black iron and glowing white-blue crystals rising behind his head, a black armour collar, head and shoulders, painted grimdark digital art, realistic. Square image, dark smoky background, dramatic rim light, no text.',
  'A squat six-legged walking machine of black iron and pistons like a mechanical strider, a saddle-cockpit on its back ridden by a hooded cyborg holding a staff with a glowing crystal, a tall pole with a PLAIN BLANK WHITE banner fixed behind the saddle',
  'The six piston legs step forward in a steady rippling gait, the body level and swaying gently, the banner waving, the staff crystal glowing.',
  'a tall warrior in matte black power armour under a dark grey hooded robe, a psychic hood of black iron and glowing white-blue crystals rising behind his head, one eye a red lens, his right arm a slender gunmetal bionic with fine mechanical fingers, holding a long steel staff topped with a caged glowing crystal and a slowly turning gear.',
  'He stands calm, the staff upright, the gear on the staff slowly turning, small white-blue sparks drifting between the crystals of his hood, the robe stirring, his bionic fingers tapping.',
  'He lifts the staff and his bionic hand, the gear spinning fast, white-blue lightning arcing from the crystals of his hood, glowing geometric lines of light circling him, a bolt of lightning from the staff around frame 13, then the light fades.'),
]
for i, (nm, cls, bio, data, av, ml, mm, bt, idle, cast) in enumerate(H, 1):
    w(f"···· {nm}   (Graftsworn · {cls}) ····")
    w(f"Bio: {bio}")
    w(f"Suggested data: {data}")
    w("")
    w(f"A. Avatar   [file: {ID}_hero{i}_avatar]"); w(av); w("")
    w(f"B. Map look   [file: {ID}_hero{i}_map]"); w(mapl(ml)); w("")
    w(f"C. Map movement   [file: {ID}_hero{i}_map_move]"); w(mapm(ml + '.', mm)); w("")
    w(f"D. Battlefield look   [file: {ID}_hero{i}_battle]"); w(bat(bt)); w("")
    w(f"E. Battlefield idle   [file: {ID}_hero{i}_idle]"); w(fig('looping IDLE cycle', bt, idle)); w("")
    w(f"F. Battlefield rite (casting)   [file: {ID}_hero{i}_cast]"); w(fig('CASTING animation', bt, cast)); w("")

# ------------------------------------------------------------------ 5. map town + crest
w(SEP); w(f"{SHORT} 5. MAP TOWN (3 LEVELS) AND CREST"); w(SEP)
w("Make LEVEL 3 (castle) first, then LEVEL 2 and LEVEL 1 by EDITING it (same angle, gate position, ground patch and the two banner poles).")
w("")
mt = ("Single object for the adventure map of a grimdark sci-fi fantasy strategy game, painted digital art in the same style as the map's "
      "structures and trees, 1024 x 1024, isolated on a plain flat medium grey background (#808080), no text, no frame, no characters. "
      "CAMERA: a high three-quarter view from the FRONT, about 40 degrees above the ground, looking straight at the town's main gate: the "
      "gate faces the viewer and sits at the bottom centre of the town, the walls run left and right from it toward the back, symmetrical "
      "and facing us like a classic fantasy strategy game map town. The whole town stands on a small irregular patch of its own ground, "
      "centred, filling about 80 percent of the picture width, compact so it reads at a size of 3 x 3 map tiles, soft light from the "
      "upper left and a soft contact shadow. Two tall poles stand in front of the gate, one on each side, each flying a PLAIN BLANK WHITE "
      "banner (the game paints them in the owner's colour). THE TOWN: a Graftsworn town, built from riveted black iron and dark armour "
      "plate with gunmetal pistons, copper pipes, squat smokestacks venting short puffs of steam, red lens-lights and orange furnace glow, "
      "an anvil-faced gate with a single red lens above it, a patch of black iron sand with rust-red stones. ")
w(f"[{ID}_map_town_3]")
w(mt + "LEVEL 3 — CASTLE: the town at full strength: high double walls of black iron with four squat cannon towers, a massive anvil-faced gatehouse, a huge central forge-keep with three tall smokestacks dominating the skyline, red lights and furnace glow everywhere.")
w("")
w(f"[{ID}_map_town_2]")
w(mt + "LEVEL 2 — CITADEL: the same town grown (keep the same gate position, angle and ground patch): taller and thicker walls with corner towers, a trench of glowing orange slag in front of the walls with an iron bridge to the gate, more buildings inside and a bigger central forge-keep. (Edit of the level 3 picture.)")
w("")
w(f"[{ID}_map_town_1]")
w(mt + "LEVEL 1 — FORT: a small walled town: one low ring of riveted iron wall with a modest anvil-faced gatehouse, a few small buildings and one central hall with a single smokestack rising above the wall. (Edit of the level 3 picture.)")
w("")
w(f"Faction crest (setup screen, square)   [file: {ID}_crest]")
w("A heraldic crest emblem for a grimdark strategy game: a black iron anvil seen from the front with a single glowing red lens set in the middle of its face, ringed by a broken half-gear of brushed steel, two crossed copper cables beneath it, on a dark gunmetal heater shield with riveted edges, painted grimdark digital art, centred, plain flat black background, no text. Square image, 512 x 512.")
w("")

# ------------------------------------------------------------------ 6. terrain
w(SEP); w(f"{SHORT} 6. HOMELAND TERRAIN — Cinder Wastes"); w(SEP)
w("Textures are seamless top-down squares the game repeats over the map. Objects are single pictures on plain grey. River: a straight piece with cut ends (the game joins and turns it). 2-3 versions of each tree, rock and mountain make the map look natural.")
w("")
tex = ("Seamless tileable ground texture for the adventure map of a grimdark sci-fi fantasy strategy game, seen straight from above "
       "(top-down, flat, no perspective, no horizon), painted digital art in the style of classic fantasy strategy game terrain, "
       "1024 x 1024, even lighting with no strong shadows, the pattern must repeat seamlessly on all four edges, no objects bigger "
       "than a small stone, no text. ")
obj = ("Single object for the adventure map of a grimdark sci-fi fantasy strategy game, seen from a high three-quarter angle about 45 "
       "degrees from above, painted digital art, isolated on a plain flat medium grey background, soft light from the upper left, a "
       "small soft contact shadow under it, no text. ")
T = [
 ('Ground texture', 'ground', tex + 'Black iron sand with fine dark grey grit, small rust-red pebbles and flakes, thin streaks of orange rust, a few tiny glinting metal specks, dark cold tones with warm rust accents.'),
 ('Ground texture variant', 'ground2', tex + 'The same black iron sand with more rust-red patches, small cracked plates of dark basalt and a few scattered rusted bolts and metal scraps.'),
 ('Tree', 'tree', obj + 'a tall dead machine-tree: a rusted iron pylon with branching pipes and cables like bare branches, a red warning lamp at its top, a few steam wisps.'),
 ('Tree cluster', 'trees', obj + 'a cluster of three rusted iron smokestack-pylons of different heights joined by sagging cables, with pipes branching like bare trees, small red lamps.'),
 ('Mountain', 'mountain', obj + 'a steep jagged rust-red ore crag with black iron-sand slopes, veins of dull metal in the rock and a thin trail of steam from a crack.'),
 ('Rocks', 'rocks', obj + 'a cluster of rust-red ore boulders and a half-buried black armour plate with rivets.'),
 ('Log / deadwood', 'log', obj + 'a fallen rusted iron girder half buried in black sand, with a broken copper cable hanging from it.'),
 ('River piece', 'river', obj + 'a short straight piece of a river of glowing orange molten slag in a channel of black rock with a dark crust at its edges, its two ends cut straight so pieces join.'),
 ('Lake', 'lake', obj + 'a small round pool of oily black water with a rainbow sheen and a rim of rust-red rock and scrap.'),
 ('Road', 'road', 'Seamless tileable road surface texture for the adventure map of a grimdark sci-fi fantasy strategy game, seen straight from above, flat, no perspective, filling the whole square with no edges or border, 1024 x 1024, even soft lighting, muted dark colours only slightly lighter than the surrounding ground, worn and old, painted digital art, no text. a road of worn dark riveted iron plates and black basalt slabs dusted with black sand, faint rust streaks, cool dark grey tones only a little lighter than the ground.'),
]
for lab, code, p in T:
    w(f"{lab}   [file: {ID}_{code}]"); w(p); w("")

# ------------------------------------------------------------------ 7. battle
w(SEP); w(f"{SHORT} 7. BATTLE: HORIZONS, CITY WALL, KEEP, SIEGE CANNON"); w(SEP)
w("Horizons: the band above the hexes on the battle screen; the horizon height and the empty near ground matter most.")
w("")
hz = ("Ultra-wide panoramic background for the top of the battle screen of a grimdark sci-fi fantasy strategy game, painted digital art, "
      "about 3 times as wide as it is tall (for example 2400 x 800), no text, no frame, no characters, no creatures, no units. CAMERA AND "
      "PERSPECTIVE: the camera stands on the ground at eye height and looks STRAIGHT AHEAD, perfectly level: no tilt up or down, no rotation, "
      "no fisheye, no curved horizon, no road or path running toward a vanishing point. The horizon line is perfectly horizontal and sits at "
      "65 percent of the picture height from the top. COMPOSITION: top 40 percent: sky. 40 to 65 percent: the distant skyline (far mountains, "
      "structures, silhouettes), getting hazier with distance. 65 to 100 percent: flat, open near ground that matches the terrain, darker "
      "toward the bottom, with NO objects, rocks, plants or details bigger than pebbles in the bottom 20 percent, so the game can blend it "
      "into the battlefield below. Keep the left 15 percent and the right 15 percent calm and low in contrast (commander figures stand "
      "there). No bright sun or big light source in those side areas. Lighting even across the width; the scene reads as a backdrop behind "
      "a battle, slightly desaturated and atmospheric. THE SCENE: ")
w(f"Horizon — open field (Cinder Wastes)   [file: {ID}_horizon]")
w(hz + "A bruised grey-green storm sky with far lightning and drifting acid haze. Distant jagged rust-red ore crags, far rows of giant smokestacks pouring dark smoke, a faint orange glow of slag rivers on the horizon and the silhouette of a huge broken war-walker. Near ground: black iron sand with rust-red patches.")
w("")
w(f"Horizon — siege of a Graftsworn city   [file: {ID}_horizon_siege]")
w(hz + "on the RIGHT half of the skyline (from 50 to 85 percent of the width) a besieged city seen from outside, at a distance: squat black iron fortress towers and walls, tall smokestacks pouring smoke, red lens-lights and orange furnace glow along the battlements, a bruised storm sky behind. The city stands behind the horizon line, only its upper parts (towers, smokestacks, battlements) rising into the skyline band; its base is hidden behind the near ground. The left half: open land of the same terrain with smoke from the siege.")
w("")
w("City wall strip — make INTACT first, then DAMAGED and DESTROYED by EDITING the intact picture (same size, same layout).")
w("")
ws = ("Game asset for a castle siege in a grimdark sci-fi fantasy strategy game, painted digital art, PORTRAIT format 9:16 (for example "
      "1152 x 2048), isolated on a plain flat medium grey background (#808080), no text, no frame, no border, no characters. WHAT IT IS: "
      "one long straight strip of ground cut out like a diorama tile, running from the TOP edge of the picture to the BOTTOM edge, filling "
      "about 90 percent of the picture height and about 70 percent of its width, centred. CAMERA: high angle, about 55 degrees above the "
      "ground, looking along the strip from its near (bottom) end. NO converging perspective: orthographic like an isometric game, so the "
      "far (top) end of the strip is exactly as wide as the near (bottom) end and all lines along the strip are perfectly vertical and "
      "parallel. The strip is not rotated, not tilted sideways, not seen from a corner. Its near end is cut straight and horizontal, with "
      "the cut earth face showing as a thin band along the bottom. Soft light from the upper left. LAYOUT ACROSS THE WIDTH, LEFT TO RIGHT, "
      "IDENTICAL ALONG THE WHOLE LENGTH: 0 to 30 percent: outside ground where attackers come from (black iron sand and rust-red stones) "
      "with spiked iron barricades and tank traps; 30 to 50 percent: a straight moat channel of glowing orange molten slag, lined with low "
      "iron walls on both banks, running UNBROKEN the whole length from top to bottom (a narrow bridge crosses it only in front of the gate); "
      "50 to 75 percent: the city wall with battlements, its front face turned LEFT toward the moat; 75 to 100 percent: a narrow walkway of "
      "paved ground inside the city. LAYOUT ALONG THE LENGTH, TOP TO BOTTOM: 0 to 15 percent: a square defence tower on the wall line, with "
      "an empty flat platform on top surrounded by battlements; 15 to 42 percent: straight wall; 42 to 58 percent: the fortified main gate "
      "set in the wall, its closed doors facing LEFT, exactly centred in the length; 58 to 85 percent: straight wall; 85 to 100 percent: a "
      "second square defence tower like the first, with an empty flat platform on top. The wall, moat and towers are built from riveted "
      "black iron plates and dark armour slabs, gunmetal pistons and copper pipes, short smokestacks, red lens-lights along the battlements, "
      "the black anvil emblem with a red lens above the gate. STATE: ")
w(f"Wall strip — intact   [file: {ID}_wall_intact]"); w(ws + "Everything undamaged and complete."); w("")
w(f"Wall strip — damaged   [file: {ID}_wall_damaged]")
w(ws + "THE SAME STRIP WITH THE SAME LAYOUT, SIZE AND POSITIONS (make it as an edit of the intact picture if your tool can): every part is battle-damaged but still standing: dents, torn and buckled plates, broken battlements, chunks blown out of the wall faces, the gate doors dented and split, scorch marks and thin smoke. Nothing moves; the moat and the outside ground are unchanged.")
w("")
w(f"Wall strip — destroyed   [file: {ID}_wall_destroyed]")
w(ws + "THE SAME STRIP WITH THE SAME LAYOUT, SIZE AND POSITIONS (make it as an edit of the intact picture if your tool can): the wall sections, the gate and both towers are destroyed: only low heaps of twisted iron and jagged stumps no higher than a third of the original height remain exactly where they stood, the gate doors torn off and lying in pieces, smoke. The moat and the outside ground are unchanged.")
w("")
kp = ("Game asset for a castle siege on the battle screen of a grimdark sci-fi fantasy strategy game, painted digital art, isolated on a "
      "plain flat medium grey background, no text, no frame. Shown as a rectangular block of ground cut out like a diorama tile, seen from "
      "a high angle (about 50 degrees from above) looking along its length: the block runs straight from the TOP of the picture (far end) to "
      "the BOTTOM (near end), its sides and both ends cut perfectly straight, with the cut earth face visible at the near end so identical "
      "blocks can be joined end to end. The LEFT side of the block is the outside where attackers come from (rough ground with spikes and "
      "debris), the RIGHT side is the inside of the city. Soft light from the upper left. ")
keep = ("the tall main keep of a besieged city standing in the middle of the block, bigger and taller than the defence towers: a squat "
        "massive forge-keep of riveted black iron with two short smokestacks, a wide flat open platform on top surrounded by battlements "
        "where a ranged defender would stand (leave it empty), red lens-lights and orange furnace glow from slit windows.")
w(f"Main keep — intact   [file: {ID}_keep]"); w(kp + keep); w("")
w(f"Main keep — destroyed   [file: {ID}_keep_destroyed]   (edit of the intact keep)")
w(kp + "The ruined lower half of that main keep in the middle of the block, top collapsed, twisted iron and smoke: " + keep); w("")
cn = ("Game asset for the battle screen of a grimdark sci-fi fantasy strategy game, side-on view from slightly above (about 25 degrees), "
      "painted digital art in the same style as the creature sprites, isolated on a plain flat medium grey background, soft light from the "
      "upper left, a small soft contact shadow, no text, no frame. ")
cdesc = ("a heavy black iron siege mortar on a tracked carriage, riveted armour plates and gunmetal pistons, a short fat barrel with a "
         "glowing orange muzzle, a smokestack and copper cables, a red lens sight")
w(f"Siege cannon — still   [file: {ID}_cannon]")
w(cn + f"A siege cannon facing RIGHT: {cdesc}. Full machine in view, centred, about 70% of the picture width."); w("")
w(f"Siege cannon — firing sheet (5 x 2)   [file: {ID}_cannon_fire]")
w(cn + f"Sprite sheet, 5 columns and 2 rows of equal cells, the same siege cannon facing RIGHT in every cell at the same size and position: {cdesc}. Frames left to right, top row first: aiming, aiming, firing with a huge orange flash and a burning shell, recoil with dark smoke, recoil with dark smoke, smoke drifting, settling, settling, smoke clearing, back at rest.")
w("")

# ------------------------------------------------------------------ 8. music etc
w(SEP); w(f"{SHORT} 8. TOWN MUSIC, MAGE GUILD ROOM, CLOSED MINI-VAULT"); w(SEP)
w("")
w(f"Town music (loopable)   [file: {ID}_theme]")
w("For music generators (Suno, Udio, Stable Audio, ElevenLabs Music...): instrumental only, 1-3 minutes, made to LOOP: no fade-in, no fade-out.")
w("Grim, heavy and mechanical ambience music, instrumental, loopable, 72 BPM: a slow pounding rhythm of hammers on anvils and huge pistons, deep low brass and a low wordless male choir holding long minor chords, a hissing steam texture, distant metallic clangs and a faint electric hum, a cold cello line over the top, stern, tireless and unbreakable, no vocals with words, seamless loop, same chord at start and end.")
w("")
w(f"Mage guild room (16:9, 1376 x 768)   [file: {ID}_guild_room]")
w("Same layout as the other guild rooms so the rites fit their niches.")
w("Interior of a cogitator sanctum inside an iron forge-fortress for the mage guild window of a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty detail, front view, 16:9. Walls of riveted black iron and copper pipes, banks of humming data-drums and old green-glass screens with abstract glowing lines (no text), thick cables hanging from the ceiling, a large round window in the centre showing a storm sky over glowing slag rivers and smokestacks, a workbench with a half-built bionic arm, a glowing red lens on a stand, soft orange forge light and small red lamps. Built into the walls: a vertical column of three empty square niches on the far left wall, a second column of three empty niches next to it, a row of four empty square niches in the front of the table at the bottom (two pairs), and one large empty niche on the right framed by a riveted iron arch with red light inside. All niches completely empty with a flat plain back wall. No people, no text, no letters, no screens with writing, nothing in the niches.")
w("")
w(f"Closed mini-vault (locked rite, 512 x 512)   [file: {ID}_vault]")
w("Square icon, front view, the object filling most of the picture, on a plain flat medium grey background, painted grimdark digital art, no text. A small closed strongbox of riveted black iron with copper pipes, a heavy piston lock shaped like an anvil with a single red lens in it, a faint orange glow leaking from the seam.")
w("")

# ------------------------------------------------------------------ 9. grail puzzle
w(SEP); w(f"{SHORT} 9. GRAIL PUZZLE WINDOW AND COVER"); w(SEP)
w("Rules (same as the other factions): no text, letters or numbers anywhere; the inner screen of the window is one flat very dark colour (#0b0f14); the cover is detailed EVENLY everywhere, with nothing important on the lines at 20%, 40%, 60%, 80% across and 33%, 66% down.")
w("")
w(f"[{ID}_puzzle_window]")
w("User-interface window for a grimdark sci-fi fantasy strategy game, seen flat from the front, landscape, 1600 x 1000: a rugged cogitator screen styled as a digital screen device — a heavy ornate frame of riveted black iron, gunmetal pistons, copper pipes and small red lens-lights around a large rectangular inner screen. The inner screen fills the middle of the picture (from 10% to 90% across and 15% to 85% down) and is one flat, even, very dark colour (#0b0f14) with nothing on it: no map, no glow, no reflections. On the frame: small details in the faction's style (rivets, glyph-like abstract shapes, small status lamps, cables), and one small faction emblem centred on the top edge (a black anvil with one red lens ringed by a broken half-gear). Even lighting, painted digital art, no text, no letters, no numbers, plain flat medium grey (#808080) outside the frame.")
w("")
w(f"[{ID}_puzzle_cover]")
w("Wide artwork for a puzzle in a grimdark sci-fi fantasy strategy game, landscape, 1500 x 900, seen flat from the front, filling the whole picture edge to edge: a technical blueprint-style war scene: a giant cyborg Forgefather with servo-arms standing over a colossal mechanical heart in a cage-tower, armoured warriors and a war-walker around him, smokestacks and gears filling the background. Rendered as a glowing digital image on a screen, with faint scan-lines and a subtle holographic shimmer, in black iron, gunmetal, copper and red lens-light. Detailed evenly across the entire surface so every part of it has interesting detail, no large empty areas, nothing important exactly on the lines at 20%, 40%, 60%, 80% across or 33%, 66% down. No frame, no border, no jigsaw lines (the game adds them), no text, no letters, no numbers.")
w("")

# ------------------------------------------------------------------ 10. structures pointer
w(SEP); w(f"{SHORT} 10. MINES AND MAP STRUCTURES"); w(SEP)
w(f"See prompts_structures/structures_{ID}.txt: the same 71 map objects as the other homelands, set on the Cinder Wastes ground.")
w("")

(ROOT / 'graftsworn_faction_prompts.txt').write_text('\n'.join(out) + '\n')

# ------------------------------------------------------------------ structures file from the silver one
src = (ROOT / 'prompts_structures/structures_silver.txt').read_text()
old_ter = re.search(r'TERRAIN: [^\n]*', src).group(0)
new_ter = ("TERRAIN: it stands on black iron sand and rust-red ore stones; small heaps of scrap, a rusted iron girder and a broken copper "
           "cable beside it, a thin wisp of steam, grey storm light.")
s = src.replace(old_ter, new_ter)
s = s.replace('[silver_', f'[{ID}_').replace('silver_shrine.jpg', f'{ID}_shrine.jpg')
s = s.replace('SILVER HIGHLANDS (Silver Wardens homeland)', 'CINDER WASTES (Graftsworn homeland)')
left = [l for l in s.splitlines() if re.search(r'silver|moon|marble|psychic', l, re.I)]
(ROOT / f'prompts_structures/structures_{ID}.txt').write_text(s)
print('lines', len(out), 'leftover silver-ish lines in structures:', len(left))
for l in left[:8]: print('  ', l[:200])
