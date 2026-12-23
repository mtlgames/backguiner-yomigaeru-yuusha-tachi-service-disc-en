-- Plays the opening movie from a cold boot (tools/debug/opentour.py). Logs "F <vblank> <movie frame>" whenever the player has
-- read the next frame of MOV036, and takes a shot every TOUR_EVERY frames: m<movie frame>.png, 3 vblanks after its number came
-- (the picture on the screen is then that frame or one of the two before it). Ends when the movie does.
local mem = PCSX.getMemPtr()
local function u8(a) return mem[bit.band(a, 0x1FFFFF)] end
local function u32(a) return u8(a) + u8(a + 1) * 256 + u8(a + 2) * 65536 + u8(a + 3) * 16777216 end
local FRAME, last, since, due, name = 0x8006CC6C, 0, 0, nil, nil

L.on_frame(function(n)
  local f = u32(FRAME)
  if f ~= last and f < 10000 then
    if f > last then
      L.log(string.format("F %d %d", n, f))
      if math.floor(f / TOUR_EVERY) ~= math.floor(last / TOUR_EVERY) then due, name = n + 3, string.format("m%04d.png", f) end
    end
    last, since = f, n
  end
  if due and n >= due then L.shot(name); due = nil end
  if last > 1000 and n > since + 90 then L.log("END " .. n); L.stop() end
end)
