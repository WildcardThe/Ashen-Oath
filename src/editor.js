// ---------------- map editor ----------------
// Hand-made maps, like the HoMM3 editor: paint ground, obstacles, roads and rivers, place towns, mines, treasure,
// creatures, structures, scenery, void objects and gates, on the surface and in the Undervoid; set the win and
// loss conditions, teams and starting bonuses; then save the map and play it. The editor runs on the
// adventure-map screen (same renderer); main.js hands it what it needs and routes clicks and drags here while
// ui.editor is set. A saved map has the shape generateMap returns, so Gm.newGame({ map }) can start a game on it.
import * as D from './data.js';
import { generateMap, MAP_SIZES, SIZE_NAMES, TOWN_FOOT, MINE_FOOT, SCENERY } from './map.js';

const STORE = 'ashen-oath-maps-v1';
const GROUNDS_TOP = [[6, 'Ash'], [0, 'Frozen'], [1, 'Scrap'], [2, 'Shale'], [3, 'Glass'], [7, 'Rust'], [8, 'Thorn'], [9, 'Silver'], [15, 'Ossuary'], [11, 'Void']];
const GROUNDS_UNDER = [[12, 'Undervoid'], [14, 'Ashen Deep'], [11, 'Void']];
const OBST = [['mtn', 'Mountains', 0], ['forest', 'Forest', 4], ['rocks', 'Rocks', 1], ['crag', 'Crags', 3], ['pool', 'Pool', null]];
const LINE_TOOLS = [['road', 'Road'], ['river', 'River'], ['erase', 'Erase']];
const OBJ_TOOLS = [['town', 'Town'], ['mine', 'Mine'], ['pile', 'Resource'], ['chest', 'Chest'], ['relic', 'Artifact'], ['monster', 'Creatures'],
  ['site', 'Structure'], ['scenery', 'Scenery'], ['grail', 'Grail']];
const VOID_TOOLS = [['dock', 'Void Dock'], ['vessel', 'Vessel'], ['rift', 'Warp rift'], ['cargo', 'Cargo'], ['beacon', 'Beacon'], ['asteroid', 'Asteroid']];
const GATE_TOOLS = [['undergate', 'Rift Gate'], ['riftgate', 'Teleport'], ['inspect', 'Inspect']];
const OLD_SITES = new Set(['observatory', 'citadel', 'reactor', 'foundry', 'shrine', 'undergate', 'riftgate']);
const NEUTRAL_UNITS = () => Object.keys(D.UNITS).filter(k => !D.UNITS[k].faction || D.UNITS[k].faction === 'neutral');
const footOf = o => (o.type === 'town' ? TOWN_FOOT : o.type === 'mine' || o.type === 'site' ? MINE_FOOT : []);
const BRUSH_TOOLS = new Set(['ground', 'obst', 'road', 'river', 'erase', 'asteroid']);
const BONUS = [['random', 'Random'], ['gold', '2,500 auramite'], ['art', 'An artifact'], ['res', 'Materials']];
const WIN = [['standard', 'Defeat every enemy'], ['capture', 'Capture a town'], ['grail', 'Find the Ashen Heart'], ['wealth', 'Gather auramite']];
const LOSS = [['standard', 'Lose every town and commander'], ['town', 'Lose a town'], ['days', 'Run out of time']];
const defaultSettings = () => ({ desc: '', win: { type: 'standard', x: 0, y: 0, amount: 100000 }, loss: { type: 'standard', x: 0, y: 0, days: 120 }, players: {} });

