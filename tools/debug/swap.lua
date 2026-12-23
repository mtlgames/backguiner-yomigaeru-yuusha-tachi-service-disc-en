-- Changes the disc while the game runs, as a player does at "Please insert ... Disc 1": opens the lid, puts the other
-- image in, closes the lid one second later. The game waits for the lid (8002345C), so a savestate opened on the other
-- disc is not enough.
--   emu.py build/backguiner_service_en.cue --state-in AT_PROMPT.sstate --script tools/debug/swap.lua
--     --var "DISC='C:/path/to/other.cue'" --frames 1500 --shots 100,400,800,1200,1490 --state-out AFTER.sstate
-- DISC: a full path, or one from the repo root. AT (default 60): the frame of the change.
-- The game stops the motor first, and PCSX-Redux never starts it again after the lid closes, so CdDiskReady (800551E8)
-- times out and even the original says "no disc". A drive spins up by itself: until the game's own test read has
-- started the motor, CdDiskReady answers 2 (ready) here. Everything after it is the game's own check of the disc.
-- --var REAL=1 leaves that out.

local mem = PCSX.getMemPtr()
local function u32(a)
  a = bit.band(a, 0x1FFFFF)
  return mem[a] + mem[a + 1] * 256 + mem[a + 2] * 65536 + mem[a + 3] * 16777216
end
local function w32(a, v)
  a = bit.band(a, 0x1FFFFF)
  for i = 0, 3 do mem[a + i] = math.floor(v / 256 ^ i) % 256 end
end

local READY = 0x800551E8
local done
L.on_frame(function(n)
  if done or n < (AT or 60) then return end
  done = true
  if not REAL then
    if u32(READY) ~= 0x27BDFFD8 then error("swap.lua: CdDiskReady is not at 800551E8") end
    w32(READY, 0x03E00008)      -- jr $ra
    w32(READY + 4, 0x24020002)  -- li $v0, 2
  end
  PCSX.CDRom.openLid()
  PCSX.CDRom.setIso(DISC:match("^%a:") and DISC or ROOT .. DISC)
  PCSX.CDRom.scheduleCloseLid()
  L.log("DISC " .. DISC .. " frame " .. n)
end)
