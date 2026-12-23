# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract is next (phase 3, identity build, passed 2026-12-23: `python -X utf8 tools/check.py test_identity test_identity_disc`).
  `build.py` writes the original image so far: `files()` in it is where changed files go.
- **Done:** phase 0 (setup). Phase 1: `docs/re/` (start at its `README.md`). Phase 2: `tools/debug/` (`docs/re/debug.md`): 196 scenes from a
  cold boot, 10 edited saves, all 5532 strings shown in the game's own windows (`work/qa/view`, index `strings.tsv`). Phase 3:
  `disc.pack()`, `bpe.pack()` and `bpe.compress()` give back the disc, all 54 archives and all 1398 packed blocks byte for byte;
  files may grow and move (`docs/re/archives.md`, tried with `tools/debug/grown.py`).
- **What the disc is:** CD 3 of Hishou-hen (ACT.2). Its executable and `DATA/` are that game's, byte for byte. The third line of the
  new-game menu plays the digest of the prequel (Kakusei-hen, ACT.1): voiced stills, then stages 1-9 with the full story text.
  After stage 9 it asks for disc 1. The options' character introductions play here too.
- **Where the English comes from:**
  - Script, menus, names of stages 1-9: nearly all the prequel's text to the byte; match its finished translation by string.
  - Text both ACT.2 repos share: follow the Hishou-hen repo wherever it is ahead (D11). It was at phase 2 on 2026-12-23.
  - Digest speech (29 clips, 36 min): subtitles with times are in the prequel's `movies/subs.tsv` (`docs/re/voices.md` has the map).
  - Character introductions (21 clips, about 7 min): new, to be transcribed. The prequel's `tools/voice_whisper.py` did its movies.
  - Pictures: redraws for `WALL1` 89 and 94, `WALL2` 0-8, `WALL3` 0 are in the prequel's `graphics/en/`. New here: one caption (G37).
- **Next:** phase 4. Port the prequel's `tools/extract.py`, `tools/gametext.py`, `tests/test_extract.py` and `docs/script-format.md`; find
  its EXE addresses here with `tools/portmap.py`, and look first whether the Hishou-hen repo has done it for the same files (it was
  at phase 2 on 2026-12-23).
- **For later phases:** a subtitle drawer over full-screen stills, timed by the frame counter 800818A8 (`docs/re/voices.md`). Script
  buffers are 0x5000 bytes and their chunk is full; chunk 2 has 0x294C0 spare bytes (candidate, `docs/re/archives.md`). A build must keep
  the instructions `warp.lua` patches and leave its RAM alone (`docs/re/debug.md`).
- **Limits of the survey:** the `DATA/` pictures were looked at in Hishou-hen's repo, not again here (same files). Very small lettering
  can have been missed; the marker tour of phase 5 is the second pass.
- **Limits of the debug tool:** a scene is proven when it starts (its text or picture is on screen), not played to its end; `NOSTOP=1` plays on.
  Four boxes that need a rare situation are shown by swapping the string or skipping the test (`quote`, `weapon_note`, `weapon_cost`,
  `chant`).
- **Open bugs:** none.
- **Not checked:**
  - Keyboard input in the emulator's window. Scripted input works, and the default bindings are sane (Enter = Start), but key
    messages posted to the unfocused window did not reach the pad. To test: run `tools/pcsx/pcsx-redux.exe`, load the disc,
    press Enter at the title.
- **Waiting on the user:** nothing.