export function createEditor(api) {
  const { G, Gm, ui, $, modal, toast, esc } = api;
  let tool = 'ground', ground = 6, obst = 'mtn', brush = 1, painting = false, dirtyBox = null, mapName = 'Untitled map';
  let settings = defaultSettings(), river = null, undo = [], redo = [], strokeSnap = null;
  const opt = { owner: 0, faction: 'concord', res: 'auramite', unit: 'scuttler', level: 1, count: 0, site: 'turbine', rarity: 'T', scenery: 'ruin_gate' };
  let fac = null;   // the generator's structure, creature and treasure makers
  const makers = () => fac || (fac = generateMap(1, { size: 'S', factories: true }));
  const s = () => G.s;
  const T = (x, y) => (x < 0 || y < 0 || x >= s().W || y >= s().H ? null : s().tiles[y * s().W + x]);
  const LH = () => s().LH || s().H;
  const levelOf = y => Math.floor(y / LH());
  const under = () => (ui.level || 0) === 1;
  const sameLevel = (y1, y2) => levelOf(y1) === levelOf(y2);

  // ---------- blank maps ----------
  const blankTile = (t, g, edge, uLevel) => ({ t: edge && t !== 11 ? 4 : t, g: edge && uLevel ? 13 : g, road: false, blk: false, b: 0, z: 0, v: Math.floor(Math.random() * 1e9) });
  function blankLevel(W, H, base, uLevel) {
    const tiles = new Array(W * H);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) tiles[y * W + x] = blankTile(base, base, x === 0 || y === 0 || x === W - 1 || y === H - 1, uLevel);
    return tiles;
  }
  function blankState(size, base) {
    const W = MAP_SIZES[size] || 48;
    settings = defaultSettings();
    return stateFor({ W, H: W, LH: W, levels: 1, tiles: blankLevel(W, W, base, false), towns: [], objects: [], scenery: [], rivers: [], grail: null });
  }
  // the editor shows a map through an ordinary game state: six lords (for the flag colours), all land explored
  function stateFor(m) {
    const st = {
      version: 4, editor: true, template: 'custom', seed: 1, W: m.W, H: m.H, LH: m.LH || m.H, levels: m.levels || 1, tiles: m.tiles, scenery: m.scenery || [], rivers: m.rivers || [],
      objects: {}, nextId: 1, heroes: {}, day: 1, current: 0, over: null, viewer: 0, grail: m.grail || null,
      players: D.PLAYER_COLORS.map((color, id) => ({ id, human: id === 0, faction: D.PLAYABLE_FACTIONS[id % D.PLAYABLE_FACTIONS.length], team: id, name: `Player ${id + 1}`, color,
        res: {}, explored: new Array(m.W * m.H).fill(1), pool: [], retreated: [], alive: true })),
    };
    G.s = st;
    for (const t of m.towns || []) Gm.addObj(townObj(t.x, t.y, t.owner, t.faction, t.name));
    for (const o of m.objects || []) Gm.addObj({ ...o });
    Gm.rebuildIndex();
    return st;
  }
  const townObj = (x, y, owner, faction, name) => ({ type: 'town', x, y, owner: owner ?? null, faction: D.PLAYABLE_FACTIONS.includes(faction) ? faction : 'concord',
    name: name || D.FACTIONS[D.PLAYABLE_FACTIONS.includes(faction) ? faction : 'concord'].townNames[0], built: { dw1: true, tavern: true, fort: true }, avail: {}, garrison: Array(7).fill(null) });

  // the state back into a map that newGame can start from
  function toMap() {
    const st = s(), towns = [], objects = [];
    for (const o of Object.values(st.objects)) {
      if (o.type === 'town') towns.push({ x: o.x, y: o.y, owner: o.owner, faction: o.faction, name: o.name });
      else { const c = { ...o }; delete c.id; objects.push(c); }
    }
    return { name: mapName, W: st.W, H: st.H, LH: LH(), levels: st.levels || 1, tiles: st.tiles.map(t => ({ ...t })), towns, objects,
      scenery: st.scenery.map(c => ({ ...c })), rivers: st.rivers.map(r => ({ ...r, pts: r.pts.map(p => [...p]) })), zones: [], gates: [], grail: st.grail && { ...st.grail },
      settings: JSON.parse(JSON.stringify(settings)) };
  }

  // ---------- entering and leaving ----------
  function refreshView() {
    const st = s();
    api.resetTerrain(); ui.mmCache = null;
    ui.fog = document.createElement('canvas'); ui.fog.width = st.W; ui.fog.height = st.H; ui.fogDirty = true;
    $('#lvl-btn').hidden = (st.levels || 1) < 2;
    if ((st.levels || 1) < 2 && ui.level) { ui.level = 0; }
    api.setLevel(ui.level || 0);
    api.drawMinimap();
  }
  function open(st) {
    ui.editor = api.editorHooks;
    api.showScreen('game');
    $('#game').classList.add('editing');
    ui.level = 0; ui.path = null; ui.target = null; ui.busy = false; ui.selId = null;
    undo = []; redo = []; river = null;
    refreshView(); panel();
    requestAnimationFrame(() => api.centerOn({ x: st.W >> 1, y: LH() >> 1 }));
  }
  function close() {
    ui.editor = null; $('#game').classList.remove('editing');
    $('#ed-panel')?.remove(); G.s = null; api.showScreen('menu');
  }
  async function start() {
    const v = await modal({ title: 'Map Editor', cls: 'metal', html: `<p class="muted">Make your own maps: paint the land, place towns, treasure and creatures, set how the map is won, then save it and play it from New Game.</p>`,
      buttons: [{ label: 'New map', value: 'new', primary: true }, { label: 'Open a saved map', value: 'load' }, { label: 'Import a map file', value: 'import' }, { label: 'Back', value: null, cancel: true }] });
    if (v === 'new') return newMap();
    if (v === 'load') return loadMap();
    if (v === 'import') return importMap();
  }
  async function newMap() {
    const sizes = ['S', 'M', 'L', 'XL', 'G'];
    const v = await modal({ title: 'New map', cls: 'metal', html: `<div class="ed-form">
      <label>Name <input id="ed-name" value="Untitled map" maxlength="40"></label>
      <label>Size <select id="ed-size">${sizes.map(k => `<option value="${k}" ${k === 'M' ? 'selected' : ''}>${SIZE_NAMES[k]} · ${MAP_SIZES[k]}</option>`).join('')}</select></label>
      <label>Ground <select id="ed-ground">${GROUNDS_TOP.map(([t, n]) => `<option value="${t}">${n}</option>`).join('')}</select></label>
      <label>Undervoid level <select id="ed-under"><option value="0">No</option><option value="1">Yes</option></select></label></div>`,
      buttons: [{ label: 'Create', value: 'ok', primary: true }, { label: 'Cancel', value: null, cancel: true }],
      onClose: (val, w) => val === 'ok' ? { name: w.querySelector('#ed-name').value.trim() || 'Untitled map', size: w.querySelector('#ed-size').value, ground: +w.querySelector('#ed-ground').value, under: w.querySelector('#ed-under').value === '1' } : null });
    if (!v) return;
    mapName = v.name; ground = v.ground === 11 ? 6 : v.ground;
    const st = blankState(v.size, v.ground);
    if (v.under) addUndervoid(false);
    open(st);
  }

  // ---------- the Undervoid ----------
  function addUndervoid(view = true) {
    const st = s(); if ((st.levels || 1) > 1) return;
    const H = st.H;
    st.tiles = st.tiles.concat(blankLevel(st.W, H, 12, true));
    st.H = H * 2; st.LH = H; st.levels = 2;
    for (const p of st.players) p.explored = new Array(st.W * st.H).fill(1);
    Gm.rebuildIndex();
    if (view) { refreshView(); panel(); toast('The Undervoid was added: switch levels with the button on the minimap or U.', 'good'); }
  }
  async function removeUndervoid() {
    const st = s(); if ((st.levels || 1) < 2) return;
    const ok = await modal({ title: 'Remove the Undervoid?', html: '<p>Everything placed in the Undervoid is removed with it.</p>', buttons: [{ label: 'Remove', value: true, primary: true }, { label: 'Keep it', value: false, cancel: true }] });
    if (!ok) return;
    snap();
    const H = st.LH;
    for (const o of Object.values(st.objects)) if (o.y >= H || (o.kind === 'undergate')) Gm.removeObj(o);
    st.scenery = st.scenery.filter(c => c.y < H); st.rivers = st.rivers.filter(r => r.pts.every(([, y]) => y < H));
    st.tiles = st.tiles.slice(0, st.W * H); st.H = H; st.LH = H; st.levels = 1;
    for (const p of st.players) p.explored = new Array(st.W * st.H).fill(1);
    ui.level = 0; Gm.rebuildIndex(); refreshView(); panel();
  }

  // ---------- undo ----------
  // every change first stores the whole map (tiles packed small), up to 40 steps back
  const snapshot = () => JSON.stringify(pack(toMap()));
  function snap() { undo.push(snapshot()); if (undo.length > 40) undo.shift(); redo = []; }
  function restore(json) {
    const cam = { ...ui.cam }, lvl = ui.level || 0, m = unpack(JSON.parse(json));
    settings = m.settings || defaultSettings();
    stateFor(m); ui.level = (m.levels || 1) > 1 ? lvl : 0;
    refreshView(); ui.cam.x = cam.x; ui.cam.y = cam.y; api.clampCam(); panel();
  }
  function doUndo() { if (!undo.length) { toast('Nothing to undo.'); return; } redo.push(snapshot()); restore(undo.pop()); }
  function doRedo() { if (!redo.length) { toast('Nothing to redo.'); return; } undo.push(snapshot()); restore(redo.pop()); }

  // ---------- saving ----------
  const store = () => { try { return JSON.parse(localStorage.getItem(STORE) || '{}') || {}; } catch { return {}; } };
  // tiles are stored compactly: [ground type, ground under obstacles, obstacle kind, flags, variation, asteroid]
  const pack = m => ({ ...m, tiles: m.tiles.map(t => [t.t, t.g ?? t.t, t.b || 0, (t.road ? 1 : 0) | (t.blk ? 2 : 0) | (t.river ? 4 : 0), (t.v || 0) % 100000, t.ast || 0]) });
  const unpack = m => ({ ...m, tiles: m.tiles.map(a => Array.isArray(a) ? { t: a[0], g: a[1], b: a[2], road: !!(a[3] & 1), blk: !!(a[3] & 2), river: !!(a[3] & 4), z: 0, v: a[4], ...(a[5] ? { ast: a[5] } : {}) } : a) });
  function saveMap() {
    const all = store(); all[mapName] = { name: mapName, ts: Date.now(), W: s().W, levels: s().levels || 1, towns: Object.values(s().objects).filter(o => o.type === 'town').length, map: pack(toMap()) };
    try { localStorage.setItem(STORE, JSON.stringify(all)); toast(`Saved "${mapName}".`, 'good'); } catch { toast('Could not save: storage is full. Use Export instead.'); }
  }
  async function saveAs() {
    const v = await modal({ title: 'Save map', cls: 'metal', html: `<div class="ed-form"><label>Name <input id="ed-name" value="${esc(mapName)}" maxlength="40"></label></div>`,
      buttons: [{ label: 'Save', value: 'ok', primary: true }, { label: 'Cancel', value: null, cancel: true }],
      onClose: (val, w) => val === 'ok' ? w.querySelector('#ed-name').value.trim() : null });
    if (!v) return; mapName = v; saveMap(); panel();
  }
  async function pickSaved(title, del = false) {
    const all = store(), keys = Object.keys(all).sort((a, b) => all[b].ts - all[a].ts);
    if (!keys.length) { await modal({ title, html: '<p class="muted">No saved maps yet. Make one in the Map Editor.</p>' }); return null; }
    return modal({ title, cls: 'metal', html: `<div class="ed-list">${keys.map(k => `<div class="ed-row"><button class="btn" data-k="${esc(k)}"><b>${esc(k)}</b> <small class="muted">${all[k].W}×${all[k].W}${all[k].levels > 1 ? ' + Undervoid' : ''} · ${all[k].towns} towns · ${new Date(all[k].ts).toLocaleDateString()}</small></button>${del ? `<button class="btn sm" data-del="${esc(k)}" title="Delete this map">✕</button>` : ''}</div>`).join('')}</div>`,
      buttons: [{ label: 'Cancel', value: null, cancel: true }],
      onMount: (w, done) => {
        w.querySelectorAll('[data-k]').forEach(b => b.onclick = () => done(b.dataset.k));
        w.querySelectorAll('[data-del]').forEach(b => b.onclick = () => { const a = store(); delete a[b.dataset.del]; try { localStorage.setItem(STORE, JSON.stringify(a)); } catch { /* ignore */ } b.parentElement.remove(); });
      } });
  }
  function loadEntry(m) { mapName = m.name || 'Untitled map'; settings = { ...defaultSettings(), ...(m.settings || {}) }; open(stateFor(m)); }
  async function loadMap() { const k = await pickSaved('Open a map', true); if (!k) return; loadEntry(unpack(store()[k].map)); }
  function exportMap() {
    const blob = new Blob([JSON.stringify({ ashenOathMap: 1, ...pack(toMap()) })], { type: 'application/json' });
    const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = mapName.replace(/[^\w\- ]+/g, '').trim().replace(/\s+/g, '_') + '.aomap.json';
    document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
  }
  function importMap() {
    const inp = document.createElement('input'); inp.type = 'file'; inp.accept = '.json,application/json';
    inp.onchange = async () => {
      try {
        const m = JSON.parse(await inp.files[0].text());
        if (!m.ashenOathMap || !m.W || !Array.isArray(m.tiles) || m.tiles.length !== m.W * m.H) throw new Error('bad');
        loadEntry(unpack({ ...m, name: String(m.name || 'Imported map').slice(0, 40) }));
      } catch { toast('That file is not an Ashen Oath map.'); }
    };
    inp.click();
  }

  // ---------- map settings: description, win and loss conditions, teams, bonuses ----------
  const townsNow = () => Object.values(s().objects).filter(o => o.type === 'town');
  const ownersNow = () => [...new Set(townsNow().filter(t => t.owner != null).map(t => t.owner))].sort((a, b) => a - b);
  const townLabel = t => `${t.name} (${t.owner == null ? 'neutral' : 'Player ' + (t.owner + 1)}) at ${t.x}, ${t.y % LH()}${levelOf(t.y) ? ' Undervoid' : ''}`;
  async function editSettings() {
    const towns = townsNow(), owners = ownersNow(), S = settings;
    const townSel = (id, cur) => towns.length ? `<select id="${id}">${towns.map(t => `<option value="${t.x},${t.y}" ${cur.x === t.x && cur.y === t.y ? 'selected' : ''}>${esc(townLabel(t))}</option>`).join('')}</select>` : '<em class="muted">place a town first</em>';
    const html = `<div class="ed-form ed-settings">
      <label>Description <textarea id="es-desc" rows="3" maxlength="600">${esc(S.desc || '')}</textarea></label>
      <h4>Victory</h4>
      <label>Condition <select id="es-win">${WIN.map(([k, n]) => `<option value="${k}" ${S.win.type === k ? 'selected' : ''}>${n}</option>`).join('')}</select></label>
      <label class="es-w es-capture">Town ${townSel('es-wtown', S.win)}</label>
      <label class="es-w es-wealth">Auramite <input id="es-amount" type="number" min="1000" step="1000" value="${S.win.amount || 100000}"></label>
      <p class="muted es-note">Defeating every enemy always wins as well.</p>
      <h4>Defeat</h4>
      <label>Condition <select id="es-loss">${LOSS.map(([k, n]) => `<option value="${k}" ${S.loss.type === k ? 'selected' : ''}>${n}</option>`).join('')}</select></label>
      <label class="es-l es-town">Town ${townSel('es-ltown', S.loss)}</label>
      <label class="es-l es-days">Days <input id="es-days" type="number" min="7" max="2000" value="${S.loss.days || 120}"></label>
      <h4>Players</h4>
      ${owners.length ? `<table class="ed-ptable"><tr><th></th><th>Team</th><th>Starting bonus</th><th>Who plays</th></tr>${owners.map(o => { const P = S.players[o] || {}; return `<tr data-o="${o}">
        <td><span class="ed-dot" style="background:${D.PLAYER_COLORS[o]}"></span>Player ${o + 1}</td>
        <td><select class="es-team">${D.PLAYER_COLORS.map((_, i) => `<option value="${i}" ${(P.team ?? o) === i ? 'selected' : ''}>${i + 1}</option>`).join('')}</select></td>
        <td><select class="es-bonus">${BONUS.map(([k, n]) => `<option value="${k}" ${(P.bonus || 'random') === k ? 'selected' : ''}>${n}</option>`).join('')}</select></td>
        <td><select class="es-who"><option value="any" ${P.who !== 'ai' ? 'selected' : ''}>Human or computer</option><option value="ai" ${P.who === 'ai' ? 'selected' : ''}>Computer only</option></select></td></tr>`; }).join('')}</table>
        <p class="muted es-note">Players on the same team are allies.</p>` : '<p class="muted">Players appear here once towns with owners are on the map.</p>'}</div>`;
    const v = await modal({ title: 'Map settings', cls: 'metal ed-settings-win', html, buttons: [{ label: 'Apply', value: 'ok', primary: true }, { label: 'Cancel', value: null, cancel: true }],
      onMount: w => {
        const sync = () => { const wt = w.querySelector('#es-win').value, lt = w.querySelector('#es-loss').value;
          w.querySelectorAll('.es-w').forEach(e => e.hidden = !e.classList.contains('es-' + wt)); w.querySelectorAll('.es-l').forEach(e => e.hidden = !e.classList.contains('es-' + lt)); };
        w.querySelector('#es-win').onchange = sync; w.querySelector('#es-loss').onchange = sync; sync();
      },
      onClose: (val, w) => {
        if (val !== 'ok') return null;
        const xy = id => { const e = w.querySelector('#' + id); if (!e || !e.value) return { x: 0, y: 0 }; const [x, y] = e.value.split(',').map(Number); return { x, y }; };
        const n = { desc: w.querySelector('#es-desc').value.trim(), win: { type: w.querySelector('#es-win').value, ...xy('es-wtown'), amount: Math.max(1000, +w.querySelector('#es-amount').value || 100000) },
          loss: { type: w.querySelector('#es-loss').value, ...xy('es-ltown'), days: Math.max(7, +w.querySelector('#es-days').value || 120) }, players: {} };
        w.querySelectorAll('tr[data-o]').forEach(r => { n.players[r.dataset.o] = { team: +r.querySelector('.es-team').value, bonus: r.querySelector('.es-bonus').value, who: r.querySelector('.es-who').value }; });
        return n;
      } });
    if (!v) return;
    snap(); settings = v; toast('Map settings applied.', 'good');
  }

  // ---------- playing a map ----------
  // lords are the owners of the towns on the map, in colour order; each plays the faction of its first town
  function playersOf(m) {
    const owners = [...new Set(m.towns.filter(t => t.owner != null).map(t => t.owner))].sort((a, b) => a - b);
    return owners.map(o => ({ owner: o, faction: m.towns.find(t => t.owner === o).faction, ...((m.settings && m.settings.players && m.settings.players[o]) || {}) }));
  }
  function problems(m) {
    const out = [], ps = playersOf(m), S = m.settings || defaultSettings();
    if (ps.length < 2) out.push('Place towns for at least two players (a town with an owner is a player\'s home).');
    if (ps.length >= 2 && new Set(ps.map(p => p.team ?? p.owner)).size < 2) out.push('All players are on one team: put at least one on another team.');
    if (ps.length && ps.every(p => p.who === 'ai')) out.push('Every player is set to computer only: leave at least one for a human.');
    for (const t of m.towns) { const q = m.tiles[t.y * m.W + t.x]; if (!q || !D.TERRAIN[q.t].pass) out.push(`The town at ${t.x},${t.y} stands on ground nobody can walk on.`); }
    const townAt = (x, y) => m.towns.some(t => t.x === x && t.y === y);
    if (S.win.type === 'capture' && !townAt(S.win.x, S.win.y)) out.push('The town to capture is no longer on the map: pick it again in Map settings.');
    if (S.loss.type === 'town' && !townAt(S.loss.x, S.loss.y)) out.push('The town that must not be lost is no longer on the map: pick it again in Map settings.');
    if (S.win.type === 'grail' && !m.grail) out.push('The victory condition is to find the Ashen Heart, but no Grail spot is placed.');
    const gates = {}; for (const o of m.objects) if (o.type === 'site' && (o.kind === 'undergate' || o.kind === 'riftgate')) (gates[o.kind + o.pair] = gates[o.kind + o.pair] || []).push(o);
    for (const g of Object.values(gates)) if (g.length !== 2) out.push(`A ${D.SITES[g[0].kind].name} has no twin: place its other end or erase it.`);
    return out;
  }
  // owners are renumbered 0..n-1 for the game; the chosen human row plays, the rest are AI
  async function playMap(m, humanPick = true) {
    const bad = problems(m);
    if (bad.length) { await modal({ title: 'The map is not ready', html: `<ul>${bad.map(b => `<li>${esc(b)}</li>`).join('')}</ul>` }); return false; }
    const ps = playersOf(m), S = m.settings || defaultSettings();
    const open = ps.map((p, i) => [p, i]).filter(([p]) => p.who !== 'ai');
    let human = open[0][1];
    if (humanPick) {
      const v = await modal({ title: `Play "${esc(m.name || 'Custom map')}"`, cls: 'metal', html: `${S.desc ? `<p>${esc(S.desc)}</p>` : ''}<p class="muted">${esc(conditionText(S))}</p><p class="muted">Which lord do you play? The others are led by the computer.</p>
        <div class="ed-list">${open.map(([p, i]) => `<button class="btn" data-i="${i}"><span class="ed-dot" style="background:${D.PLAYER_COLORS[p.owner]}"></span> ${esc(D.FACTIONS[p.faction].name)} <small class="muted">team ${(p.team ?? p.owner) + 1}</small></button>`).join('')}</div>`,
        buttons: [{ label: 'Cancel', value: null, cancel: true }], onMount: (w, done) => w.querySelectorAll('[data-i]').forEach(b => b.onclick = () => done(+b.dataset.i)) });
      if (v == null) return false; human = v;
    }
    const remap = new Map(ps.map((p, i) => [p.owner, i]));
    const map = { ...m, towns: m.towns.map(t => ({ ...t, owner: t.owner == null ? null : remap.get(t.owner) })), objects: m.objects.map(o => ('owner' in o && o.owner != null ? { ...o, owner: remap.get(o.owner) ?? null } : o)) };
    const teams = [...new Set(ps.map(p => p.team ?? p.owner))];
    const players = ps.map((p, i) => ({ faction: p.faction, human: i === human, team: teams.indexOf(p.team ?? p.owner), color: D.PLAYER_COLORS[p.owner], commander: 'random', bonus: p.bonus || 'random', name: i === human ? 'You' : undefined }));
    ui.editor = null; $('#game').classList.remove('editing'); $('#ed-panel')?.remove();
    api.startCustom({ map, players, size: m.W, seed: (Math.random() * 1e9) | 0, scenario: { win: S.win, loss: S.loss, desc: S.desc, text: conditionText(S) } });
    return true;
  }
  function conditionText(S) {
    const w = S.win.type === 'capture' ? `Victory: capture the town at ${S.win.x}, ${S.win.y % LHof(S)}, or defeat every enemy.` : S.win.type === 'grail' ? 'Victory: find the Ashen Heart, or defeat every enemy.'
      : S.win.type === 'wealth' ? `Victory: gather ${(+S.win.amount).toLocaleString()} auramite, or defeat every enemy.` : 'Victory: defeat every enemy.';
    const l = S.loss.type === 'town' ? ` Defeat: losing the town at ${S.loss.x}, ${S.loss.y % LHof(S)}.` : S.loss.type === 'days' ? ` Defeat: the war is not won within ${S.loss.days} days.` : '';
    return w + l;
  }
  const LHof = () => (G.s && G.s.LH) || 1e9;
  async function playSaved() {
    const k = await pickSaved('Play a custom map'); if (!k) return;
    const m = unpack(store()[k].map);
    return playMap({ ...m, settings: { ...defaultSettings(), ...(m.settings || {}) } });
  }

  // ---------- painting ----------
  const box = (x, y) => { const r = brush - 1, a = Math.floor(r / 2), b = r - a; return [x - a, y - a, x + b, y + b]; };
  function touch(x0, y0, x1, y1) {
    dirtyBox = dirtyBox ? [Math.min(dirtyBox[0], x0), Math.min(dirtyBox[1], y0), Math.max(dirtyBox[2], x1), Math.max(dirtyBox[3], y1)] : [x0, y0, x1, y1];
  }
  const objOn = (x, y) => Gm.objAt(x, y) || Gm.footAt(x, y);
  const sceneryOn = (x, y) => s().scenery.find(c => SCENERY[c.sprite] && SCENERY[c.sprite].foot.some(([dx, dy]) => c.x + dx === x && c.y + dy === y));
  function paintAt(x, y) {
    const [x0, y0, x1, y1] = box(x, y); let any = false;
    let cx0 = 1e9, cy0 = 1e9, cx1 = -1, cy1 = -1;
    for (let yy = y0; yy <= y1; yy++) for (let xx = x0; xx <= x1; xx++) {
      const q = T(xx, yy); if (!q || !sameLevel(yy, y)) continue;
      const uLevel = levelOf(yy) === 1, was = q.t + ',' + q.g + ',' + q.b + ',' + !!q.road + ',' + !!q.river + ',' + (q.ast || 0);
      if (tool === 'ground') {
        if (objOn(xx, yy) && ground === 11) continue;
        if (ground === 11) { q.t = 11; q.g = 11; q.road = false; q.b = 0; q.river = false; }
        else if (q.t === 4 || q.t === 5) { if (!(uLevel && q.g === 13)) q.g = ground; }
        else { q.t = ground; q.g = ground; delete q.ast; }
      } else if (tool === 'obst') {
        if (objOn(xx, yy) || q.blk || q.t === 11) continue;
        const o = OBST.find(r => r[0] === obst);
        if (uLevel && o[2] == null) continue;   // the Undervoid has no pools
        if (q.t !== 4 && q.t !== 5) q.g = q.t;
        if (o[2] == null) { q.t = 5; q.b = 0; } else { q.t = 4; q.b = uLevel && o[2] === 4 ? 1 : o[2]; if (uLevel && (q.b === 0 || q.b === 3)) q.g = 13; }
        q.road = false; q.river = false;
      } else if (tool === 'road') {
        if (!D.TERRAIN[q.t].pass || q.t === 11) continue;
        q.road = true;
      } else if (tool === 'asteroid') {
        if (q.t !== 11 || objOn(xx, yy)) continue;
        q.ast = 1 + Math.floor(Math.random() * 3);
      } else if (tool === 'erase') {
        const o = objOn(xx, yy); if (o) removeObject(o, false);
        const c = sceneryOn(xx, yy); if (c) removeScenery(c);
        if (q.river) cutRivers(xx, yy);
        if (q.t === 4 || q.t === 5) q.t = q.g != null && q.g !== 4 && q.g !== 13 ? q.g : uLevel ? 12 : 6;
        q.road = false; delete q.ast; q.river = false;
        any = true;   // erasing may also have removed objects or scenery
      }
      // repaint only where a tile really changed: dragging over painted ground costs nothing
      if (was !== q.t + ',' + q.g + ',' + q.b + ',' + !!q.road + ',' + !!q.river + ',' + (q.ast || 0)) { cx0 = Math.min(cx0, xx); cy0 = Math.min(cy0, yy); cx1 = Math.max(cx1, xx); cy1 = Math.max(cy1, yy); }
    }
    if (cx1 >= 0) touch(cx0, cy0, cx1, cy1);
    else if (any) touch(x0, y0, x1, y1);
  }
  // a fast drag skips tiles between two mouse events: paint every tile along the line so strokes have no gaps
  let last = null;
  function strokeTo(x, y) {
    if (last && last.x === x && last.y === y) return;
    if (!last || !sameLevel(last.y, y)) { paintAt(x, y); last = { x, y }; return; }
    let x0 = last.x, y0 = last.y; const dx = Math.abs(x - x0), dy = -Math.abs(y - y0), sx = x0 < x ? 1 : -1, sy = y0 < y ? 1 : -1; let err = dx + dy;
    while (x0 !== x || y0 !== y) { const e2 = 2 * err; if (e2 >= dy) { err += dy; x0 += sx; } if (e2 <= dx) { err += dx; y0 += sy; } paintAt(x0, y0); }
    last = { x, y };
  }
  // the screen is repainted at most once per frame, however many mouse events arrive
  let flushQueued = false;
  function queueFlush() { if (flushQueued) return; flushQueued = true; requestAnimationFrame(() => { flushQueued = false; flush(); }); }
  function flush() {
    if (!dirtyBox) return;
    const [x0, y0, x1, y1] = dirtyBox; dirtyBox = null;
    api.invalidateTiles(x0 - 3, y0 - 3, x1 + 3, y1 + 5, true, true); api.minimapTiles(x0, y0, x1, y1); api.drawMinimap();
  }

  // ---------- rivers: drawn as a line of tiles, kept as a polyline the river painter follows ----------
  function riverStep(x, y) {
    const q = T(x, y); if (!q) return;
    if (!river) { river = [[x, y]]; return; }
    let [px, py] = river[river.length - 1];
    if (!sameLevel(py, y)) return;
    // fill the gap with 4-connected steps so the river has no diagonal jumps
    while (px !== x || py !== y) {
      if (Math.abs(x - px) >= Math.abs(y - py)) px += Math.sign(x - px); else py += Math.sign(y - py);
      const k = river.findIndex(([a, b]) => a === px && b === py);
      if (k >= 0) river.length = k + 1; else river.push([px, py]);
    }
  }
  function riverEnd() {
    const pts = (river || []).filter(([x, y]) => { const q = T(x, y); return q && q.t !== 11 && !objOn(x, y); });
    river = null;
    if (pts.length < 2) return;
    for (const [x, y] of pts) { const q = T(x, y); q.river = true; q.road = false; if (q.t === 4 || q.t === 5) q.t = q.g != null && q.g !== 13 ? q.g : 6; }
    s().rivers.push({ pts });
    riverDirty(pts);
  }
  function riverDirty(pts) {
    const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
    api.invalidateTiles(Math.min(...xs) - 3, Math.min(...ys) - 3, Math.max(...xs) + 3, Math.max(...ys) + 3, true); ui.mmCache = null; api.drawMinimap();
  }
  // erasing a river tile splits the river there; pieces shorter than two tiles go
  function cutRivers(x, y) {
    const out = [];
    for (const r of s().rivers) {
      if (!r.pts.some(([a, b]) => a === x && b === y)) { out.push(r); continue; }
      let cur = [];
      for (const p of r.pts) { if (p[0] === x && p[1] === y) { if (cur.length >= 2) out.push({ pts: cur }); cur = []; } else cur.push(p); }
      if (cur.length >= 2) out.push({ pts: cur });
      for (const p of r.pts) { const q = T(p[0], p[1]); if (q) q.river = false; }
      riverDirty(r.pts);
    }
    s().rivers = out;
    for (const r of out) for (const [a, b] of r.pts) { const q = T(a, b); if (q) q.river = true; }
  }

  // ---------- scenery ----------
  function placeScenery(name, x, y) {
    const sc = SCENERY[name]; if (!sc) return;
    for (const [dx, dy] of sc.foot) { const q = T(x + dx, y + dy); if (!q || !sameLevel(y + dy, y) || !D.TERRAIN[q.t].pass || q.t === 11 || q.blk || q.road || objOn(x + dx, y + dy) || sceneryOn(x + dx, y + dy)) { toast('Not enough open ground for it here (roads stay clear).'); return; } }
    snap();
    for (const [dx, dy] of sc.foot) T(x + dx, y + dy).blk = true;
    s().scenery.push({ sprite: name, x, y });
    api.invalidateTiles(x - 3, y - 4, x + 4, y + 3); api.refreshOccupied();
  }
  function removeScenery(c) {
    for (const [dx, dy] of SCENERY[c.sprite].foot) { const q = T(c.x + dx, c.y + dy); if (q) q.blk = false; }
    s().scenery = s().scenery.filter(q => q !== c);
    api.invalidateTiles(c.x - 3, c.y - 4, c.x + 4, c.y + 3);
  }

  // ---------- objects ----------
  const nearVoid = (x, y) => [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]].some(([dx, dy]) => T(x + dx, y + dy)?.t === 11 && sameLevel(y + dy, y));
  const nearLand = (x, y) => [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]].some(([dx, dy]) => { const q = T(x + dx, y + dy); return q && sameLevel(y + dy, y) && D.TERRAIN[q.t].pass && q.t !== 11; });
  const VOID_OBJ = new Set(['vessel', 'rift', 'cargo', 'beacon']);
  function canPlace(o, x, y) {
    const q = T(x, y); if (!q) return 'Off the map.';
    const isVoid = VOID_OBJ.has(o.type) || (o.type === 'site' && D.SITES[o.kind]?.void);
    if (isVoid) { if (q.t !== 11 || q.ast) return 'Place it on open space (the Void).'; }
    else if (!D.TERRAIN[q.t].pass || q.blk || q.t === 11) return 'Place it on open ground.';
    if (o.type === 'dock' && !nearVoid(x, y)) return 'A Void Dock stands on the shore, next to open space.';
    if (o.type === 'vessel' && !nearLand(x, y)) return 'Moor the vessel at the shore, next to land.';
    if (objOn(x, y) || sceneryOn(x, y)) return 'Something already stands there.';
    for (const [dx, dy] of footOf(o)) {
      const f = T(x + dx, y + dy);
      if (!f || !sameLevel(y + dy, y) || !(isVoid ? f.t === 11 : D.TERRAIN[f.t].pass && f.t !== 11) || f.blk || objOn(x + dx, y + dy) || sceneryOn(x + dx, y + dy)) return 'Not enough room for it here.';
    }
    return null;
  }
  function placeObject(o, x, y) {
    const why = canPlace(o, x, y); if (why) { toast(why); return null; }
    snap();
    o.x = x; o.y = y;
    for (const [dx, dy] of footOf(o)) T(x + dx, y + dy).blk = true;
    Gm.addObj(o); Gm.rebuildIndex(); objectsChanged(x, y);
    return o;
  }
  function removeObject(o, withSnap = true) {
    if (withSnap) snap();
    for (const [dx, dy] of footOf(o)) { const f = T(o.x + dx, o.y + dy); if (f) f.blk = false; }
    Gm.removeObj(o); Gm.rebuildIndex(); objectsChanged(o.x, o.y);
  }
  function objectsChanged(x, y) { api.refreshOccupied(); api.invalidateTiles(x - 3, y - 4, x + 3, y + 3); ui.mmCache = null; api.drawMinimap(); }
  function newObject() {
    const M = makers();
    switch (tool) {
      case 'town': return townObj(0, 0, opt.owner < 0 ? null : opt.owner, opt.faction);
      case 'mine': return { type: 'mine', res: opt.res, owner: null };
      case 'pile': { const p = M.pile(); p.res = opt.res; p.amount = opt.res === 'auramite' ? 500 + 100 * Math.floor(Math.random() * 6) : D.RES_INFO[opt.res]?.rare ? 3 : 5; return p; }
      case 'chest': return { type: 'chest' };
      case 'relic': return M.relic(opt.rarity);
      case 'monster': { const m = M.monster(opt.level - 1); m.unit = opt.unit; if (opt.count > 0) m.count = opt.count; return m; }
      case 'site': return M.make(opt.site, opt.level - 1);
      case 'dock': return { type: 'dock' };
      case 'vessel': return { type: 'vessel' };
      case 'rift': return { type: 'rift' };
      case 'cargo': return { type: 'cargo', res: opt.res, amount: opt.res === 'auramite' ? 1000 : 6 };
      case 'beacon': return { type: 'beacon', visited: [] };
    }
    return null;
  }
  // gates come in twins: the first click places one end, the next places its partner (a Rift Gate's on the other level)
  // an end still waiting for its twin is found on the map itself, so it survives tool changes, undo and saving
  function lonely(kind) {
    const by = {}; for (const o of Object.values(s().objects)) if (o.type === 'site' && o.kind === kind) (by[o.pair] = by[o.pair] || []).push(o);
    const one = Object.values(by).find(g => g.length === 1); return one ? { kind, pair: one[0].pair, y: one[0].y } : null;
  }
  function placeGate(kind, x, y) {
    const pend = lonely(kind);
    if (!pend) {
      if (kind === 'undergate' && (s().levels || 1) < 2) { toast('Add the Undervoid first (Settings).'); return; }
      const pairs = Object.values(s().objects).filter(o => o.type === 'site' && o.kind === kind).map(o => o.pair || 0);
      const o = placeObject({ type: 'site', kind, visited: [], pair: Math.max(0, ...pairs) + 1 }, x, y);
      if (o) { toast(kind === 'undergate' ? 'Now place its twin on the other level.' : 'Now place its twin gate.'); panel(); }
      return;
    }
    if (kind === 'undergate' && sameLevel(pend.y, y)) { toast('A Rift Gate\'s twin goes on the other level: switch with U.'); return; }
    const o = placeObject({ type: 'site', kind, visited: [], pair: pend.pair }, x, y);
    if (o) { toast('The gates are linked.', 'good'); panel(); }
  }
  async function inspect(x, y) {
    const o = objOn(x, y), c = !o && sceneryOn(x, y);
    if (c) { const v = await modal({ title: 'Scenery', html: `<p>${esc(c.sprite.replace(/_/g, ' '))}</p>`, buttons: [{ label: 'Delete', value: 'del' }, { label: 'Close', value: null, cancel: true }] }); if (v === 'del') { snap(); removeScenery(c); } return; }
    if (!o) { if (s().grail && s().grail.x === x && s().grail.y === y) { snap(); s().grail = null; toast('Grail spot removed.'); } return; }
    const name = o.type === 'town' ? o.name : o.type === 'site' ? D.SITES[o.kind]?.name : o.type === 'monster' ? D.UNITS[o.unit]?.name : o.type === 'mine' ? `${D.RES_INFO[o.res]?.name} mine` : o.type === 'pile' ? D.RES_INFO[o.res]?.name : o.type === 'relic' ? D.ARTIFACTS[o.relic]?.name : o.type;
    let html = `<p><b>${esc(name || o.type)}</b> <small class="muted">at ${o.x}, ${o.y % LH()}${levelOf(o.y) ? ' (Undervoid)' : ''}${o.pair ? ` · twin pair ${o.pair}` : ''}</small></p><div class="ed-form">`;
    if (o.type === 'town') html += `<label>Name <input id="ei-name" value="${esc(o.name)}" maxlength="30"></label>${ownerSel('ei-owner', o.owner ?? -1)}${factionSel('ei-fac', o.faction)}`;
    if (o.type === 'mine' || o.type === 'dock') html += ownerSel('ei-owner', o.owner ?? -1, true);
    if (o.type === 'monster') html += `<label>Number <input id="ei-count" type="number" min="1" max="999" value="${o.count}"></label>`;
    if (o.type === 'pile' || o.type === 'cargo') html += `<label>Amount <input id="ei-amount" type="number" min="1" max="20000" value="${o.amount}"></label>`;
    if (o.type === 'site' && o.guard) html += `<label>Guards: ${esc(D.UNITS[o.guard.unit]?.name || o.guard.unit)} <input id="ei-gcount" type="number" min="1" max="999" value="${o.guard.count}"></label>`;
    html += '</div>';
    const v = await modal({ title: 'Edit object', cls: 'metal', html, buttons: [{ label: 'Apply', value: 'ok', primary: true }, { label: 'Delete', value: 'del' }, { label: 'Cancel', value: null, cancel: true }],
      onClose: (val, w) => {
        if (val !== 'ok') return val;
        snap();
        const g = id => w.querySelector('#' + id);
        if (o.type === 'town') { o.name = g('ei-name').value.trim() || o.name; const ow = +g('ei-owner').value; o.owner = ow < 0 ? null : ow; o.faction = g('ei-fac').value; }
        if (o.type === 'mine' || o.type === 'dock') { const ow = +g('ei-owner').value; o.owner = ow < 0 ? null : ow; }
        if (o.type === 'monster') o.count = Math.max(1, +g('ei-count').value || 1);
        if (o.type === 'pile' || o.type === 'cargo') o.amount = Math.max(1, +g('ei-amount').value || 1);
        if (o.type === 'site' && o.guard) o.guard.count = Math.max(1, +g('ei-gcount').value || 1);
        return 'ok';
      } });
    if (v === 'del') {
      // a gate takes its twin with it
      const twin = o.pair && Object.values(s().objects).find(q => q !== o && q.type === 'site' && q.kind === o.kind && q.pair === o.pair);
      removeObject(o); if (twin) removeObject(twin, false);
    }
    if (v) objectsChanged(o.x, o.y);
  }

  // ---------- the tool panel ----------
  const ownerSel = (id, cur, neutralName) => `<label>Owner <select id="${id}"><option value="-1" ${cur < 0 ? 'selected' : ''}>${neutralName ? 'Nobody' : 'Neutral'}</option>${D.PLAYER_COLORS.map((c, i) => `<option value="${i}" ${cur === i ? 'selected' : ''}>Player ${i + 1}</option>`).join('')}</select></label>`;
  const factionSel = (id, cur) => `<label>Faction <select id="${id}">${D.PLAYABLE_FACTIONS.map(f => `<option value="${f}" ${cur === f ? 'selected' : ''}>${esc(D.FACTIONS[f].name)}</option>`).join('')}</select></label>`;
  const resSel = () => `<label>Resource <select data-o="res">${D.RES.map(r => `<option value="${r}" ${opt.res === r ? 'selected' : ''}>${esc(D.RES_INFO[r].name)}</option>`).join('')}</select></label>`;
  const lvlSel = label => `<label>${label} <select data-o="level">${[1, 2, 3, 4].map(l => `<option value="${l}" ${opt.level === l ? 'selected' : ''}>${['Weak', 'Medium', 'Strong', 'Deadly'][l - 1]}</option>`).join('')}</select></label>`;
  function options() {
    switch (tool) {
      case 'town': return `${ownerSel('', opt.owner).replace('<select id="">', '<select data-o="owner">')}${factionSel('', opt.faction).replace('<select id="">', '<select data-o="faction">')}`;
      case 'mine': case 'pile': case 'cargo': return resSel();
      case 'relic': return `<label>Rarity <select data-o="rarity">${Object.entries(D.RARITY).map(([k, r]) => `<option value="${k}" ${opt.rarity === k ? 'selected' : ''}>${esc(r.name)}</option>`).join('')}</select></label>`;
      case 'monster': return `<label>Creature <select data-o="unit">${NEUTRAL_UNITS().map(u => `<option value="${u}" ${opt.unit === u ? 'selected' : ''}>${esc(D.UNITS[u].name)}</option>`).join('')}</select></label>${lvlSel('Strength')}<label>Number <input data-o="count" type="number" min="0" max="999" value="${opt.count}" title="0: decided by strength"></label>`;
      case 'site': return `<label>Structure <select data-o="site">${Object.keys(D.SITES).filter(k => !OLD_SITES.has(k)).sort((a, b) => D.SITES[a].name.localeCompare(D.SITES[b].name)).map(k => `<option value="${k}" ${opt.site === k ? 'selected' : ''}>${esc(D.SITES[k].name)}${D.SITES[k].void ? ' (Void)' : ''}</option>`).join('')}</select></label>${lvlSel('Guards')}`;
      case 'scenery': return `<label>Piece <select data-o="scenery">${Object.keys(SCENERY).map(k => `<option value="${k}" ${opt.scenery === k ? 'selected' : ''}>${esc(k.replace(/_/g, ' '))}</option>`).join('')}</select></label>`;
      case 'grail': return '<p class="muted">Click open ground to bury the Ashen Heart. Add Relic Obelisks (Structure) so players can find it.</p>';
      case 'inspect': return '<p class="muted">Click an object or scenery to change or delete it.</p>';
      case 'erase': return '<p class="muted">Removes obstacles, roads, rivers, asteroids, scenery and objects under the brush.</p>';
      case 'river': return '<p class="muted">Drag to draw a river along the tiles; erase a tile to cut it.</p>';
      case 'dock': return '<p class="muted">On the shore, next to open space: commanders buy vessels here.</p>';
      case 'vessel': return '<p class="muted">On open space beside the shore: a vessel anyone can board.</p>';
      case 'asteroid': return '<p class="muted">Paint rocks and wrecks that block open space.</p>';
      case 'undergate': return `<p class="muted">${lonely('undergate') ? 'Now place the twin on the other level (U switches).' : 'A passage between the surface and the Undervoid: place one end, then its twin on the other level.'}</p>`;
      case 'riftgate': return `<p class="muted">${lonely('riftgate') ? 'Now place the twin gate.' : 'Two linked gates on the same level: place one, then its twin.'}</p>`;
    }
    return '';
  }
  function panel() {
    let p = $('#ed-panel');
    if (!p) { p = document.createElement('div'); p.id = 'ed-panel'; p.className = 'info-box'; $('#side').appendChild(p); }
    const btn = (k, v, label, on, extra = '') => `<button class="btn sm ${on ? 'on' : ''}" data-${k}="${v}" ${extra}>${label}</button>`;
    const grounds = under() ? GROUNDS_UNDER : GROUNDS_TOP;
    const lv = (s().levels || 1) > 1 ? (under() ? ' · Undervoid' : ' · Surface') : '';
    p.innerHTML = `<h3 class="ed-title">Map Editor <small>${esc(mapName)}${lv}</small></h3>
      <div class="ed-grid four">${btn('file', 'undo', '↶ Undo', false, `title="Undo (Ctrl+Z)" ${undo.length ? '' : 'disabled'}`)}${btn('file', 'redo', '↷ Redo', false, `title="Redo (Ctrl+Y)" ${redo.length ? '' : 'disabled'}`)}${btn('file', 'settings', 'Settings', false, 'title="Map settings: victory, defeat, teams, bonuses, Undervoid"')}${btn('file', 'level', under() ? 'Surface' : 'Undervoid', false, (s().levels || 1) > 1 ? 'title="Switch level (U)"' : 'disabled title="Add the Undervoid in Settings"')}</div>
      <h4>Ground</h4><div class="ed-grid">${grounds.map(([t, n]) => btn('ground', t, `<i class="ed-sw" style="background:${D.TERRAIN[t].base}"></i>${n}`, tool === 'ground' && ground === t)).join('')}</div>
      <h4>Obstacles and lines</h4><div class="ed-grid">${OBST.filter(o => !(under() && o[2] == null)).map(([k, n]) => btn('obst', k, n, tool === 'obst' && obst === k)).join('')}${LINE_TOOLS.map(([k, n]) => btn('tool', k, n, tool === k)).join('')}</div>
      <h4>Brush</h4><div class="ed-grid four">${[1, 2, 3, 5].map(b => btn('brush', b, `${b}×${b}`, brush === b)).join('')}</div>
      <h4>Objects</h4><div class="ed-grid">${OBJ_TOOLS.map(([k, n]) => btn('tool', k, n, tool === k)).join('')}</div>
      <h4>Void and gates</h4><div class="ed-grid">${VOID_TOOLS.map(([k, n]) => btn('tool', k, n, tool === k)).join('')}${GATE_TOOLS.map(([k, n]) => btn('tool', k, n, tool === k)).join('')}</div>
      <div class="ed-opts">${options()}</div>
      <div class="ed-grid file">${btn('file', 'save', 'Save')}${btn('file', 'saveas', 'Save as')}${btn('file', 'open', 'Open')}${btn('file', 'new', 'New')}${btn('file', 'export', 'Export')}${btn('file', 'import', 'Import')}</div>
      <div class="ed-grid two">${btn('file', 'play', 'Play this map', false, 'class="btn primary"')}${btn('file', 'exit', 'Exit editor')}</div>
      <p class="ed-hover muted" id="ed-hover">&nbsp;</p>`;
    p.querySelectorAll('[data-ground]').forEach(b => b.onclick = () => { tool = 'ground'; ground = +b.dataset.ground; panel(); });
    p.querySelectorAll('[data-obst]').forEach(b => b.onclick = () => { tool = 'obst'; obst = b.dataset.obst; panel(); });
    p.querySelectorAll('[data-brush]').forEach(b => b.onclick = () => { brush = +b.dataset.brush; panel(); });
    p.querySelectorAll('[data-tool]').forEach(b => b.onclick = () => { tool = b.dataset.tool; panel(); });
    p.querySelectorAll('[data-o]').forEach(el => el.onchange = () => { const k = el.dataset.o; opt[k] = ['owner', 'level', 'count'].includes(k) ? +el.value : el.value; });
    p.querySelectorAll('[data-file]').forEach(b => b.onclick = () => file(b.dataset.file));
  }
  function switchLevel() {
    if ((s().levels || 1) < 2) return;
    api.setLevel(under() ? 0 : 1);
    if (tool === 'ground' && !(under() ? GROUNDS_UNDER : GROUNDS_TOP).some(([t]) => t === ground)) ground = under() ? 12 : 6;
    panel();
  }
  async function file(k) {
    if (k === 'undo') doUndo();
    if (k === 'redo') doRedo();
    if (k === 'level') switchLevel();
    if (k === 'settings') {
      const v = await modal({ title: 'Map settings', cls: 'metal', html: `<p class="muted">${esc(conditionText(settings))}</p>`,
        buttons: [{ label: 'Victory, defeat, teams and bonuses', value: 'cond', primary: true }, { label: (s().levels || 1) > 1 ? 'Remove the Undervoid' : 'Add the Undervoid', value: 'under' }, { label: 'Close', value: null, cancel: true }] });
      if (v === 'cond') editSettings();
      if (v === 'under') { if ((s().levels || 1) > 1) removeUndervoid(); else { snap(); addUndervoid(); } }
    }
    if (k === 'save') saveMap();
    if (k === 'saveas') saveAs();
    if (k === 'open') loadMap();
    if (k === 'new') newMap();
    if (k === 'export') exportMap();
    if (k === 'import') importMap();
    if (k === 'play') { saveMap(); playMap(toMap()); }
    if (k === 'exit') {
      const v = await modal({ title: 'Leave the editor?', html: '<p>Unsaved changes are lost.</p>', buttons: [{ label: 'Save and leave', value: 'save', primary: true }, { label: 'Leave', value: 'leave' }, { label: 'Stay', value: null, cancel: true }] });
      if (v === 'save') saveMap();
      if (v) close();
    }
  }

  // ---------- hooks used by main.js while the editor is open ----------
  api.editorHooks = {
    // a left press: brushes and rivers paint while dragged, object tools act once
    down(x, y) {
      if (tool === 'river') { strokeSnap = snapshot(); painting = true; river = null; riverStep(x, y); return true; }
      if (BRUSH_TOOLS.has(tool)) { strokeSnap = snapshot(); painting = true; last = null; strokeTo(x, y); flush(); return true; }
      if (tool === 'inspect') { inspect(x, y); return true; }
      if (tool === 'scenery') { placeScenery(opt.scenery, x, y); return true; }
      if (tool === 'undergate' || tool === 'riftgate') { placeGate(tool, x, y); return true; }
      if (tool === 'grail') {
        const q = T(x, y); if (!q || !D.TERRAIN[q.t].pass || q.blk || objOn(x, y) || q.t === 11 || levelOf(y)) { toast('Bury it on open ground on the surface.'); return true; }
        snap(); s().grail = { x, y, ox: Math.round(Math.random() * 16 - 8), oy: Math.round(Math.random() * 10 - 5) }; toast(`The Ashen Heart is buried at ${x}, ${y}.`, 'good'); return true;
      }
      const o = newObject(); if (o) placeObject(o, x, y);
      return true;
    },
    move(x, y) { if (!painting) return; if (tool === 'river') riverStep(x, y); else { strokeTo(x, y); queueFlush(); } },
    up() {
      if (!painting) return;
      painting = false;
      if (tool === 'river') riverEnd(); else { last = null; flush(); }
      // one undo step per stroke, only when it changed something
      if (strokeSnap && strokeSnap !== snapshot()) { undo.push(strokeSnap); if (undo.length > 40) undo.shift(); redo = []; panel(); }
      strokeSnap = null;
    },
    painting: () => painting,
    levelChanged() { if (tool === 'ground' && !(under() ? GROUNDS_UNDER : GROUNDS_TOP).some(([t]) => t === ground)) ground = under() ? 12 : 6; panel(); },
    hover(t) {
      const el = $('#ed-hover'); if (!el) return; if (!t) { el.innerHTML = '&nbsp;'; return; }
      const q = T(t.x, t.y); if (!q) return;
      el.textContent = `${t.x}, ${t.y % LH()}${levelOf(t.y) ? ' (Undervoid)' : ''} · ${D.TERRAIN[q.t === 4 || q.t === 5 ? q.g ?? 6 : q.t]?.name || ''}${q.t === 4 ? ' · obstacle' : q.t === 5 ? ' · pool' : ''}${q.road ? ' · road' : ''}${q.river ? ' · river' : ''}${q.ast ? ' · asteroid' : ''}`;
    },
    // brush outline, the river being drawn, the buried Grail and gate twins
    overlay(g, TS) {
      const st = s();
      if (st.grail) { const X = st.grail.x * TS + TS / 2, Y = st.grail.y * TS + TS / 2; g.strokeStyle = '#e8c050'; g.lineWidth = 3; g.beginPath(); g.moveTo(X - 9, Y - 9); g.lineTo(X + 9, Y + 9); g.moveTo(X + 9, Y - 9); g.lineTo(X - 9, Y + 9); g.stroke(); }
      for (const o of Object.values(st.objects)) if (o.pair && o.type === 'site') { g.fillStyle = 'rgba(0,0,0,.65)'; g.fillRect(o.x * TS + TS * 0.25, o.y * TS - TS * 0.2, TS * 0.5, TS * 0.36); g.fillStyle = '#f0cf72'; g.font = `bold ${Math.round(TS * 0.28)}px sans-serif`; g.textAlign = 'center'; g.fillText(String(o.pair), o.x * TS + TS / 2, o.y * TS + TS * 0.07); }
      if (river && river.length) { g.strokeStyle = 'rgba(90,160,230,0.9)'; g.lineWidth = TS * 0.3; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); river.forEach(([x, y], i) => (i ? g.lineTo : g.moveTo).call(g, x * TS + TS / 2, y * TS + TS / 2)); g.stroke(); }
      if (!ui.hover) return;
      const [x0, y0, x1, y1] = BRUSH_TOOLS.has(tool) && tool !== 'river' ? box(ui.hover.x, ui.hover.y) : [ui.hover.x, ui.hover.y, ui.hover.x, ui.hover.y];
      g.strokeStyle = tool === 'erase' ? 'rgba(230,90,70,0.9)' : 'rgba(240,207,114,0.9)'; g.lineWidth = 2;
      g.strokeRect(x0 * TS + 1, y0 * TS + 1, (x1 - x0 + 1) * TS - 2, (y1 - y0 + 1) * TS - 2);
    },
    key(k, e) {
      if ((e?.ctrlKey || e?.metaKey) && k === 'z') { e.preventDefault(); if (e.shiftKey) doRedo(); else doUndo(); return; }
      if ((e?.ctrlKey || e?.metaKey) && k === 'y') { e.preventDefault(); doRedo(); return; }
      const n = { 1: 1, 2: 2, 3: 3, 5: 5 }[k]; if (n) { brush = n; panel(); }
      if (k === 'r') { tool = 'road'; panel(); }
      if (k === 'v') { tool = 'river'; panel(); }
      if (k === 'x') { tool = 'erase'; panel(); }
      if (k === 'i') { tool = 'inspect'; panel(); }
      if (k === 'u') switchLevel();
    },
  };
  return { start, playSaved, hasSaved: () => Object.keys(store()).length > 0 };
}
