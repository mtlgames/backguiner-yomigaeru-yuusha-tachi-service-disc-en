# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate is next (phase 5, engine and marker build, passed 2026-12-23: `python -X utf8 tools/fit.py --marker`).
  `build.py` puts the English engine and all of `script/`'s English into the disc; there is no English in `script/` yet.
- **Phase 5:** the prequel's engine runs here (`docs/re/engine.md`). On the marker disc every scene and string was toured: 5526 of 5526
  strings show their id, no Japanese is drawn, every box is measured (`docs/boxes.tsv`). Windows widened: list in `engine.md`.
  A trial with the prequel's English on the 2432 strings with the same Japanese built and looked right in 32 scenes (not kept).
- **Done:** phase 0 (setup). Phase 1: `docs/re/` (start at its `README.md`). Phase 2: `tools/debug/` (`docs/re/debug.md`): 201 scenes from a
  cold boot, 10 edited saves, all 5532 strings shown in the game's own windows (`work/qa/view`, index `strings.tsv`). Phase 3:
  `disc.pack()`, `bpe.pack()` and `bpe.compress()` give back the disc, all 54 archives and all 1398 packed blocks byte for byte;
  files may grow and move (`docs/re/archives.md`, tried with `tools/debug/grown.py`). Phase 4: `script/` holds all 3648 texts
  (`docs/script-format.md`), same columns, codes and box names as the prequel's; the string viewer lists the same ones.
- **What the disc is:** CD 3 of Hishou-hen (ACT.2). Its executable and `DATA/` are that game's, byte for byte. The third line of the
  new-game menu plays the digest of the prequel (Kakusei-hen, ACT.1): voiced stills, then stages 1-9 with the full story text.
  After stage 9 it asks for disc 1. The options' character introductions play here too.
- **Where the English comes from:**
  - Script, menus, names of stages 1-9: nearly all the prequel's text to the byte; match its finished translation by the `jp`
    column, never by id (offsets differ). It covers 2432 of the 3648 rows (43,000 of 72,300 characters), and all but 11 of the
    1339 rows in the scripts of stages 1-9 and their story.
  - Text both ACT.2 repos share: follow the Hishou-hen repo wherever it is ahead (D11). It was at phase 2 on 2026-12-23.
  - Digest speech (29 clips, 36 min): subtitles with times are in the prequel's `movies/subs.tsv` (`docs/re/voices.md` has the map).
  - Character introductions (21 clips, about 7 min): new, to be transcribed. The prequel's `tools/voice_whisper.py` did its movies.
  - Pictures: redraws for `WALL1` 89 and 94, `WALL2` 0-8, `WALL3` 0 are in the prequel's `graphics/en/`. New here: one caption (G37).
- **Next:** phase 6. First carry over the prequel's English by the `jp` column: 2432 strings, as in the trial. Of those only three don't
  fit as they are: `exe:012AD4` ("Back Guiner  Awakening Chapter" is 172 px, the slot 142), `sta0:041` (82 of 80 px) and `sta1:030`
  "Ground Force Soldier" (109 of 104 px, 129 of 119 in bold). Then translate the other 1216 in batches (`tools/batches.py` is still to be
  copied from the skill). `tools/wrap.py` breaks lines. "Not Enough P Modules" (116 px) doesn't fit `upgrade_note` (104).
- **For later phases:** a subtitle drawer over full-screen stills, timed by the frame counter 800818A8 (`docs/re/voices.md`), and the
  movies' subtitles (the prequel's `movies.asm`): neither is in the engine yet. A build must keep the instructions `warp.lua` patches
  and leave its RAM alone (`docs/re/debug.md`).
- **Limits of the survey:** the `DATA/` pictures were looked at in Hishou-hen's repo, not again here (same files). Very small lettering
  can have been missed. The marker tour drew no Japanese as text, so any left on its shots is a picture; they were not all looked through.
- **Limits of the debug tool:** a scene is proven when it starts (its text or picture is on screen), not played to its end; `NOSTOP=1` plays on.
  Four boxes that need a rare situation are shown by swapping the string or skipping the test (`quote`, `weapon_note`, `weapon_cost`,
  `chant`).
- **Open bugs:** none.
- **Not checked:**
  - Keyboard input in the emulator's window. Scripted input works, and the default bindings are sane (Enter = Start), but key
    messages posted to the unfocused window did not reach the pad. To test: run `tools/pcsx/pcsx-redux.exe`, load the disc,
    press Enter at the title.
- **Waiting on the user:** nothing.
