// Adventure-map AI: builds, recruits, and sends commanders after the best nearby prize.
import { AI_LEVELS, FACTIONS, RES_INFO, SITES, MAX_HEROES, unitValue, HIRE_COST, siteSpent, maxMana, maxSpellLevel, MAX_SKILLS, UNITS, maxMp } from './data.js';
import {
  G, isEnemy, computePaths, pathTo, moveHero, townsOf, heroesOf, armyStrength, objAt, heroAt,
  buildStatus, build, maxRecruit, recruit, hireHero, mergeGarrison, upgradeArmies, forgeSells, buyMachine, canCastAdventure, castAdventure, addToArmy, merchantBuy, merchantPrice,
} from './game.js';

const BUILD_PRIORITY = ['dw2', 'hall2', 'mg1', 'dw3', 'forge', 'fort', 'dw1u', 'depot', 'dw2u', 'citadel', 'dw4', 'mg2', 'dw3u', 'hall3', 'castle', 'dw5', 'dw4u', 'mg3', 'dw5u', 'market', 'mg4', 'mg5'];

export async function aiTurn(pid) {
  const s = G.s, p = s.players[pid];
  const nh = heroesOf(pid).length;
  if ((nh === 0 && p.res.auramite >= HIRE_COST) || (nh < 3 && s.day >= 3 && p.res.auramite >= HIRE_COST + 1500)) {
    const t = townsOf(pid).find(t => t.built.tavern && !heroAt(t.x, t.y));
    if (t) hireHero(t);
  }
  for (const t of townsOf(pid)) aiTown(t);
  // the wandering merchant: buy what the treasury can spare
  const we = s.weekEvent;
  if (we && we.type === 'merchant') for (const id of we.stock.slice()) if (p.res.auramite >= merchantPrice(id) + 6000) merchantBuy(pid, id);
  // strongest first: the main army moves, then the lesser commanders can bring it their troops
  const order = heroesOf(pid).slice().sort((a, b) => armyStrength(b.army, b) - armyStrength(a.army, a));
  for (const h of order) {
    if (!s.heroes[h.id]) continue;
    await aiHero(h);
    if (s.over) return;
  }
  for (const t of townsOf(pid)) {
    const h = heroAt(t.x, t.y);
    if (h && h.owner === pid) mergeGarrison(t, h);
  }
}


// ---------- situational awareness ----------
const level = () => G.s.aiLevel ?? 1;
const cheb = (a, b) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));
// tiles an enemy commander can cover in one day (road travel stretches it a little)
const reachOf = e => Math.ceil(maxMp(e) / 100) + 2;
// walls make a town much harder to take
export function wallFactor(t) { return !t.built.fort ? 1 : t.built.castle ? 1.6 : t.built.citadel ? 1.4 : 1.2; }
export function townDefence(t) {
  const vh = heroAt(t.x, t.y);
  return (armyStrength(t.garrison, null) + (vh ? armyStrength(vh.army, vh) : 0)) * wallFactor(t);
}
function enemyHeroes(pid) {
  return Object.values(G.s.heroes).filter(e => e.owner !== pid && isEnemy(e.owner, pid));
}
// own towns an enemy commander could reach by tomorrow with an army that would take them
export function threatenedTowns(pid) {
  const out = [];
  const foes = enemyHeroes(pid);
  for (const t of townsOf(pid)) {
    let worst = null;
    for (const e of foes) {
      if (cheb(e, t) > reachOf(e) * 1.6) continue;
      const es = armyStrength(e.army, e);
      if (es > townDefence(t) * 0.9 && (!worst || es > worst.str)) worst = { hero: e, str: es, near: cheb(e, t) <= reachOf(e) };
    }
    if (worst) out.push({ town: t, ...worst });
  }
  return out;
}
// enemy commanders that would beat this one and can reach a spot within a day
function dangerAt(h, my, foes, x, y) {
  for (const f of foes) if (f.str > my * 1.05 && Math.max(Math.abs(f.e.x - x), Math.abs(f.e.y - y)) <= f.reach) return f;
  return null;
}
// hand troops to a stronger commander, keeping a single weakest creature to march on with
function handOver(from, to) {
  let moved = 0;
  const stacks = from.army.map((st, i) => st && { st, i }).filter(Boolean).sort((a, b) => unitValue(a.st.type) - unitValue(b.st.type));
  stacks.forEach(({ st, i }, k) => {
    const n = k === 0 ? st.count - 1 : st.count;
    if (n <= 0 || !addToArmy(to.army, st.type, n)) return;
    moved += n;
    if (k === 0) st.count = 1; else from.army[i] = null;
  });
  return moved;
}

