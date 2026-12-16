// Achievements: earned across all games, kept in this browser (localStorage), shown in a gallery from the main menu.
// The game reports what happens (battles, digs, landings, the end of a game); state-based ones are checked at the
// start of each human turn. Medal art: assets/ui/ach/ach_<id>.webp
import { UNITS, ARTIFACTS, SPELLS, BUILD_ORDER, PLAYABLE_FACTIONS, FACTIONS, activeSets, unitValue } from './data.js';

const KEY = 'ashen-oath-achievements-v1';
export const ACHIEVEMENTS = [
  { id: 'first_win', name: 'First Oath Kept', desc: 'Win a game.' },
  { id: 'all_factions', name: 'Every Banner', desc: 'Win a game with each faction.' },
  { id: 'flawless', name: 'Not One Lost', desc: 'Win a battle without losing a single creature.' },
  { id: 'underdog', name: 'Against All Odds', desc: 'Win a battle against an army at least three times stronger.' },
  { id: 'siege', name: 'Walls Fall', desc: 'Capture an enemy town by siege.' },
  { id: 'capital', name: 'Grand Citadel', desc: 'Build every building in one town.' },
  { id: 'level10', name: 'Veteran Commander', desc: 'Raise a commander to level 10.' },
  { id: 'relic_set', name: 'Reliquary Complete', desc: 'Wear a full artifact set.' },
  { id: 'grail', name: 'The Grail Found', desc: 'Dig up the Ashen Heart.' },
  { id: 'speed', name: 'Lightning Campaign', desc: 'Win a game before the first day of month 2.' },
  { id: 'hard', name: 'Undying', desc: 'Win a game against the Undying Sovereign (Impossible) AI.' },
  { id: 'rich', name: 'War Chest', desc: 'Hold 100,000 auramite at once.' },
  { id: 'explorer', name: 'Cartographer', desc: 'Reveal the whole map.' },
  { id: 'ritemaster', name: 'Master of Rites', desc: 'Have a commander learn a level 5 rite.' },
  { id: 'horde', name: 'The Great Host', desc: 'Lead an army of 1,000 creatures.' },
  { id: 'void', name: 'Beyond the Edge', desc: 'Sail a void vessel across the void and land on the far shore.' },
];
const BY_ID = Object.fromEntries(ACHIEVEMENTS.map(a => [a.id, a]));
export const medal = id => `assets/ui/ach/ach_${id}.webp`;

function load() {
  try { const v = JSON.parse(localStorage.getItem(KEY)); if (v && v.got) return { got: v.got, wins: v.wins || [] }; } catch { /* storage blocked */ }
  return { got: {}, wins: [] };
}
let store = load();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch { /* storage blocked */ } };
const listeners = [];
export const onUnlock = fn => listeners.push(fn);
export const isUnlocked = id => !!store.got[id];
export const unlockedAt = id => store.got[id] || null;
export const progress = () => ({ got: ACHIEVEMENTS.filter(a => store.got[a.id]).length, total: ACHIEVEMENTS.length, wins: store.wins.slice() });
export function unlock(id) {
  if (!BY_ID[id] || store.got[id]) return false;
  store.got[id] = Date.now(); save();
  for (const fn of listeners) fn(BY_ID[id]);
  return true;
}
// for tests and the options screen
export function resetAll() { store = { got: {}, wins: [] }; save(); }

// state checks for one human player (start of their turn, after battles)
export function checkState(s, pid) {
  const p = s.players[pid]; if (!p || !p.human) return;
  if ((p.res.auramite || 0) >= 100000) unlock('rich');
  const heroes = Object.values(s.heroes).filter(h => h.owner === pid);
  for (const h of heroes) {
    if (h.level >= 10) unlock('level10');
    if (h.spells.some(k => SPELLS[k] && SPELLS[k].level >= 5)) unlock('ritemaster');
    if (h.army.reduce((n, st) => n + (st ? st.count : 0), 0) >= 1000) unlock('horde');
    if (activeSets(h).length) unlock('relic_set');
  }
  for (const o of Object.values(s.objects)) if (o.type === 'town' && o.owner === pid && BUILD_ORDER.every(k => o.built[k])) { unlock('capital'); break; }
  // a few tiles can never be seen (walled-off rock): 98 percent counts as the whole map
  const ex = p.explored; if (ex) { let n = 0; for (let i = 0; i < ex.length; i++) n += ex[i] ? 1 : 0; if (n >= ex.length * 0.98) unlock('explorer'); }
}

// after a battle: info from game.js runBattle
export function onBattle(s, info) {
  for (const side of [0, 1]) {
    const pid = info.owners[side]; if (pid == null || !s.players[pid] || !s.players[pid].human) continue;
    const won = info.winner === side && info.retreated !== side;
    if (!won) continue;
    if (info.lost[side] === 0 && info.enemyCount > 0) unlock('flawless');
    if (info.str[1 - side] >= info.str[side] * 3) unlock('underdog');
    if (info.siege && side === 0) unlock('siege');
  }
}

export function onEvent(s, pid, what) {
  if (pid == null || !s.players[pid] || !s.players[pid].human) return;
  if (what === 'grail' || what === 'void') unlock(what);
}

export function onGameOver(s, kind) {
  if (kind !== 'victory') return;
  for (const p of s.players) {
    if (!p.human || !p.alive) continue;
    unlock('first_win');
    if (s.day < 29) unlock('speed');
    if ((s.aiLevel ?? 1) >= 4 && s.players.some(q => !q.human)) unlock('hard');
    if (!store.wins.includes(p.faction)) { store.wins.push(p.faction); save(); }
    if (PLAYABLE_FACTIONS.every(f => store.wins.includes(f))) unlock('all_factions');
  }
}

// army strength the way the battle starts (for Against All Odds)
export function sideStrength(stacks, side) { let v = 0; for (const st of stacks) if (st.side === side && !st.summoned) v += st.start * unitValue(st.type); return v; }
export { UNITS, ARTIFACTS, FACTIONS };
