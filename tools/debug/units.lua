-- Lists every unit on the field at frame AT (default 2400), and the cursor's place. Beside warp.lua:
--   emu.py CUE --out DIR --script tools/debug/warp.lua --script tools/debug/units.lua --var "SCENE='fight'" --frames 2450
-- U <side> <index> <x> <y> level <n> HP <n> <unit's name in the game's bytes, hex>
local mem = PCSX.getMemPtr()
local function u8(a) return mem[bit.band(a, 0x1FFFFF)] end
local function u16(a) return u8(a) + u8(a + 1) * 256 end
local function u32(a) return u16(a) + u16(a + 2) * 65536 end
L.on_frame(function(n)
  if n ~= (AT or 2400) then return end
  for side = 0, 1 do
    for i = 0, u8(0x80081F56 + side) - 1 do
      local u = u32(0x800961D8 + side * 0xC0 + i * 4)
      local name, hex = u32(u), ""
      for k = 0, 15 do
        local c = u8(name + k)
        if c == 0 then break end
        hex = hex .. string.format("%02x", c)
      end
      L.log(string.format("U %d %d %02x %02x level %d HP %d %s", side, i, u8(u + 0x10), u8(u + 0x11), u8(u + 0x14), u16(u + 0x22), hex))
    end
  end
  L.log(string.format("U entry D2 at %04x, script size %04x", u16(u32(0x8006CE08) + 8 + 0xD2 * 2), u16(u32(0x8006CE08) + 4)))
end)
