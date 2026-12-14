#!/usr/bin/env python3
"""Writes a full faction prompt file (and its map-structures file) in the house format from one data dict.
Usage: python3 tools/gen_faction_prompts.py grave        -> grave data below
The structures file is made from prompts_structures/structures_silver.txt with the homeland's terrain line swapped in."""
import re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
SEP, HSEP = '-' * 100, '#' * 100

# ======================================================================================================
# THE GRAVEHORN KNIGHTS — fallen daemon-hunting knights with daemons bound into their armour
# ======================================================================================================
GRAVE = dict(
  id='grave', NAME='THE GRAVEHORN KNIGHTS', SHORT='GRAVEHORN', short='Gravehorn',
  out='gravehorn_faction_prompts.txt',
  inspired=("an order of armoured knights who once hunted daemons, then bound the daemons they caught into their own armour to "
            "grow stronger, and fell: pale bone-white and tarnished silver plate, horned skull helms, daemon faces snarling out of "
            "their shoulder plates, chainmail tabards stained dark red, and a hunger that can only be fed on the fallen."),
  ref_notes="""What the reference picture shows (and what we keep from it):
  - a towering knight in battered bone-white and silver power armour, black joints, a horned helm with a skull face
    — we keep: bone-white and tarnished silver plate, black iron, curved horns, skull-faced helms
  - a snarling daemon face shaped into one shoulder plate — we keep: daemon faces growing out of the armour
  - a long chainmail tabard, belts, chains and a skull hung on the chest, dried blood — we keep: chainmail, chains, skulls,
    dark red stains (no gore in close-up)
  - the silver knight in front is the order they used to be — we keep: the fallen-holy-knight look (defaced holy marks,
    broken seals, scratched-out script)
  - what we change: our own name, our own emblem (a horned skull biting a broken sword), sickly green-gold daemon-fire
    instead of red hellfire (so they never look like the Hollow Host), our own creatures, buildings and homeland.""",
  lore=("They were the hunters once: an order sworn to chase daemons across the stars. Somewhere on a bone-white world the hunt "
        "went too long. To win, they began to chain the daemons they caught into their own armour, and the daemons whispered back. "
        "Now the armour has horns, the helms have teeth, and the knights are always hungry. They still keep their oaths and their "
        "rites, but every rite ends in a feast, and they no longer remember who first said the fallen should be eaten."),
  play=("Hard-hitting and hungry. Their creatures heal by feeding on the slain, grow stronger as the battle goes on, and fear "
        "nothing. Daemon-tongued squires, guns that spit daemon-fire, knights on daemon steeds, bound daemon engines, and a "
        "towering champion who has let the daemon all the way out."),
  home=("Home ground: the Ossuary Wastes (a pale desert of bone dust and bleached giant ribcages, black iron spikes, a green-gold "
        "storm sky) · rare resources: wraithbone and blackstone · town names: Gravehorn, The Feasting Keep, Saint Vorhal's Fall"),
  look=("Every Gravehorn thing is fallen, holy and hungry: battered bone-white and tarnished silver armour plates, black iron joints, "
        "curved horns growing from helms, towers and gates, skull-faced visors with fangs, daemon faces snarling out of the armour, "
        "long chainmail tabards, chains and hanging skulls, dark red stains like old blood, defaced holy symbols and broken wax "
        "seals, and a horned skull biting a broken sword as their emblem, with sickly green-gold daemon-fire in eyes, runes and maws."),
  trait=("Suggested faction trait: THE FEAST — whenever a Gravehorn stack kills enemy creatures it heals 20% of the damage it "
         "dealt (the bound daemons feed), and after each battle the commander's surviving stacks gain +1 morale for the next battle."),
  skill=("Suggested faction skill: Daemonbinding (like the other faction skills): basic +1 / advanced +2 / expert +3 Attack for "
         "every Gravehorn stack that has killed at least one enemy this battle."),
  style=("Everything in the style of fallen daemon-knights: bone-white stone and tarnished silver, black iron, curved horns and "
         "skull carvings, chains and hanging skulls, chainmail banners, defaced holy statues, dark red stains, the horned-skull "
         "emblem, sickly green-gold daemon-fire."),
  light="pale cold light from the upper left under a green-gold storm sky, sickly green-gold daemon-fire glowing in windows and braziers",
  land=("a pale desert of bone dust and bleached sand on a dead world: giant fossil ribcages and horned skulls half buried in the dunes, "
        "black iron spikes hung with chains, a broken holy cathedral far behind, a churning green-gold storm sky with a black sun, "
        "cracked bone-white flagstone paths between the plots"),
  plot="bone dust and cracked bone-white flagstones with a few small bones",
  buildings={
   'mg':    ('BACK LEFT', '15%', '40%', 'MAGE GUILD (level 5)', 'tall and slim',
             'Hexspire: a tall slim spire of bone-white stone and black iron bound in heavy chains, curved horns jutting from its sides, crowned by a horned skull with sickly green-gold daemon-fire pouring from its eyes and mouth.'),
   'castle':('BACK CENTRE', '50%', '40%', 'CASTLE', 'the widest building in town, about a third of the town width',
             'Gravehorn Keep: a massive bone-white and tarnished silver fortress, three tall towers crowned with giant curved horns, a huge gate shaped like the fanged jaws of a daemon skull, chains and skulls hanging from the battlements, green-gold fire in the arrow slits.'),
   'grail': ('BACK RIGHT', '85%', '40%', 'GRAIL MONUMENT', 'tall and striking, the crowning monument',
             'The Feasting Throne: a colossal empty throne of bone and tarnished silver under a giant horned skull, chained daemon faces carved into its sides, sickly green-gold fire pouring from the skull\'s eyes, long chainmail banners hanging from its horns.'),
   'hall':  ('MIDDLE 1', '12%', '64%', 'TOWN HALL (Capitol)', 'large',
             'Chapter of the Broken Oath: a tall fallen cathedral of bone-white stone, horns grown out of its spires, a great round window cracked and glowing green-gold, defaced statues of knights with their faces chiselled off, chains and skulls along the steps.'),
   'dw5':   ('MIDDLE 2', '31%', '64%', 'DWELLING 5: SANCTUM OF THE ARCHFIEND', 'large',
             'Sanctum of the Archfiend, home of the Gravehorn Champions: a towering bone-and-iron shrine with a huge sealed door held shut by giant chains, a gigantic horned helm set over the door, green-gold light leaking from every crack.'),
   'dw4':   ('MIDDLE 3', '50%', '64%', 'DWELLING 4: BINDING FORGE', 'large',
             'Binding Forge, home of the Hexbound Engines: a wide iron hall with a ring of chained binding-pillars inside, a spider-legged daemon engine held in chains under a great horned arch, green-gold runes glowing on the floor.'),
   'forge': ('MIDDLE 4', '69%', '64%', 'FORGE (war machines)', 'medium',
             'Bloodforge: a squat black iron forge with a furnace mouth shaped like a fanged daemon jaw glowing green-gold, chains and hooks, a half-built bone-white bombard with a horned muzzle before its doors.'),
   'tavern':('MIDDLE 5', '88%', '64%', 'RECRUITMENT OFFICE', 'medium',
             'Hall of the Penitent: a long bone-white hall with a black iron roof, a long feast table seen through the open door, hanging chains and skulls, green-gold lanterns and a broken holy bell over the entrance.'),
   'dw1':   ('FRONT 1', '12%', '90%', 'DWELLING 1: HALL OF THE HUNGERING', 'medium',
             'Hall of the Hungering, home of the Hungering Squires: a fortified refectory of bone-white stone with a horned roof, long tables and racks of cleaver-swords, chains with skulls over the door, green-gold braziers.'),
   'dw2':   ('FRONT 2', '31%', '90%', 'DWELLING 2: DAEMONFIRE GALLERY', 'medium',
             'Daemonfire Gallery, home of the Hexfire Gunners: a long firing gallery behind a scorched bone-white wall, racks of heavy guns whose barrels end in fanged daemon maws, green-gold fire scars on the targets.'),
   'market':('FRONT 3', '50%', '90%', 'TRADE EXCHANGE', 'medium',
             'Reliquary of Spoils: an open bone-white colonnade with tarnished silver awnings, tables of looted relics, broken holy seals, helms and chained books, a big silver scale hung on chains.'),
   'dw3':   ('FRONT 4', '69%', '90%', 'DWELLING 3: GRAVEHORN STABLES', 'medium',
             'Gravehorn Stables, home of the Hellsteed Knights: stone stables with horned arches, chained stalls glowing green-gold from within, iron feeding troughs, barding and lances on racks.'),
   'depot': ('FRONT 5', '88%', '90%', 'SUPPLY DEPOT', 'small',
             'Tithe Vault: a squat bone-white storehouse with a chained iron door, sealed crates and barrels marked with the horned skull, a small hanging cage.'),
  },
  levels=[
   ('citadel', 'Citadel — Horned Rampart', 'castle', 'the same castle one level lower: the jaw-shaped gate and walls with two towers, smaller horns, fewer chains, the same footprint.'),
   ('fort', 'Fort — Bone Bulwark', 'castle', 'the same castle at its first level: only the jaw-shaped gate and a low bone-white wall, no towers, simpler and lower, the same footprint.'),
   ('hall2', 'Town Hall 2 (City Hall) — Chapter House', 'hall3', 'the same hall one level lower: the same footprint and front, a little smaller and plainer, one spire with small horns, no statues.'),
   ('hall1', 'Town Hall 1 — Penitents\' Chapel', 'hall3', 'the same hall at its first level: a modest bone-white chapel on the same footprint, only the ground floor, the door and a small horned bell-arch.'),
   ('mg4', 'Mage Guild level 4', 'mg5', 'the same spire one level lower: the same base and footprint, a little shorter, the skull crown smaller.'),
   ('mg3', 'Mage Guild level 3', 'mg5', 'the same spire two levels lower: shorter, with chains and two horns, a small green-gold flame on top, no skull crown.'),
   ('mg2', 'Mage Guild level 2', 'mg5', 'the same spire three levels lower: a short bone-white tower bound in chains with a green-gold lamp on top.'),
   ('mg1', 'Mage Guild level 1 — Hexing Shrine', 'mg5', 'the same spire at its first level: a small chained bone shrine with a horned skull on top and a green-gold candle flame, on the same footprint.'),
   ('dw1', 'Dwelling 1 — Squires\' Refectory', 'dw1u', 'the same building one level lower: a low stone refectory with one long table seen through the door, a few cleaver-swords on a rack, no horned roof.'),
   ('dw2', 'Dwelling 2 — Hexgun Range', 'dw2u', 'the same building one level lower: a short scorched wall with two targets and one gun rack, smaller and plainer.'),
   ('dw3', 'Dwelling 3 — Hellsteed Pens', 'dw3u', 'the same building one level lower: a low stone pen with chained stalls and a single horned arch, smaller and plainer.'),
   ('dw4', 'Dwelling 4 — Binding Pit', 'dw4u', 'the same building one level lower: a sunken binding pit ringed by chained pillars and glowing runes, an empty chained frame in the middle, no roof.'),
   ('dw5', 'Dwelling 5 — Archfiend\'s Cell', 'dw5u', 'the same building one level lower: a lower bone-and-iron cell with a chained door and a single horned skull above it, faint green-gold light.'),
  ],
  names={'castle': 'Castle — Gravehorn Keep', 'hall3': 'Town Hall 3 (Capitol) — Chapter of the Broken Oath', 'mg5': 'Mage Guild level 5 — Hexspire',
         'tavern': 'Recruitment Office — Hall of the Penitent', 'market': 'Trade Exchange — Reliquary of Spoils', 'depot': 'Supply Depot — Tithe Vault',
         'forge': 'Forge (War Machines) — Bloodforge', 'grail': 'Grail monument — The Feasting Throne', 'dw1u': 'Dwelling 1 upgraded — Hall of the Hungering',
         'dw2u': 'Dwelling 2 upgraded — Daemonfire Gallery', 'dw3u': 'Dwelling 3 upgraded — Gravehorn Stables', 'dw4u': 'Dwelling 4 upgraded — Binding Forge',
         'dw5u': 'Dwelling 5 upgraded — Sanctum of the Archfiend'},
  rim="a thin cold rim light on the pale armour",
  ranged_note="Ranged units: Hexfire Gunners / Daemonfire Gunners, Hexbound Engines / Ravening Engines.",
  creatures=[
   (1, 'HUNGERING SQUIRES', 'GRAVEHORN SQUIRES', 'melee, walks, small',
    'Tier 1 · melee · Feast: heals 3 hit points for each enemy creature it kills · growth 10 a week · upgraded: +2 Attack, +1 Defence, heals 5.',
    'A huge armoured squire in battered bone-white power armour with black iron joints, a skull-faced helm with two short curved horns and a fanged visor glowing green-gold, a short chainmail tabard stained dark red, a small skull on a chain at the belt, holding a heavy cleaver-sword and a round iron shield with a horned-skull boss.',
    'A huge armoured knight-squire in ornate bone-white and tarnished silver power armour, longer curved horns on a skull-faced helm, a snarling daemon face shaped into one shoulder plate, a longer chainmail tabard, chains with small skulls across the chest, holding a long chain-toothed sword whose teeth glow green-gold and a horned iron shield.',
    'MELEE ATTACK', 'He lunges in and hacks down with the sword, then bashes with the shield, green-gold sparks flashing at the hit around frame 13, then he steps back to guard.',
    'A heavy, eager stomping march forward, the sword held low, the chainmail tabard swinging, the visor glowing.'),
   (2, 'HEXFIRE GUNNERS', 'DAEMONFIRE GUNNERS', 'RANGED, walks, small',
    'Tier 2 · RANGED (10 shots) · daemon-fire burns: the target also takes 2 damage at the start of its next turn · growth 7 a week · upgraded: 12 shots, +2 damage, burns for 4.',
    'A huge armoured warrior in bone-white power armour with black iron joints, a skull-faced horned helm, a heavy gun whose barrel ends in the fanged jaws of a small daemon skull with green-gold fire flickering inside, chains and ammunition drums at the belt, a short chainmail tabard.',
    'A huge armoured warrior in ornate bone-white and silver power armour, a daemon face snarling out of his shoulder plate, a skull helm with long curved horns, holding a long heavy gun shaped like a snarling daemon\'s head and neck with green-gold fire pouring from its jaws and eyes, chains wrapped around his arms.',
    'RANGED ATTACK', 'He braces and levels the gun, its daemon jaws opening wide as green-gold fire gathers, then a gout of roaring green-gold daemon-fire bursts out from frame 10 to 16, recoil shaking him, then the jaws snap shut and smoke trails away.',
    'A heavy, steady march forward, the gun held across the body, faint green-gold flames licking from its daemon jaws.'),
   (3, 'HELLSTEED KNIGHTS', 'GRAVEHORN CAVALIERS', 'melee, rides, big (two hexes)',
    'Tier 3 · melee · two-hex · Charge: +5% damage for every hex moved before attacking · fearless (morale never below 0) · growth 4 a week · upgraded: +3 Attack, +2 Defence, +1 Speed.',
    'A knight in battered bone-white power armour with a horned skull helm and a long chainmail tabard, riding a huge armoured daemon steed: a horse-like beast with bone-white barding, curved horns, a fanged skull face with glowing green-gold eyes and green-gold fire at its hooves, the knight holding a long lance hung with a chainmail banner.',
    'A knight in ornate bone-white and tarnished silver power armour with a snarling daemon face on the shoulder plate and long curved horns on the skull helm, riding a bigger armoured daemon steed with longer horns, a jaw of long fangs and a mane of green-gold fire, barding hung with chains and skulls, the knight swinging a huge chain-axe.',
    'MELEE ATTACK', 'The steed rears and lunges forward, the knight strikes down hard with his weapon, green-gold fire flaring from the steed\'s jaws at the hit around frame 13, then the steed lands and steadies.',
    'A powerful galloping charge forward, the steed\'s hooves trailing green-gold fire, the banner or chains streaming behind.'),
   (4, 'HEXBOUND ENGINES', 'RAVENING ENGINES', 'RANGED, walks, big (two hexes)',
    'Tier 4 · RANGED (8 shots) · two-hex · bound daemon: attacks the nearest enemy stack in melee too, with no retaliation · growth 2 a week · upgraded: +3 Attack, +3 Defence, 10 shots.',
    'A daemon war-engine: a hunched armoured body of bone-white plates and black iron on six spider-like metal legs, a horned daemon skull for a head, a heavy cannon on its back whose muzzle is a fanged daemon maw glowing green-gold, chains and broken holy seals hanging from the plates.',
    'A bigger, more monstrous daemon war-engine on eight spider-like legs, its bone-white armour plates fused with snarling daemon faces, a huge horned skull head with jaws of iron fangs, twin daemon-maw cannons pouring green-gold fire on its back, chains, hooks and hanging skulls.',
    'RANGED ATTACK', 'The engine plants its legs and its cannon maw gapes, green-gold fire gathering, then it spits a blazing ball of green-gold daemon-fire from frame 10 to 16, rocking back on its legs, smoke curling from the maw, then it settles.',
    'A creeping, skittering walk forward on its spider legs, the body swaying, the daemon skull head turning, green-gold glow in its maw.'),
   (5, 'GRAVEHORN CHAMPIONS', 'HORNED ARCHFIENDS', 'melee, flies, big (two hexes)',
    'Tier 5 · melee · flies · two-hex · Devour: heals fully once per battle when it kills a whole enemy stack · immune to fear · growth 1 a week · upgraded: +4 Attack, +4 Defence, attacks also hit the stack behind the target.',
    'A towering fallen knight twice the height of a man, his battered bone-white and tarnished silver armour split open by the daemon inside, great curved horns rising from a skull-faced helm with glowing green-gold eyes, a daemon face snarling out of one shoulder, huge torn wings of bone and chainmail, a long chainmail tabard stained dark red, holding a massive flaming greatsword burning green-gold.',
    'An even larger horned archfiend that was once a knight: ornate bone-white armour fused with daemon flesh and black iron, four great curved horns, a fanged skull-face burning green-gold, two snarling daemon faces on the shoulders, vast wings of bone and tattered chainmail, chains of skulls around the waist, wielding a giant two-handed axe of black iron wreathed in green-gold fire.',
    'MELEE ATTACK', 'He spreads his wings, rises a little and brings the weapon down in a huge sweeping blow, green-gold fire exploding at the hit around frame 13, then he lands and folds his wings.',
    'A slow, heavy flight forward, great wings beating, the body hanging low, the weapon trailing green-gold flame.'),
  ],
  heroes=[
   ('LORD-PENITENT VORHAL ASHKARN', 'warlord',
    'Vorhal was the order\'s greatest hunter. He bound the first daemon into his own armour, and every brother followed him down. He still prays before every battle. Nobody asks to whom.',
    'class warlord · specialty: Hellsteed Knights +1 Attack and +1 Speed per 4 levels · start skill Offence · start rite Battle Fury.',
    'Portrait of a grim fallen knight in a battered bone-white and tarnished silver armour collar, a skull-faced helm with two great curved horns, its fanged visor half open to show a pale scarred face with green-gold glowing eyes, a snarling daemon face shaped into one shoulder plate, chains and a small skull at the throat, head and shoulders, painted grimdark digital art, realistic. Square image, dark smoky background with a faint green-gold glow, dramatic rim light, no text.',
    'A huge armoured daemon steed with bone-white barding and curved horns, green-gold fire at its hooves, ridden by a horned knight in bone-white armour, a tall pole with a PLAIN BLANK WHITE banner fixed to the saddle',
    'The daemon steed walks forward with a heavy prowling gait, green-gold fire flickering at its hooves, the banner waving.',
    'a towering knight in ornate battered bone-white and tarnished silver power armour, a skull-faced helm with great curved horns, a snarling daemon face on one shoulder plate, a long chainmail tabard stained dark red, chains with skulls across the chest, a tattered cloak, holding a huge chain-axe whose teeth glow green-gold.',
    'He stands still and upright, the chain-axe resting head-down beside him, his head slowly turning, green-gold light pulsing in his eyes, the tabard and cloak stirring, the daemon face on his shoulder twitching.',
    'He raises the axe high with both hands, the daemon faces in his armour opening their jaws, green-gold fire swirling up around him, a blast of daemon-fire around frame 13, then he lowers the axe as the flames die.'),
   ('HEXER MYRRINE SABLE', 'battle-mystic',
    'Myrrine keeps the chains. Every daemon the order binds passes through her hands first, and she knows each one by its name. Some nights the knights hear her talking to them, and some nights they hear them answer.',
    'class battle-mystic · specialty: Hex of the Burning Eye +damage per level · start skill Pyromancy · start rite Hex of the Burning Eye.',
    'Portrait of a pale fallen sorceress-knight with a sharp calm face, short white hair and green-gold glowing eyes, a crown of small curved horns and bone, a bone-white and silver armour collar with chains and broken wax seals, a faint green-gold rune glowing on her forehead, head and shoulders, painted grimdark digital art, realistic. Square image, dark smoky background, dramatic rim light, no text.',
    'A great winged daemon beast with bone-white armour plates, curved horns and green-gold glowing eyes, walking on four clawed legs with its wings folded, ridden by a sorceress in bone-white armour with a horned crown, a tall pole with a PLAIN BLANK WHITE banner fixed behind the saddle',
    'The daemon beast prowls forward on its four clawed legs, wings half folded and shifting, green-gold glow in its eyes, the banner waving.',
    'a tall sorceress-knight in slender bone-white and tarnished silver power armour under a dark red tattered robe, a crown of curved horns, a heavy grimoire chained to her hip, long chains with small skulls wrapped around one arm, holding a black iron staff topped with a horned skull burning green-gold.',
    'She stands calm, the staff upright, green-gold flames slowly turning in the skull\'s eyes, the chains on her arm swaying, the pages of the chained grimoire turning on their own.',
    'She lifts the staff and an open hand, the chains on her arm rising and writhing like snakes, green-gold runes circling her, a burst of daemon-fire from the skull around frame 13, then the chains fall slack and the light fades.'),
  ],
  maptown=("a Gravehorn town, built from bone-white stone and tarnished silver with black iron, tall towers crowned with curved horns, "
           "chains and skulls along the walls, a gate shaped like the fanged jaws of a daemon skull, sickly green-gold light in the windows, "
           "a patch of pale bone dust with small bones."),
  maptown_levels=(
    "LEVEL 3 — CASTLE: the town at full strength: high double walls with four horned towers, a massive jaw-shaped gatehouse, a huge central cathedral-keep with three horned spires dominating the skyline, chains, skulls and green-gold light everywhere.",
    "LEVEL 2 — CITADEL: the same town grown (keep the same gate position, angle and ground patch): taller and thicker walls with corner towers, a trench of green-gold daemon-fire in front of the walls with a bone bridge to the gate, more buildings inside and a bigger central keep. (Edit of the level 3 picture.)",
    "LEVEL 1 — FORT: a small walled town: one low ring of bone-white wall with a modest jaw-shaped gatehouse, a few small buildings and one central chapel with a horned spire rising above the wall. (Edit of the level 3 picture.)"),
  crest=("A heraldic crest emblem for a grimdark strategy game: a horned skull of bone-white and tarnished silver biting down on a "
         "broken sword, its eye sockets burning sickly green-gold, chains hanging from the horns, on a dark red heater shield edged "
         "with black iron and scratched-out holy script, painted grimdark digital art, centred, plain flat black background, no text. "
         "Square image, 512 x 512."),
  terrain_name='Ossuary Wastes',
  terrain=[
   ('Ground texture', 'ground', 'tex', 'Pale bone-white dust and bleached sand with fine grey grit, tiny bone fragments and small cracked stones, faint dark red stains here and there, cold pale tones.'),
   ('Ground texture variant', 'ground2', 'tex', 'The same pale bone dust with cracked flat bone-white slabs, scattered small bones and patches of grey ash.'),
   ('Tree', 'tree', 'obj', 'a tall black iron spike rising from the bone dust like a dead tree, with branching barbs, chains and a few small skulls hanging from it.'),
   ('Tree cluster', 'trees', 'obj', 'three black iron spikes of different heights with branching barbs, joined by sagging chains, small skulls and a faint green-gold glow at their bases.'),
   ('Mountain', 'mountain', 'obj', 'a steep jagged mountain of pale bone-white rock shaped like the half-buried horned skull of a colossal beast, its eye sockets dark.'),
   ('Rocks', 'rocks', 'obj', 'a cluster of pale boulders and a bleached giant vertebra half buried in bone dust.'),
   ('Log / deadwood', 'log', 'obj', 'a fallen giant rib bone half buried in pale dust, with a broken chain around it.'),
   ('River piece', 'river', 'obj', 'a short straight piece of a river of slow glowing green-gold daemon-fire in a channel of pale cracked rock, its two ends cut straight so pieces join.'),
   ('Lake', 'lake', 'obj', 'a small round pool of still dark red liquid with a rim of pale stone and small bones.'),
   ('Road', 'road', 'road', 'a road of worn bone-white flagstones and black iron edging dusted with pale bone dust, faint scratched-out holy script, pale tones only a little lighter than the ground.'),
  ],
  horizon=("A churning green-gold storm sky with a black sun. Distant pale dunes of bone dust, colossal half-buried ribcages and horned "
           "skulls on the horizon, black iron spikes hung with chains and the ruin of a great holy cathedral far away. Near ground: pale bone dust with small stones."),
  siege_city=("bone-white towers crowned with curved horns, tarnished silver roofs, chains and skulls along the walls and sickly green-gold "
              "light in the windows, a churning green-gold storm sky behind"),
  wall=dict(outside='pale bone dust and cracked stone with small bones', defences='black iron spikes and chained barricades',
            moat='a straight moat channel of glowing green-gold daemon-fire',
            build=("bone-white stone blocks and tarnished silver plates, black iron, curved horns on the towers, chains and small skulls "
                   "along the battlements, the horned-skull emblem above the gate, sickly green-gold lights")),
  keep=("a tall fallen cathedral-keep of bone-white stone and tarnished silver crowned with curved horns, a wide flat open platform on "
        "top surrounded by battlements where a ranged defender would stand (leave it empty), chains, skulls and green-gold light from its windows."),
  cannon=("a heavy bone-white siege cannon on a black iron carriage with spiked wheels, its long barrel ending in the fanged jaws of a horned daemon skull glowing green-gold, chains and small skulls hanging from it"),
  fire="a gout of green-gold daemon-fire and a burning shell",
  music=("Dark, sacred and hungry ambience music, instrumental, loopable, 64 BPM: a slow deep male choir chanting wordless broken hymns, "
         "a cathedral organ holding long minor chords that slowly bend out of tune, heavy chains dragged in a slow rhythm, low war drums, "
         "a distant tolling bell, faint inhuman whispers under the music, solemn, fallen and menacing, no vocals with words, seamless loop, same chord at start and end."),
  guild=("Interior of a fallen hexing chapel inside a bone-white fortress for the mage guild window of a grimdark sci-fi fantasy strategy game, "
         "painted digital art with crisp gritty detail, front view, 16:9. Walls of bone-white stone with defaced holy carvings, black iron "
         "chains hanging from the vaults, shelves of chained grimoires and skulls, green-gold candle flames, a large round window in the "
         "centre showing a green-gold storm sky over a bone desert, a binding circle of glowing runes on the floor, a lectern with an open chained book."),
  guild_arch="a horned bone arch with green-gold light inside",
  vault=("A small closed reliquary chest of bone-white stone and tarnished silver bound in black iron chains, a lock shaped like a horned skull biting a broken sword, broken wax seals, a faint green-gold glow leaking from the seam."),
  puzzle_window=("a fallen holy reliquary screen styled as a digital screen device — a heavy ornate frame of bone-white stone, tarnished silver, black iron chains and small horned skulls"),
  puzzle_emblem="a horned skull biting a broken sword",
  puzzle_cover=("a defaced illuminated war-scene: horned fallen knights on daemon steeds riding beneath a giant horned skull throne, chains, "
                "skulls and broken holy symbols in the margins, a green-gold storm sky. Rendered as a glowing digital image on a screen, with faint "
                "scan-lines and a subtle holographic shimmer, in bone-white, tarnished silver, dark red and green-gold."),
  structures_terrain=("TERRAIN: it stands on pale bone dust and bleached sand; small bones, a black iron spike hung with a chain and a "
                      "broken bone-white stone beside it, a faint green-gold glow, pale storm light."),
  structures_title='OSSUARY WASTES (Gravehorn Knights homeland)',
)