function aiTown(t) {
  const p = G.s.players[t.owner];
  for (const id of BUILD_PRIORITY) {
    if (buildStatus(t, id, p.res) === 'ok') { build(t, id); break; }
  }
  const h = heroAt(t.x, t.y);
  const army = h && h.owner === t.owner ? h.army : t.garrison;
  const us = FACTIONS[t.faction].units;
  for (let i = us.length - 1; i >= 0; i--) {
    const n = maxRecruit(t, us[i], p.res);
    if (n > 0) recruit(t, us[i], n, army);
  }
  if (h && h.owner === t.owner) { mergeGarrison(t, h); upgradeArmies(t, [h.army]); }
  // war machines for the commander in town, when the treasury can spare them
  if (h && h.owner === t.owner && t.built.forge) for (const k of forgeSells(t)) { const c = UNITS['wm_' + k].cost; if ((p.res.auramite || 0) >= (c.auramite || 0) + 2500 && (p.res.adamantium || 0) >= (c.adamantium || 0)) buyMachine(t, h, k); }
  else upgradeArmies(t, [t.garrison]);
}

async function aiHero(h) {
  const s = G.s;
  if (level() >= 1) aiMapSpells(h);
  for (let iter = 0; iter < 25; iter++) {
    if (!s.heroes[h.id] || s.over) return;
    const paths = computePaths(h, null, true);
    const target = pickTarget(h, paths);
    if (!target) return;
    if (target.feed) {   // bring the troops to the main army
      const path = pathTo(paths, target.x, target.y);
      if (!path || !path.length) return;
      const before = h.mp;
      await moveHero(h, path);
      if (!s.heroes[h.id]) return;
      const main = s.heroes[target.feed];
      if (main && cheb(main, h) <= 1) { handOver(h, main); h.fedDay = s.day; }
      if (h.mp === before) return;
      continue;
    }
    const path = pathTo(paths, target.x, target.y);
    if (!path || !path.length || path[0].step > h.mp) return;
    const before = h.mp;
    const tgt = objAt(target.x, target.y);
    await moveHero(h, path);
    if (!s.heroes[h.id]) return;
    // remember structures already tried, so a commander never shuttles back to one that gave nothing
    if (tgt && tgt.type === 'site') (h.aiSeen = h.aiSeen || {})[tgt.id] = s.day;
    const here = objAt(h.x, h.y);
    if (here && here.type === 'town' && here.owner === h.owner) mergeGarrison(here, h);
    if (h.mp === before) return;
  }
}


// map rites: Town Portal home to a town in danger, or out of reach of a stronger enemy
function aiMapSpells(h) {
  if (!canCastAdventure(h, 'portal') || h.mp < 300) return;
  const towns = townsOf(h.owner).filter(t => !heroAt(t.x, t.y) || heroAt(t.x, t.y) === h);
  if (!towns.length) return;
  const nearest = towns.slice().sort((a, b) => Math.hypot(a.x - h.x, a.y - h.y) - Math.hypot(b.x - h.x, b.y - h.y))[0];
  if (heroAt(nearest.x, nearest.y) === h || cheb(h, nearest) <= 6) return;
  const my = armyStrength(h.army, h);
  const foes = enemyHeroes(h.owner).map(e => ({ e, str: armyStrength(e.army, e), reach: reachOf(e) }));
  const threat = threatenedTowns(h.owner).find(th => th.town === nearest);
  const hunted = dangerAt(h, my, foes, h.x, h.y);
  if ((threat && (armyStrength(nearest.garrison, null) + my) * wallFactor(nearest) >= threat.str * 0.7) || hunted) {
    if (castAdventure(h, 'portal').ok) mergeGarrison(nearest, h);
  }
}

