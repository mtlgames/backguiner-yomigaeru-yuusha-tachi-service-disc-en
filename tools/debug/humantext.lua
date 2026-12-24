-- Names the strings the game draws, for the human QA reports (tools/debug/humanqa.py): "TEXT <number>" per string, the
-- number as in cover.py: 054:02fe = 3602FE, exe:01007C = E001007C. Needs the debugger (breakpoints), patches nothing.
-- Not seen here: subtitles, movie cards, pictures, and text built in RAM (names and numbers put into a line).
local mem = PCSX.getMemPtr()
local function u8(a) return mem[bit.band(a, 0x1FFFFF)] end
local function u16(a) return u8(a) + u8(a + 1) * 256 end
local function u32(a) return u16(a) + u16(a + 2) * 65536 end
local PLACES = dofile(ROOT .. "build/strings.lua")  -- place in the build's scripts -> number
local SCRIPT_PTR, SCRIPT_NO = 0x8006CE08, 0x8006CCF4

local function number(a)  -- as text_id in warp.lua
  if a >= 0x80010000 and a < 0x8006CBB0 then return 0xE0000000 + a % 0x1000000 end
  local best, id
  for slot = 0, 1 do
    local base = u32(SCRIPT_PTR + slot * 4)
    if base > 0x80000000 and a >= base and a < base + 0x7C00 and base > (best or 0) then
      best, id = base, u16(SCRIPT_NO + slot * 2) * 0x10000 + a - base
    end
  end
  return PLACES[id] or id
end

local seen = {}
local function hook(address, register)
  L.on_exec(address, L.safe(function()
    local id = number(tonumber(PCSX.getRegisters().GPR.n[register]) % 0x100000000)
    if not id then return end
    if L.text then L.text(id)  -- humanqa: every time, so the line on screen is the newest
    elseif not seen[id] then seen[id] = true; L.log(string.format("TEXT %X", id)) end
  end))
end

hook(0x80025CB8, "a1")  -- print(window, string)
hook(0x80026448, "a0")  -- printf into the current window
hook(0x800264F8, "a1")  -- typed message
hook(0x800278B0, "a1")  -- the three menus: count, items, cursor
hook(0x80027A10, "a1")
hook(0x80027C20, "a1")