FACTIONS = {'grave': GRAVE}


def build(F):
    ID, out = F['id'], []
    w = out.append
    w(f"ASHEN OATH — NEW FACTION: {F['NAME']}  (code: {ID})")
    w('=' * 100)
    w(f"""
Names, emblems and designs are original (no trademarked names, symbols or logos), inspired by:
  - {F['NAME']} — {F['inspired']}

{F['ref_notes']}

Each part matches what the current factions have, in the order you would make it:
  1. Town design picture + the same town empty (the 13-plot plan, with Forge and Grail monument)
  2. 26 town building pictures, each copied from the design picture
  3. Creatures: 5 tiers, basic and upgraded, picture + movement sheet + attack sheet (2 of the 5 are ranged)
  4. Two commanders: avatar, map look, map movement, battlefield look, idle, casting
  5. Map town (3 levels: fort, citadel, castle) and faction crest
  6. Homeland terrain: ground texture (2), tree, tree cluster, mountain, rocks, log, river, lake, road
  7. Battle horizons (open field + siege), city wall strip (3 states), main keep, siege cannon
  8. Town music, mage guild room, closed mini-vault
  9. Grail puzzle window and cover
 10. Mines and map structures for the new homeland: a separate file, prompts_structures/structures_{ID}.txt
     (the same 71 objects as the other homelands)

Every prompt is complete on its own: copy and paste it as it is.

FILE NAMES
  Name each picture with the code in [brackets] (for example {ID}_hall1.jpg, {ID}_cr3u_attack.jpg). If you forget,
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
  - Pale armour on grey: keep the medium grey background (#808080) plain and even, and keep the green-gold fire close to
    the figure (no glow haze spreading over the grey), so I can cut it out cleanly.
  - If you have two good versions of something, send both and I will pick.
""")
    w(HSEP); w(F['NAME']); w(HSEP); w('')
    w('Inspired by: ' + F['inspired'][0].upper() + F['inspired'][1:])
    w('Lore: ' + F['lore'])
    w('Play style: ' + F['play'])
    w(F['home'])
    w('Look of the whole faction: ' + F['look'])
    w(''); w(F['trait']); w(F['skill'])

    SH, LIGHT, LAND, PLOT, STYLE, B = F['SHORT'], F['light'], F['land'], F['plot'], F['style'], F['buildings']
    # 1. town
    w(''); w(SEP); w(f"{SH} 1. TOWN DESIGN PICTURE AND EMPTY TOWN"); w(SEP)
    w("""The design picture is the whole town with its thirteen fully built buildings painted into the landscape. It fixes where every
building stands and how it looks; the building prompts below copy it. The empty town (picture 2) is the town before
anything is built: the game places the buildings back onto it.
THE PLAN (the same for every faction):
  BACK ROW   (ground line at 40% of the height):  Mage Guild 15% across · CASTLE 50% (widest) · GRAIL MONUMENT 85%
  MIDDLE ROW (ground line at 64%):  Town Hall 12% · Dwelling 5 31% · Dwelling 4 50% · Forge 69% · Recruitment Office 88%
  FRONT ROW  (ground line at 90%):  Dwelling 1 12% · Dwelling 2 31% · Trade Exchange 50% · Dwelling 3 69% · Supply Depot 88%
""")
    w(f"[{ID}_town_design]   PICTURE 1 — the town with all 13 buildings")
    w("Town screen panorama of a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty detail, in the style "
      "of a classic fantasy strategy town screen, 16:9, 1376 x 768, no text, no characters, no creatures. CAMERA: a fixed high "
      "three-quarter view looking slightly down onto the town, about 30 degrees above the ground, centred, horizon at about 22% "
      "from the top; every building faces the camera squarely, nearer buildings lower and larger, all on the same ground with "
      f"correct perspective and matching shadows, {LIGHT}. THE LAND: {LAND}. THE TOWN: thirteen buildings. {STYLE} They stand on "
      "thirteen flat plots in three rows with open ground and paths around every building, no building touching or hiding another:")
    for k in ['mg', 'castle', 'grail', 'hall', 'dw5', 'dw4', 'forge', 'tavern', 'dw1', 'dw2', 'market', 'dw3', 'depot']:
        plot, x, g, lab, size, d = B[k]
        w(f" - {plot} ({x} across, ground line {g}): {lab} — {size}: {d}")
    w("Keep the left and right edges calm. Even, readable lighting; every building clearly separated from its neighbours.")
    w('')
    w(f"[{ID}_town_empty]   PICTURE 2 — EDIT of picture 1")
    w(f"Edit the attached town picture: remove every building and leave only the land — {LAND} — with the empty flat plots and the "
      f"paths exactly where they were, the same camera, light, colours and size (1376 x 768). Where a building stood, paint plain {PLOT}. "
      "No buildings, no ruins, no characters, no text.")

    # 2. buildings
    w(''); w(SEP); w(f"{SH} 2. TOWN BUILDINGS (attach the design picture to every prompt)"); w(SEP)
    w(f"""RULES FOR EVERY BUILDING (already inside every prompt)
 - One building alone on a plain flat medium grey background (#808080) reaching every edge, standing on a small patch of
   {PLOT}, the patch the size of its plot. No other buildings, no characters, no text.
 - CAMERA, identical for all: the same high three-quarter view as the design picture, about 30 degrees above the ground.
 - 1376 x 1376, the building centred and filling about 80 percent of the width; crisp outline, no smoke or glow haze
   spreading onto the grey.
 - Levels of the same building share the SAME footprint, ground point and turn. Make the top level first, then the
   lower levels by EDITING it.
""")
    def bprompt(k, body):
        return ("Single building for the town screen of a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty "
                "detail, isolated on a plain flat medium grey background (#808080) reaching every edge, standing on a small patch of "
                f"{PLOT} the size of its plot, no other buildings, no characters, no text. CAMERA: high three-quarter view about 30 degrees "
                f"above the ground, {LIGHT}; the building faces the camera squarely, front face parallel to the bottom of the picture, "
                f"exactly as it stands on the {B[k][0]} plot of the attached town picture. 1376 x 1376, centred, filling about 80 percent "
                "of the width; crisp outline, no glow haze or smoke spreading onto the grey. THE BUILDING: " + body + ' ' + STYLE)
    plotkey = lambda code: 'mg' if code.startswith('mg') else 'hall' if code.startswith('hall') else 'castle' if code in ('castle', 'citadel', 'fort') else code.rstrip('u')
    lower = {c: (lab, par, body) for c, lab, par, body in F['levels']}
    order = ['castle', 'citadel', 'fort', 'hall3', 'hall2', 'hall1', 'mg5', 'mg4', 'mg3', 'mg2', 'mg1', 'tavern', 'market', 'depot', 'forge', 'grail',
             'dw1u', 'dw1', 'dw2u', 'dw2', 'dw3u', 'dw3', 'dw4u', 'dw4', 'dw5u', 'dw5']
    for code in order:
        k = plotkey(code)
        if code in lower:
            lab, par, body = lower[code]; tag = f'(EDIT of [{ID}_{par}])'
        else:
            lab, body, tag = F['names'][code], 'copy it from the attached picture — ' + B[k][5], '(copy it from picture 1: make this one first)'
        w(f"[{ID}_{code}]   {lab}   {tag}"); w(bprompt(k, body)); w('')

    # 3. creatures
    RIM = F['rim']
    w(SEP); w(f"{SH} 3. CREATURES"); w(SEP); w(F['ranged_note']); w('')
    still = lambda d: ("Single creature for a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty detail, realistic "
                       f"proportions. {d} Full body, three-quarter side view facing right. Plain flat medium grey background, even light from "
                       f"the upper left, {RIM}, no ground, no shadow, no text.")
    sheet = lambda kind, d, act: (f"Sprite sheet for a game, 5 columns by 5 rows, 25 frames, one continuous {kind} of the same creature in every frame: "
                                  f"{d} {act} Same size and same ground line in every cell, three-quarter side view facing right, painted grimdark "
                                  "digital art, plain flat medium grey background, no grid lines, no text.")
    for t, n, nu, kind, data, d, du, akind, act, mv in F['creatures']:
        akw = 'shooting sheet' if akind.startswith('RANGED') else 'attack sheet'
        w(f"···· Tier {t}: {n}  →  upgraded: {nu}   ({kind}) ····"); w(f"Suggested data: {data}"); w('')
        for code, label, desc, extra in [(f'cr{t}', n.title(), d, ''), (f'cr{t}u', nu.title(), du, ' (attach the basic creature as a reference)')]:
            w(f"{label} - picture{extra}   [file: {ID}_{code}]"); w(still(desc)); w('')
            w(f"{label} - movement sheet   [file: {ID}_{code}_move]"); w(sheet('looping MOVEMENT cycle', desc, mv)); w('')
            w(f"{label} - {akw}   [file: {ID}_{code}_attack]"); w(sheet(akind, desc, act)); w('')

    # 4. commanders
    w(SEP); w(f"{SH} 4. COMMANDERS"); w(SEP); w('')
    mapl = lambda d: (f"{d} for a grimdark sci-fi strategy game map. Seen from a high three-quarter angle about 45 degrees from above, facing right, "
                      "small readable silhouette, painted grimdark digital art, plain flat medium grey background, no text.")
    mapm = lambda d, act: ("Sprite sheet for a game, 5 columns by 5 rows, 25 frames, one continuous looping MOVEMENT cycle of the same vehicle or mount "
                           f"in every frame: {d}. {act} Seen from a high three-quarter angle about 45 degrees from above, facing right, same size and "
                           "same position in every cell, painted grimdark digital art, plain flat medium grey background, no grid lines, no text.")
    bat = lambda d: ("Single figure for a grimdark sci-fi fantasy strategy game, painted digital art with crisp gritty detail, realistic "
                     f"proportions: {d} Full body, three-quarter side view facing right. Plain flat medium grey background, even light from "
                     f"the upper left, {RIM}, no ground, no shadow, no text.")
    fig = lambda kind, d, act: (f"Sprite sheet for a game, 5 columns by 5 rows, 25 frames, one continuous {kind} of the same figure in every frame: {d} "
                                f"{act} Same size and same ground line in every cell, three-quarter side view facing right, painted grimdark digital art, "
                                "plain flat medium grey background, no grid lines, no text.")
    for i, (nm, cls, bio, data, av, ml, mm, bt, idle, cast) in enumerate(F['heroes'], 1):
        w(f"···· {nm}   ({F['short']} · {cls}) ····"); w(f"Bio: {bio}"); w(f"Suggested data: {data}"); w('')
        w(f"A. Avatar   [file: {ID}_hero{i}_avatar]"); w(av); w('')
        w(f"B. Map look   [file: {ID}_hero{i}_map]"); w(mapl(ml)); w('')
        w(f"C. Map movement   [file: {ID}_hero{i}_map_move]"); w(mapm(ml, mm)); w('')
        w(f"D. Battlefield look   [file: {ID}_hero{i}_battle]"); w(bat(bt)); w('')
        w(f"E. Battlefield idle   [file: {ID}_hero{i}_idle]"); w(fig('looping IDLE cycle', bt, idle)); w('')
        w(f"F. Battlefield rite (casting)   [file: {ID}_hero{i}_cast]"); w(fig('CASTING animation', bt, cast)); w('')

    # 5. map town + crest
    w(SEP); w(f"{SH} 5. MAP TOWN (3 LEVELS) AND CREST"); w(SEP)
    w("Make LEVEL 3 (castle) first, then LEVEL 2 and LEVEL 1 by EDITING it (same angle, gate position, ground patch and the two banner poles)."); w('')
    mt = ("Single object for the adventure map of a grimdark sci-fi fantasy strategy game, painted digital art in the same style as the map's "
          "structures and trees, 1024 x 1024, isolated on a plain flat medium grey background (#808080), no text, no frame, no characters. "
          "CAMERA: a high three-quarter view from the FRONT, about 40 degrees above the ground, looking straight at the town's main gate: the "
          "gate faces the viewer and sits at the bottom centre of the town, the walls run left and right from it toward the back, symmetrical "
          "and facing us like a classic fantasy strategy game map town. The whole town stands on a small irregular patch of its own ground, "
          "centred, filling about 80 percent of the picture width, compact so it reads at a size of 3 x 3 map tiles, soft light from the "
          "upper left and a soft contact shadow. Two tall poles stand in front of the gate, one on each side, each flying a PLAIN BLANK WHITE "
          f"banner (the game paints them in the owner's colour). THE TOWN: {F['maptown']} ")
    for lvl, txt in zip((3, 2, 1), F['maptown_levels']):
        w(f"[{ID}_map_town_{lvl}]"); w(mt + txt); w('')
    w(f"Faction crest (setup screen, square)   [file: {ID}_crest]"); w(F['crest']); w('')

    # 6. terrain
    w(SEP); w(f"{SH} 6. HOMELAND TERRAIN — {F['terrain_name']}"); w(SEP)
    w("Textures are seamless top-down squares the game repeats over the map. Objects are single pictures on plain grey. River: a straight piece with cut ends (the game joins and turns it). 2-3 versions of each tree, rock and mountain make the map look natural.")
    w('')
    pre = {
     'tex': ("Seamless tileable ground texture for the adventure map of a grimdark sci-fi fantasy strategy game, seen straight from above "
             "(top-down, flat, no perspective, no horizon), painted digital art in the style of classic fantasy strategy game terrain, "
             "1024 x 1024, even lighting with no strong shadows, the pattern must repeat seamlessly on all four edges, no objects bigger "
             "than a small stone, no text. "),
     'obj': ("Single object for the adventure map of a grimdark sci-fi fantasy strategy game, seen from a high three-quarter angle about 45 "
             "degrees from above, painted digital art, isolated on a plain flat medium grey background, soft light from the upper left, a "
             "small soft contact shadow under it, no text. "),
     'road': ("Seamless tileable road surface texture for the adventure map of a grimdark sci-fi fantasy strategy game, seen straight from above, "
              "flat, no perspective, filling the whole square with no edges or border, 1024 x 1024, even soft lighting, muted dark colours only "
              "slightly lighter than the surrounding ground, worn and old, painted digital art, no text. ")}
    for lab, code, kind, p in F['terrain']:
        w(f"{lab}   [file: {ID}_{code}]"); w(pre[kind] + p); w('')

    # 7. battle
    w(SEP); w(f"{SH} 7. BATTLE: HORIZONS, CITY WALL, KEEP, SIEGE CANNON"); w(SEP)
    w("Horizons: the band above the hexes on the battle screen; the horizon height and the empty near ground matter most."); w('')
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
    w(f"Horizon — open field ({F['terrain_name']})   [file: {ID}_horizon]"); w(hz + F['horizon']); w('')
    w(f"Horizon — siege of a {F['short']} city   [file: {ID}_horizon_siege]")
    w(hz + f"on the RIGHT half of the skyline (from 50 to 85 percent of the width) a besieged city seen from outside, at a distance: {F['siege_city']}. "
      "The city stands behind the horizon line, only its upper parts (towers, roofs, battlements) rising into the skyline band; its base is hidden "
      "behind the near ground. The left half: open land of the same terrain with smoke from the siege.")
    w(''); w("City wall strip — make INTACT first, then DAMAGED and DESTROYED by EDITING the intact picture (same size, same layout)."); w('')
    W_ = F['wall']
    ws = ("Game asset for a castle siege in a grimdark sci-fi fantasy strategy game, painted digital art, PORTRAIT format 9:16 (for example "
          "1152 x 2048), isolated on a plain flat medium grey background (#808080), no text, no frame, no border, no characters. WHAT IT IS: "
          "one long straight strip of ground cut out like a diorama tile, running from the TOP edge of the picture to the BOTTOM edge, filling "
          "about 90 percent of the picture height and about 70 percent of its width, centred. CAMERA: high angle, about 55 degrees above the "
          "ground, looking along the strip from its near (bottom) end. NO converging perspective: orthographic like an isometric game, so the "
          "far (top) end of the strip is exactly as wide as the near (bottom) end and all lines along the strip are perfectly vertical and "
          "parallel. The strip is not rotated, not tilted sideways, not seen from a corner. Its near end is cut straight and horizontal, with "
          "the cut earth face showing as a thin band along the bottom. Soft light from the upper left. LAYOUT ACROSS THE WIDTH, LEFT TO RIGHT, "
          f"IDENTICAL ALONG THE WHOLE LENGTH: 0 to 30 percent: outside ground where attackers come from ({W_['outside']}) with {W_['defences']}; "
          f"30 to 50 percent: {W_['moat']}, lined with low walls on both banks, running UNBROKEN the whole length from top to bottom (a narrow "
          "bridge crosses it only in front of the gate); 50 to 75 percent: the city wall with battlements, its front face turned LEFT toward the "
          "moat; 75 to 100 percent: a narrow walkway of paved ground inside the city. LAYOUT ALONG THE LENGTH, TOP TO BOTTOM: 0 to 15 percent: a "
          "square defence tower on the wall line, with an empty flat platform on top surrounded by battlements; 15 to 42 percent: straight wall; "
          "42 to 58 percent: the fortified main gate set in the wall, its closed doors facing LEFT, exactly centred in the length; 58 to 85 "
          "percent: straight wall; 85 to 100 percent: a second square defence tower like the first, with an empty flat platform on top. The "
          f"wall, moat and towers are built from {W_['build']}. STATE: ")
    w(f"Wall strip — intact   [file: {ID}_wall_intact]"); w(ws + "Everything undamaged and complete."); w('')
    w(f"Wall strip — damaged   [file: {ID}_wall_damaged]")
    w(ws + "THE SAME STRIP WITH THE SAME LAYOUT, SIZE AND POSITIONS (make it as an edit of the intact picture if your tool can): every part is battle-damaged but still standing: cracks, broken battlements, chunks blown out of the wall faces, the gate doors dented and split, scorch marks and thin smoke. Nothing moves; the moat and the outside ground are unchanged.")
    w('')
    w(f"Wall strip — destroyed   [file: {ID}_wall_destroyed]")
    w(ws + "THE SAME STRIP WITH THE SAME LAYOUT, SIZE AND POSITIONS (make it as an edit of the intact picture if your tool can): the wall sections, the gate and both towers are destroyed: only low heaps of rubble and jagged stumps no higher than a third of the original height remain exactly where they stood, the gate doors torn off and lying in pieces, smoke. The moat and the outside ground are unchanged.")
    w('')
    kp = ("Game asset for a castle siege on the battle screen of a grimdark sci-fi fantasy strategy game, painted digital art, isolated on a "
          "plain flat medium grey background, no text, no frame. Shown as a rectangular block of ground cut out like a diorama tile, seen from "
          "a high angle (about 50 degrees from above) looking along its length: the block runs straight from the TOP of the picture (far end) to "
          "the BOTTOM (near end), its sides and both ends cut perfectly straight, with the cut earth face visible at the near end so identical "
          "blocks can be joined end to end. The LEFT side of the block is the outside where attackers come from (rough ground with spikes and "
          "debris), the RIGHT side is the inside of the city. Soft light from the upper left. ")
    keep = "the tall main keep of a besieged city standing in the middle of the block, bigger and taller than the defence towers: " + F['keep']
    w(f"Main keep — intact   [file: {ID}_keep]"); w(kp + keep); w('')
    w(f"Main keep — destroyed   [file: {ID}_keep_destroyed]   (edit of the intact keep)")
    w(kp + "The ruined lower half of that main keep in the middle of the block, top collapsed, rubble and smoke: " + keep); w('')
    cn = ("Game asset for the battle screen of a grimdark sci-fi fantasy strategy game, side-on view from slightly above (about 25 degrees), "
          "painted digital art in the same style as the creature sprites, isolated on a plain flat medium grey background, soft light from the "
          "upper left, a small soft contact shadow, no text, no frame. ")
    w(f"Siege cannon — still   [file: {ID}_cannon]")
    w(cn + f"A siege cannon facing RIGHT: {F['cannon']}. Full machine in view, centred, about 70% of the picture width."); w('')
    w(f"Siege cannon — firing sheet (5 x 2)   [file: {ID}_cannon_fire]")
    w(cn + f"Sprite sheet, 5 columns and 2 rows of equal cells, the same siege cannon facing RIGHT in every cell at the same size and position: {F['cannon']}. Frames left to right, top row first: aiming, aiming, firing with {F['fire']}, recoil with dark smoke, recoil with dark smoke, smoke drifting, settling, settling, smoke clearing, back at rest.")
    w('')

    # 8. music, guild room, vault
    w(SEP); w(f"{SH} 8. TOWN MUSIC, MAGE GUILD ROOM, CLOSED MINI-VAULT"); w(SEP); w('')
    w(f"Town music (loopable)   [file: {ID}_theme]")
    w("For music generators (Suno, Udio, Stable Audio, ElevenLabs Music...): instrumental only, 1-3 minutes, made to LOOP: no fade-in, no fade-out.")
    w(F['music']); w('')
    w(f"Mage guild room (16:9, 1376 x 768)   [file: {ID}_guild_room]"); w("Same layout as the other guild rooms so the rites fit their niches.")
    w(F['guild'] + " Built into the walls: a vertical column of three empty square niches on the far left wall, a second column of three empty "
      "niches next to it, a row of four empty square niches in the front of the table at the bottom (two pairs), and one large empty niche on "
      f"the right framed by {F['guild_arch']}. All niches completely empty with a flat plain back wall. No people, no text, no letters, nothing in the niches.")
    w('')
    w(f"Closed mini-vault (locked rite, 512 x 512)   [file: {ID}_vault]")
    w("Square icon, front view, the object filling most of the picture, on a plain flat medium grey background, painted grimdark digital art, no text. " + F['vault'])
    w('')

    # 9. grail puzzle
    w(SEP); w(f"{SH} 9. GRAIL PUZZLE WINDOW AND COVER"); w(SEP)
    w("Rules (same as the other factions): no text, letters or numbers anywhere; the inner screen of the window is one flat very dark colour (#0b0f14); the cover is detailed EVENLY everywhere, with nothing important on the lines at 20%, 40%, 60%, 80% across and 33%, 66% down.")
    w('')
    w(f"[{ID}_puzzle_window]")
    w("User-interface window for a grimdark sci-fi fantasy strategy game, seen flat from the front, landscape, 1600 x 1000: " + F['puzzle_window'] +
      " around a large rectangular inner screen. The inner screen fills the middle of the picture (from 10% to 90% across and 15% to 85% down) and is "
      "one flat, even, very dark colour (#0b0f14) with nothing on it: no map, no glow, no reflections. On the frame: small details in the faction's "
      f"style (rivets, glyph-like abstract shapes, small status lamps, cables), and one small faction emblem centred on the top edge ({F['puzzle_emblem']}). "
      "Even lighting, painted digital art, no text, no letters, no numbers, plain flat medium grey (#808080) outside the frame.")
    w('')
    w(f"[{ID}_puzzle_cover]")
    w("Wide artwork for a puzzle in a grimdark sci-fi fantasy strategy game, landscape, 1500 x 900, seen flat from the front, filling the whole "
      f"picture edge to edge: {F['puzzle_cover']} Detailed evenly across the entire surface so every part of it has interesting detail, no large "
      "empty areas, nothing important exactly on the lines at 20%, 40%, 60%, 80% across or 33%, 66% down. No frame, no border, no jigsaw lines "
      "(the game adds them), no text, no letters, no numbers.")
    w('')
    w(SEP); w(f"{SH} 10. MINES AND MAP STRUCTURES"); w(SEP)
    w(f"See prompts_structures/structures_{ID}.txt: the same 71 map objects as the other homelands, set on the {F['terrain_name']} ground.")
    w('')
    (ROOT / F['out']).write_text('\n'.join(out) + '\n')

    src = (ROOT / 'prompts_structures/structures_silver.txt').read_text()
    s = src.replace(re.search(r'TERRAIN: [^\n]*', src).group(0), F['structures_terrain'])
    s = s.replace('[silver_', f'[{ID}_').replace('silver_shrine.jpg', f'{ID}_shrine.jpg')
    s = s.replace('SILVER HIGHLANDS (Silver Wardens homeland)', F['structures_title'])
    (ROOT / f'prompts_structures/structures_{ID}.txt').write_text(s)
    return len(out), s.count(f'[{ID}_')


if __name__ == '__main__':
    for key in sys.argv[1:] or FACTIONS:
        n, k = build(FACTIONS[key])
        print(f'{key}: {n} lines, {k} structures')
