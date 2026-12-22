# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon is next (phase 0, setup, passed 2026-12-23: `python -X utf8 tools/doctor_check.py`).
  No build yet.
- **Done:** phase 0. Repo wired, tools fetched, the original boots to its title menu (`tools/routes/boot.txt`).
- **What the disc is:** SLPS-01448, `DISK.ID` = "バックガイナー ACT.2 CD 3": the third disc of Hishou-hen. The title screen
  is Hishou-hen's (飛翔編「うらぎりの戦場」). `EV_ACT1/` (31 files, EV01A-EV25 and OP) looks like the digest of Kakusei-hen (ACT.1);
  `DATA/` has the same kind of `.BPE` archives as the sister games; four movies are in `ZMOV/`. Guess, not yet proven:
  same engine and formats as the sister games.
- **Next:** phase 1. Start from the sister repos (paths in AGENTS.md): port `bpe.py`, `tak.py`, `gfx.py`, `exedis.py`,
  `exerefs.py`, `portmap.py` and `movies.py`, prove each format on this disc, and compare its text and pictures with both
  games' to see how much English carries over. Find out how a player enters the digest (new game, or a swap from CD 1/2).
- **Open bugs:** none.
- **Not checked:**
  - Keyboard input in the emulator's window. Scripted input works, and the default bindings are sane (Enter = Start), but key
    messages posted to the unfocused window did not reach the pad. To test: run `tools/pcsx/pcsx-redux.exe`, load the disc,
    press Enter at the title.
- **Waiting on the user:** nothing.
