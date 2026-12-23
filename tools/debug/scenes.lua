-- Scene table of warp.lua. Fields:
--   stage   stage the digest starts on (default 1; this disc plays 1-9)
--   code    event script bytes played instead of the chapter's story (docs/re/scripts.md); default: none, so the
--           stage's battle starts at once
--   expect  { TALK entry [, entry point] } that must be running for the scene to count as reached
--   ok      own check, ok(G, frame); without expect and ok: the stage's battle has begun
--   shows   text that must be drawn after the last key: "exe:<address>", or "@<address>" of the code that draws it
--   setup   setup(G) at the warp; start(G) once, at the battle's turn 1; frame(G, n) every frame after the warp
--   quiet   the stage's own turn events are left out; turn: script bytes for its first turn instead
--   keys    "<frames to wait> <button>[*<frames held>];..." pressed after the warp
--   unit    number of the unit of ours the cursor starts on (default 0); no_after: no story after the battle
--   hold    frames from being reached to the end of a run that proves the scene (default 60)
--   title / menu / newgame  stop at the title screen / title menu / new-game menu
--   opening: play the opening movie; native: change no script; line: line of the new-game menu to take (default 2, digest)
local S = {}

-- Event script assembler: op(code, arg, ...): a number is a byte, { n } a 16-bit word, { n, var = true }
-- the variable n, a string text (last argument).
local function op(code, ...)
  local args, out = { ... }, {}
  local n = #args
  local width = math.ceil(n / 8)
  local kinds, vars, body = 0, 0, {}
  for i, a in ipairs(args) do
    if type(a) == "table" and a.var then vars = vars + 2 ^ (width * 8 - i) end
    if type(a) == "number" then
      kinds = kinds + 2 ^ (width * 8 - i)
      body[#body + 1] = a
    elseif type(a) == "table" then
      body[#body + 1] = a[1] % 256
      body[#body + 1] = math.floor(a[1] / 256)
    else
      for c in a:gmatch(".") do body[#body + 1] = c:byte() end
      body[#body + 1] = 0
    end
  end
  local len = 4 + 2 * width + #body
  out = { code, n, len % 256, math.floor(len / 256) }
  for _, bits in ipairs({ vars, kinds }) do
    for i = width - 1, 0, -1 do out[#out + 1] = math.floor(bits / 256 ^ i) % 256 end
  end
  for _, b in ipairs(body) do out[#out + 1] = b end
  return out
end
-- Joins instructions and ends in an endless wait, so a finished scene can't run on into the next one.
local function code(...)
  local out = {}
  for _, ins in ipairs({ ... }) do for _, b in ipairs(ins) do out[#out + 1] = b end end
  local loop = 0x1000 + #out
  for _, ins in ipairs({ op(0x43, 60), op(0x02, { loop }) }) do for _, b in ipairs(ins) do out[#out + 1] = b end end
  return out
end
S.op, S.code = op, code
local SCRIPT_PTR, SCRIPT_NO = 0x8006CE08, 0x8006CCF4

for n = 1, 9 do
  S["stage" .. n] = { stage = n, hold = 130 }  -- the chapter card
  S["talk" .. n] = { stage = n, shows = "@02BA3C", hold = 150 }  -- the first line of the battle: a speaker name is drawn
  S["battle" .. n] = { stage = n, quiet = true, hold = 330 }
end
S.talk6.frame = function(G)  -- nobody speaks before turn 3: turn 1 jumps to its event
  -- Entry point 210 starts with "if turn 2 ... jump A", "if turn 3 jump B": A = B. By entry point, as builds move offsets.
  local base = G.u32(SCRIPT_PTR)
  local at = base + G.u16(base + 8 + 210 * 2)
  if G.u16(SCRIPT_NO) == 6 and G.u8(at) == 0x17 and G.u8(at + 10) == 0x14 then G.w16(at + 8, G.u16(at + 18)) end
end

-- Battle with enemies beside the unit under the cursor (stage 4: Baisch at 35,21), full burning and synchro, 1 EXP short.
local function boost(G)
  for _, u in ipairs(G.units(0)) do
    G.w16(u + 0x24, 2000); G.w16(u + 0x26, 100); G.w16(u + 0x28, 99)
  end
end
local function weak(G)
  boost(G)
  for _, u in ipairs(G.units(1)) do G.w16(u + 0x22, 1) end
end
local function place(n, x, y) return op(0x27, 1, n, x, y, 0x44, 4, 0, 0, 2, 0, 0, 0, 0, 0) end
local near = {}
for _, ins in ipairs({ place(0x0B, 0x34, 0x21), place(0x0C, 0x35, 0x20) }) do
  for _, b in ipairs(ins) do near[#near + 1] = b end
end
near[#near + 1] = 0
local function won(G) G.set_flag(0x30B, true) end
S.fight9 = { stage = 9, quiet = true, start = boost }
S.fight = { stage = 4, quiet = true, turn = near, start = boost, unit = 3 }
S.kill = { stage = 4, quiet = true, turn = near, start = weak, unit = 3 }
S.win = { stage = 4, quiet = true, start = won, no_after = true }
S.lose = { stage = 4, quiet = true, start = function(G) G.set_flag(0x30A, true) end }
S.equip = { code = code(op(0x36, 0x0B, 1, 2, 3, 4)), shows = "exe:014514" }

-- Menus. A scene on top of another one: its fields plus the keys that go on from there and the string that proves it.
local function on(base, keys, shows, more)
  local s = {}
  for k, v in pairs(base) do s[k] = v end
  s.hold = nil
  s.keys = (base.keys and base.keys .. ";" or "") .. keys
  s.shows, s.ok, s.expect = shows, nil, nil
  for k, v in pairs(more or {}) do s[k] = v end
  return s
end
-- The event list shows what the saves on the card have reached (8008190B): read 27, the last one, instead.
local function seen_all(G) if G.u32(0x80033A90) == 0x924516C3 then G.w32(0x80033A90, 0x2405001B) end end
local function after(frames)  -- no string to go by: this long after the last key
  return { ok = function(G, n, pressed) return pressed and n > pressed + frames end }
end

S.title = { title = true, ok = function(G, n) return n > 1700 end }  -- the logo has slid in and "push start" is lit
S.menu = { menu = true, shows = "exe:0130FC" }
S.load = on(S.menu, "1200 circle", "exe:012B6C")
S.options = on(S.menu, "1200 down;60 circle", "exe:0130D4", { frame = seen_all })
S.events = on(S.options, "400 circle", "exe:013194")
for n = 2, 8 do S["events" .. n] = on(S["events" .. (n > 2 and n - 1 or "")], "100 right", "exe:013150") end
S.events_disc = on(S.events, "200 circle", "@023A24", { hold = 120 })  -- first line, an event of disc 1: the narrower disc prompt
S.songs = on(S.options, "400 down;60 circle", "exe:01317C")
S.songs2 = on(S.songs, "100 right", "exe:013150")
S.songs3 = on(S.songs2, "100 right", "exe:013150")
S.intros = on(S.options, "400 down;40 down;60 circle", "exe:013160")
S.intros2 = on(S.intros, "100 right", "exe:013150")
S.intros3 = on(S.intros2, "100 right", "exe:013150")
S.intro_native = on(S.intros, "200 circle", nil, { ok = function(G)  -- the first one, as a player opens it
  local _, no = G.position()
  return no == 46
end, hold = 300 })
-- New-game menu: its three lines with their help text; the import of a prequel save without one on the card; the prompt
-- for disc 1, which the first line leads to on this disc.
S.newgame = { newgame = true, shows = "exe:012F6C" }
S.newgame_import = on(S.newgame, "1300 down", "exe:012FD4")
S.newgame_digest = on(S.newgame_import, "60 down", "exe:013048")
S.import = { native = true, line = 1, shows = "exe:012A2C", hold = 200 }
S.disc_prompt = { native = true, line = 0, shows = "@023A24", hold = 120 }

S.equip_note = on(S.equip, "600 up;60 up", "exe:01452C")
S.equip_prompt = on(S.equip, "400 circle", "exe:014558")
S.unit_menu = on(S.battle4, "600 circle", "exe:014364")
S.unit_move = on(S.unit_menu, "100 circle", nil, after(30))
S.weapons = on(S.unit_menu, "60 down;60 circle", "exe:014230")
S.status = on(S.unit_menu, "60 down;40 down;60 circle", "exe:01433C")
S.status_weapons = on(S.status, "100 right", "exe:014230")
S.status_pilot = on(S.status, "100 left", "exe:0142C4")
S.wait_prompt = on(S.unit_menu, "60 down;40 down;40 down;60 circle", "exe:013DAC")
S.unit_list = on(S.battle4, "600 triangle", "exe:014380")
S.system = on(S.battle4, "600 cross", "exe:014034")
S.save = on(S.system, "60 down;40 down;60 circle", "exe:012B6C")
S.saved = on(S.save, "400 circle*20", "exe:012758")  -- held: the screen misses short presses while it checks the card
S.config = on(S.system, "60 down;40 down;40 down;60 circle", "exe:013FE8")
S.config_sound = on(S.config, "60 circle", "exe:013EC8")
S.config_voice = on(S.config, "60 down;60 circle", "exe:013E98")
S.config_grid = on(S.config, "60 down;40 down;60 circle", "exe:013E6C")
S.config_window = on(S.config, "60 down;40 down;40 down;60 circle", "exe:013E3C")
S.config_level = on(S.config, "60 up;40 up;60 circle", "exe:013E18")
S.config_quit = on(S.config, "60 up;60 circle", "exe:013DEC")
S.ai_attack = on(S.system, "60 up;60 up;60 circle", "exe:014078")
S.map = on(S.battle4, "600 start", nil, after(60))
S.enemy_turn = on(S.fight, "600 cross;60 up;60 circle", "exe:01491C", { hold = 40 })  -- an attack on several units
S.enemy_hit = on(S.enemy_turn, "", "exe:0145D8", { hold = 20 })
S.turn_over = on(S.fight, "", "exe:013D74", { hold = 40, frame = function(G)  -- turn 1000 is the last
  if G.u16(SCRIPT_NO) == 4 then G.w16(G.var(0x83), 1000) end
end })
S.end_turn = on(S.battle4, "", "exe:0140B8", { frame = function(G)  -- every unit has acted
  for _, u in ipairs(G.units(0)) do G.w8(u + 0x2A, bit.bor(G.u8(u + 0x2A), 2)) end
end })
local function goal_drawn(no)  -- the stage's script wrote text after the last key
  return { ok = function(G, _, pressed)
    for id, at in pairs(G.drawn) do
      if pressed and at >= pressed and id:sub(1, 4) == string.format("%03d:", no) then return true end
    end
    return false
  end }
end
S.objectives = on(S.battle4, "600 cross;60 down;60 circle", nil, goal_drawn(4))
for n = 1, 9 do  -- the same window for every stage, without its battle
  S["goal" .. n] = { code = code(op(0x44, 0), op(0x3A, 100, 1), op(0x0E, { 0x85, var = true }, n),
                     op(0x0E, { 0x83, var = true }, 1), op(0x05, n, 0xFA)), ok = goal_drawn(n).ok }
end
S.goal7_child = { code = S.goal7.code, ok = S.goal7.ok, frame = function(G) G.set_flag(398, true) end }  -- after the rescue (007:2a2a)
S.goal9 = on(S.battle9, "600 cross;60 down;60 circle", nil, goal_drawn(9))  -- pans over the map first: needs the battle

-- Attacks of stage 4's Baisch on the enemy to the left: weapon list row, then the pointer.
local AIM = "60 left*12;20 down*6"
S.forecast = on(S.fight, "600 circle;60 down;60 circle;60 circle;" .. AIM, "exe:0148D4")
S.attack = on(S.forecast, "60 circle;120 circle", "exe:0146B4")
-- A string in a box that is on screen anyway ("swap" of warp.lua): what decides whether the game shows it is rare.
S.quote = on(S.forecast, "60 circle;120 circle", "exe:0104E4", { swap = { 0x800146B4, 0x800104E4 } })
S.weapon_note = on(S.unit_menu, "60 down;60 circle", "exe:0103A4", { swap = { 0x800141EC, 0x800103A4 } })
S.weapon_cost = on(S.equip, "", "exe:06CB1C", { swap = { 0x8006CB28, 0x8006CB1C } })
S.exp = on(S.forecast, "60 circle;120 circle", "exe:0145B0")
S.level_up = on(S.forecast, "60 circle;120 circle", "exe:0145BC")
S.destroy = on(S.kill, "600 circle;60 down;60 circle;60 circle;" .. AIM .. ";60 circle;120 circle", "exe:0145BC")
S.forecast_mind = on(S.fight, "600 circle;60 down;60 circle;60 down;60 circle;" .. AIM, "exe:0148BC")
S.attack_mind = on(S.forecast_mind, "60 circle;120 circle", "exe:014694")
S.repair = on(S.fight, "600 circle;60 down;60 circle;60 down;40 down;40 down;60 circle", "exe:0148E8")
S.repaired = on(S.repair, "60 circle;120 circle", "exe:0145BC")
-- Pop-ups over a unit. Op 51 gives one an item's effect; the first unit stands far from the edge of the map.
for kind, shows in pairs({ ammo = { 1, "exe:014160" }, hp = { 2, "exe:01416C" }, synchro = { 3, "exe:01417C" },
                           burning = { 4, "exe:014188" } }) do
  S["item_" .. kind] = { stage = 4, quiet = true, hold = 40, shows = shows[2],
                         turn = op(0x51, 0, 1, shows[1]) }
  S["item_" .. kind].turn[#S["item_" .. kind].turn + 1] = 0
end
S.item_hp.frame = function(G)  -- only a damaged unit is repaired
  if G.u16(G.var(0x83)) == 1 then for _, u in ipairs(G.units(0)) do G.w16(u + 0x22, 1) end end
end
-- One of ours is shot down with Full Repair (weapon 7) in its first slot. (No scene has the fifth item, a P module: exe:06CAF0
-- shows when a unit has moved beside one, 80037D5C, in a window of the same width.)
S.item_revive = on(S.enemy_turn, "", "exe:0145E4", { hold = 40, start = function(G)
  boost(G)
  for _, u in ipairs(G.units(0)) do
    G.w16(u + 0x22, 1); G.w8(G.u32(u) + 0x18, 7); G.w8(u + 0x1C, 1)
  end
end })
-- The screen before a transformed hero's special attack or healing: no hero here, so the test is skipped, a chant given.
S.chant = on(S.forecast, "60 circle;120 circle", "exe:014850", { hold = 150, frame = function(G)
  if G.u32(0x8003F9C8) == 0x10400039 then G.w32(0x8003F9C8, 0) end           -- beqz: this attack is a special one
  if G.u32(0x80042C24) == 0x1040005B then G.w32(0x80042C24, 0) end           -- beqz: this attack has a chant
  if G.u32(0x80042C50) == 0x02508021 then G.w32(0x80042C50, 0x24100002) end  -- number of the chant and its picture
end })
local ROW5 = "600 circle;60 down;60 circle;60 down;40 down;40 down;40 down"
S.burning = on(S.fight, ROW5 .. ";40 down", nil, after(30))
S.burnt = on(S.burning, "60 circle;120 circle", nil, after(120))
S.synchro = on(S.fight, ROW5, nil, { start = function(G)
  for _, u in ipairs(G.units(0)) do G.w16(u + 0x24, 500); G.w16(u + 0x26, 100) end
end, ok = after(30).ok })
S.synchroed = on(S.synchro, "60 circle;120 circle", nil, after(120))

-- Stage 9: the seventh mecha pilots, all of them with a change to come.
S.list9 = on(S.fight9, "600 triangle", "exe:014380")
S.gainer_menu = on(S.list9, "100 circle;200 circle;60 down;60 circle", nil, after(30))
S.gainer = on(S.gainer_menu, "60 down;40 down;40 down;40 down", "exe:014424")
S.gainer_change = on(S.gainer, "60 circle;120 circle", nil, after(400))

S.opening = { title = true, opening = true, hold = 1, ok = function(G, n) return n > 1700 and not G.drawn["exe:01312C"] end }
S.save_clear = on(S.win, "1500 circle", "exe:012B6C")
S.saved_clear = on(S.save_clear, "500 circle*20", "exe:012758", { hold = 120 })
S.saved_list = on(S.saved_clear, "700 circle*20", "exe:012B3C", { hold = 60 })  -- the list again, now with a save in it
S.retry = on(S.lose, "", "exe:013CD0")
S.record = on(S.win, "", "exe:013D1C")
-- The end of the digest: stage 9 won, "Record the game so far?" (no), then the prompt for Hishou-hen's disc 1.
S.win9 = { stage = 9, quiet = true, start = won, no_after = true }
S.record9 = on(S.win9, "", "exe:013D1C")
S.swap_prompt = on(S.win9, "1500 down;60 circle", "@023A24", { hold = 120 })

-- Story scenes: the entry points of TALK 30-33 with text, named as in the listing of tools/tak.py (s30_1e). The other
-- entry points only call a voiced scene of the digest (below). s31_78, 96 and be begin with one: start skips it.
local function skip_digest(G, n)
  local _, no = G.position()
  if no == 43 and n % 40 == 0 then L.press("start", 6) end
end
for no, entries in pairs({ [30] = "1e 3c 50 5a", [31] = "78 82 96 a0 a1 be bf c1", [32] = "d3 f0", [33] = "0a" }) do
  for e in entries:gmatch("%x+") do
    local n = tonumber(e, 16)
    S[string.format("s%d_%s", no, e)] = { hold = 200, code = code(op(0x05, no, n)), expect = { no, n }, frame = skip_digest }
  end
end

-- The digest's voiced scenes (TALK 43) and the character introductions (TALK 46), docs/re/voices.md. Reached once their
-- picture stands and the frame counter that times them runs; NOSTOP=1 plays one to its end.
local function voiced(no, n, frames)
  local last, reset = 0, false  -- the counter runs before the scene too: wait until the scene has set it to 0
  return { hold = 60, code = code(op(0x05, no, n)), ok = function(G)
    local _, running = G.position()
    local at = G.u32(0x800818A8)
    reset = running == no and (reset or at < last)
    last = at
    return reset and at >= frames
  end }
end
for n = 0x01, 0x1D do
  if n ~= 3 and n ~= 4 then S[string.format("digest_%02x", n)] = voiced(43, n, 120) end
end
for n = 0x01, 0x1A do S[string.format("intro_%02x", n)] = voiced(46, n, 240) end

-- Movies: the script stands right behind the play instruction (7 bytes) while one runs. 36 is the opening; 33 and 34 are
-- only in a developers' script.
for _, n in ipairs({ 33, 34, 36 }) do
  S["mov" .. n] = { hold = 300, code = code(op(0x2B, n)), ok = function(G)
    local _, no, pc = G.position()
    return no == 111 and pc == 0x1007
  end }
end

-- Pictures of the graphics survey (docs/re/graphics.md) that this disc's own scenes don't show: the prequel's title, chapter cards
-- 10-18, the unused cards, Mission Preparation, the upgrade screen. The title's two logos too: there they stand on a picture. The game's own background instruction puts each on the screen.
-- Its number is archive * 100 + entry, both WALL<archive> and the entry counted as in graphics.md, plus 1.
for _, p in ipairs({ { 1, 89 }, { 1, 94, 95 }, { 2, 9, 28 }, { 3, 59 } }) do
  for entry = p[2], p[3] or p[2] do
    S[string.format("wall%d_%d", p[1], entry)] = { hold = 200, ok = after(60).ok,
      code = code(op(0x44, 0), op(0x54), op(0x31), op(0x52), op(0x3A, 0, 0),
                  op(0x38, 0, 0, 0, { p[1] * 100 + entry + 1 }), op(0x3A, 0, 0), op(0x3A, 100, 20)) }  -- as TALK 30 begins a scene
  end
end

-- The upgrade screen with its text: TALK 110, an entry point for each pilot (part two plays it, from TALK 61-68).
for n = 0x0B, 0x15 do
  S[string.format("upgrade_%02x", n)] = { hold = 200, code = code(op(0x3A, 100, 1), op(0x05, 110, n)), expect = { 110 } }
end

-- Adventure mode: flag 30D on, variable 10F = the chapter's script (54-59), entry point 1; as TALK 111 does it.
local V10F = { 0x10F, var = true }
local function adventure(chapter, entry)
  return op(0x07, { 0x30D }), op(0x0E, V10F, 50 + chapter), op(0x04, V10F, entry)
end
for n = 4, 9 do S["adv" .. n] = { stage = n, hold = 600, code = code(adventure(n, 1)), expect = { 50 + n, 1 } } end
S.adv9_f0 = { stage = 9, hold = 200, code = code(adventure(9, 0xF0)), expect = { 59, 0xF0 } }
-- The rooms, from the developers' room menu (TALK 120, entry point 6E): TALK 111 loads the graphics, 101-109 the room.
for i, r in ipairs({ { 0xC8, 0xC9 }, { 0xC8, 0xC9 }, { 0xC8, 0xC9 }, { 0xC8, 0xC9 }, { 0xC8, 0xC9 }, { 0xC8, 0xCA },
                     { 0xD2, 0xC9 }, { 0xD2, 0xC9 }, { 0xD2, 0xC9 } }) do
  local seen = false  -- the room's script draws it and goes back to the chapter's
  S["room" .. i] = { stage = i > 6 and 8 or 4, hold = 200, ok = function(G)
    local _, no = G.position()
    seen = seen or no == 100 + i
    return seen
  end, code = code(op(0x07, { 0x30D }), op(0x0E, V10F, 54),
                     op(0x05, 0x6F, r[1]), op(0x06, 100 + i, r[2])) }
end

if VIEW then S.view = dofile(ROOT .. "tools/debug/view.lua") end  -- one block of the string viewer (view.py)

return S