function pickTarget(h, paths) {
  const s = G.s, W = s.W;
  const my = armyStrength(h.army, h);
  const smart = level() >= 1;
  const foes = enemyHeroes(h.owner).map(e => ({ e, str: armyStrength(e.army, e), reach: reachOf(e) }));
  let best = null, bs = 0;
  const consider = (x, y, val, extra) => {
    const d = paths.dist[y * W + x];
    if (!isFinite(d) || val <= 0) return;
    // never walk into the reach of a commander who would win, unless the spot is a town of ours
    if (smart && !(extra && extra.safe) && dangerAt(h, my, foes, x, y)) return;
    const sc = val / (d + 300);
    if (sc > bs) { bs = sc; best = { x, y, ...(extra || {}) }; }
  };
  if (smart) {
    // towns under threat: go home and hold the walls (a commander standing in one stays put)
    for (const th of threatenedTowns(h.owner)) {
      const t = th.town, vh = heroAt(t.x, t.y);
      if (vh && vh !== h) continue;
      const hold = (armyStrength(t.garrison, null) + my) * wallFactor(t);
      if (hold < th.str * 0.6 && !(vh === h)) continue;   // too weak to make a difference
      consider(t.x, t.y, (th.near ? 14000 : 9000) + th.str * 0.2, { safe: true });
    }
    // hunted: fall back to the nearest town of ours
    if (dangerAt(h, my, foes, h.x, h.y)) for (const t of townsOf(h.owner)) { const vh = heroAt(t.x, t.y); if (!vh || vh === h) consider(t.x, t.y, 6000, { safe: true }); }
    // a lesser commander carries its troops to the main army once the early scramble is over
    if (s.day >= 6 && h.fedDay !== s.day && h.army.reduce((n, st) => n + (st ? st.count : 0), 0) > 1) {
      const main = heroesOf(h.owner).filter(o => o !== h).sort((a, b) => armyStrength(b.army, b) - armyStrength(a.army, a))[0];
      if (main && armyStrength(main.army, main) > my * 2 && my > armyStrength(main.army, main) * 0.08 && main.army.some((st, i) => !st || h.army.some(x => x && x.type === st.type)))
        consider(main.x, main.y, 1500 + my * 0.6, { feed: main.id });
    }
  }
  for (const o of Object.values(s.objects)) {
    switch (o.type) {
      case 'pile': consider(o.x, o.y, o.amount * RES_INFO[o.res].value * 0.6 + 200); break;
      case 'chest': consider(o.x, o.y, 900); break;
      case 'dock': if (o.owner !== h.owner) consider(o.x, o.y, 500); break;
      case 'cargo': consider(o.x, o.y, 900); break;
      case 'beacon': if (!(o.visited || []).includes(h.owner)) consider(o.x, o.y, 500); break;
      case 'relic': consider(o.x, o.y, 1600); break;
      case 'mine': if (o.owner !== h.owner && isEnemy(o.owner, h.owner)) consider(o.x, o.y, RES_INFO[o.res].rare ? 2600 : 2000); break;
      case 'site': {
        const S = SITES[o.kind], p = s.players[h.owner];
        if (o.kind === 'riftgate' || o.kind === 'undergate' || o.kind === 'siren' || o.kind === 'broker' || o.kind === 'trader' || o.kind === 'sanctuary' || o.kind === 'confessor') break;
        if (siteSpent(o, h, s.day)) {
          if (o.kind === 'derelict' && o.owner !== h.owner) consider(o.x, o.y, 2200);
          break;
        }
        if (o.kind === 'derelict' && o.cleared) { if (o.owner !== h.owner) consider(o.x, o.y, 2200); break; }
        if (o.kind === 'penal') { if (heroesOf(h.owner).length < MAX_HEROES) consider(o.x, o.y, 3000); break; }
        if (o.kind === 'blastdoor') { if ((p.keys || []).includes(o.color)) consider(o.x, o.y, 3000); break; }
        if (o.kind === 'keystation') { if (!(p.keys || []).includes(o.color)) consider(o.x, o.y, 1200); break; }
        if (S.guarded) {
          const gs = o.guard.count * unitValue(o.guard.unit);
          if (my > gs * 1.6) consider(o.x, o.y, 2200 + gs * 0.3);
          break;
        }
        if (!S.guarded && h.aiSeen && s.day - (h.aiSeen[o.id] ?? -99) < 7) break;
        const lvl = { litany: 1, canticle: 2, revelation: 3 }[o.kind];
        if (lvl && (h.spells.includes(o.spell) || maxSpellLevel(h) < lvl)) break;
        if (o.kind === 'hermit' && (h.skills[o.skill] || Object.keys(h.skills).length >= MAX_SKILLS)) break;
        if (o.kind === 'academy' && Object.keys(h.skills).length >= MAX_SKILLS) break;
        if (o.kind === 'smuggler' && o.stock && !o.stock.length) break;
        if (o.kind === 'armoury' && !h.army.some(st => st && UNITS[st.type].upgrade)) break;
        if (o.kind === 'voidfont' && h.mana >= maxMana(h) * 0.8) break;
        if (o.kind === 'librarium' && h.level < 10) break;
        if (/^(warcollege|sanctum|academy|engineforge|smuggler|armoury)$/.test(o.kind) && p.res.auramite < 6000) break;
        const VAL = { arena: 1800, librarium: 3000, engine: 2400, monolith: 1600, provinggrounds: 1400, watchtower: 1400, choir: 1200, archive: 1200,
          turbine: 700, geotap: 600, glasshouse: 600, droppod: 1000, bivouac: 800, scribe: 1400, litany: 900, canticle: 1100, revelation: 1300 };
        consider(o.x, o.y, VAL[o.kind] || 600);
        break;
      }
      case 'monster': {
        const ms = o.count * unitValue(o.unit);
        if (my > ms * 1.6) consider(o.x, o.y, 400 + ms * 0.3);
        break;
      }
      case 'town': {
        const vh = heroAt(o.x, o.y);
        const AL = AI_LEVELS[s.aiLevel ?? 1] || AI_LEVELS[1];
        if (o.owner !== h.owner && !isEnemy(o.owner, h.owner)) break;
        if (o.owner !== h.owner) {
          const ds = smart ? townDefence(o) : armyStrength(o.garrison, null) + (vh ? armyStrength(vh.army, vh) : 0);
          if (s.day >= AL.attackDay && my > ds * AL.ratio) consider(o.x, o.y, 8000 + (smart ? ds * 0.3 : 0));
        } else if (!vh) {
          const gs = armyStrength(o.garrison, null);
          if (gs > 0) consider(o.x, o.y, 500 + gs * 0.8);
        }
        break;
      }
    }
  }
  for (const e of Object.values(s.heroes)) {
    if (e.owner === h.owner || e.safe || !isEnemy(e.owner, h.owner)) continue;
    const t = objAt(e.x, e.y);
    if (t && t.type === 'town') continue;
    const es = armyStrength(e.army, e);
    // commanders threatening our towns are worth more
    const raider = smart && townsOf(h.owner).some(t => cheb(e, t) <= reachOf(e));
    if (my > es * 1.4) consider(e.x, e.y, 3000 + es * 0.5 + (raider ? 5000 : 0));
  }
  return best;
}
