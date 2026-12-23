-- Beside warp.lua (tools/debug/speechtour.py starts both, with NOSTOP=1): a shot of every subtitle of a voiced scene.
--   --var SPEECH_ON=0x80096F48  the engine's variable speech_on: the subtitle on the screen, 0 = none
-- Logs "SUB <frame> <tick> <first tick> <offset in the script>" when one appears and "GONE <frame> <tick>" when it goes; the
-- shot sub_<first tick>_<offset>.png is taken SHOT_AFTER frames later. Ends 60 frames after the scene's script has ended.
local mem = PCSX.getMemPtr()
local function u8(a) return mem[bit.band(a, 0x1FFFFF)] end
local function u16(a) return u8(a) + u8(a + 1) * 256 end
local function u32(a) return u16(a) + u16(a + 2) * 65536 end
local TICKS, CONTEXT, NUMBERS, RUNNING, SHOT_AFTER = 0x800818A8, 0x8006C9D4, 0x8006CCF4, 0x80081902, 30  -- a new picture that comes with it takes up to 25
local last, due, name, seen, over = 0, nil, nil, false, nil
local idle = 0  -- frame of the last change: an introduction waits for a button at its end, long after its last subtitle

local function voiced()
  local ctx = u32(CONTEXT)
  if ctx < 0x80010000 or ctx >= 0x80200000 or u8(RUNNING) == 0 then return false end
  local n = u16(NUMBERS + u8(ctx + 8) * 2)
  return n == 43 or n == 46
end

L.on_frame(function(n)
  if voiced() then seen, over = true, nil elseif seen and not over then over = n end
  if over and n > over + 60 then L.log("OVER " .. n); L.stop(); return end
  if not seen then return end
  local on = u32(SPEECH_ON)
  if on ~= last then
    if on ~= 0 then
      local base = u32(u32(CONTEXT))
      name = string.format("sub_%05d_%04x.png", u16(on), on - base)
      L.log(string.format("SUB %d %d %d %04x", n, u32(TICKS), u16(on), on - base))
      due = n + SHOT_AFTER
    else
      L.log(string.format("GONE %d %d", n, u32(TICKS)))
    end
    last, idle = on, n
  end
  if on == 0 and u16(NUMBERS + 2) == 46 and n - idle >= 600 then L.press("circle", 6); idle = n end
  if due and n >= due then L.shot(name); due = nil end
end)
