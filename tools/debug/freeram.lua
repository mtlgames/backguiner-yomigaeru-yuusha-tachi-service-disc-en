-- Is the RAM the debug tools use left alone by the game? Run it WITHOUT warp.lua (that writes there):
--   emu.py CUE --out DIR --script tools/debug/freeram.lua --route tools/routes/boot.txt [--state-in S] --frames N
-- F <frame> <range> <address>: the first byte there that isn't zero. FREE at the end of a range's silence = no such line.
local mem = PCSX.getMemPtr()
local RANGES = { { "stubs", 0xC000, 0xC900 }, { "ring", 0x1F0000, 0x1F4000 } }
local seen = {}
L.on_frame(function(n)
  if n % 10 ~= 0 then return end
  for _, r in ipairs(RANGES) do
    if not seen[r[1]] then
      for a = r[2], r[3] - 1 do
        if mem[a] ~= 0 then
          seen[r[1]] = true
          L.log(string.format("F %d %s %08x %02x", n, r[1], 0x80000000 + a, mem[a]))
          break
        end
      end
    end
  end
  if n % 600 == 0 then
    for _, r in ipairs(RANGES) do if not seen[r[1]] then L.log("FREE " .. r[1] .. " up to frame " .. n) end end
  end
end)
