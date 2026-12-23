# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check is next (phase 6, Translate, passed 2026-12-23: `python -X utf8 tools/phase6.py`).
- **Phase 6:** all 3648 texts are English and in the build, but for the 43 of the developers' menus (D19); every box fits (`fit.py`), the tour of the English disc passed (5532 strings, 201
  scenes, 10 saves). What this disc shares with the prequel reads the same as there, word for word (D11). 504 subtitle lines are ready in
  `movies/subs.tsv` (29 digest clips, the prequel's; 21 introductions, new) and all pictures in `graphics/en/`, but **neither is on the
  disc yet**: titles, logos, chapter cards and staff cards still show Japanese in the build. Reviews: 7 batches and 20 chapters, nothing Critical
  or Important open; Minors in `docs/polish.md`. A chapter whose text changes needs `python -X utf8 tools/story_review.py` again
  (`phase6.py` names it). The review of the phase found the opening's logo card faulty (Japanese left, black fringe): fixed
  2026-12-23, with a test in `phase6.py`; its Minors are applied or in `docs/polish.md`. The second review found the ship behind that logo
  torn in the fades: fixed 2026-12-23 (the fades were longer than noted; the faint logo is now taken out, not filled over), tested on every
  frame of the fades; its three Minors are applied.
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
- **Where the English comes from:** the prequel's text by the `jp` column, never by id (offsets differ); D11, D15-D18 have the rest.
- **Next:** phase 7, in this order:
  1. Pictures: adapt `tools/pictures.py` (still the prequel's, not called by `build.py`) to this disc: `WALL1` 89, 94, 95, `WALL2` 0-28, `WALL3` 0 and 59,
     `EV12A` 1. The composed ones (publisher, upgrades, Galderant: `COMPOSED` in `tools/redraw.py`) keep the disc's palette.
  2. Subtitles over the full-screen stills of the digest and the introductions, timed by the frame counter 800818A8 (`docs/re/voices.md`).
  3. The opening `MOV036`: 12 cards (`movies/cards.tsv`, drawn by `tools/movtext.py`), filled into the moving picture (D18) as `movtext.shown()` does; the logo card has an alpha channel, and in its fades the Japanese is taken out
     instead (`movtext.behind()`, needs a third picture, `look()`: `docs/re/graphics.md`). The prequel's
     `movies.asm` and `tools/moviedata.py` have its movie engine; they are not copied here.
  4. A one-command check that also looks for writes outside the allowed ranges (`romdiff.py`), set as phase 7's `check`.
  Briefs for phase 8 (`visual-qa-brief.md`, `playtester-brief.md`): take the prequel's and adapt them.
- **For the Hishou-hen repo:** take over our English of `exe:012368`, `exe:014740` and `exe:014824` (same Japanese, reviewed here); the weapon names
  `sta2:144`-`176` are that repo's wording since 2026-12-23, so compare them again if it changes them (D11). Its pilot page still cuts the "g" of "Shooting"; `engine.asm` 8003CA98 here has the fix. Names of part two are in our
  `glossary.md` (D16).
- **Keep in every build:** the instructions `warp.lua` patches, and its RAM left alone (`docs/re/debug.md`).
- **Limits of the survey:** the `DATA/` pictures were looked at in Hishou-hen's repo, not again here (same files). Very small lettering
  can have been missed. The marker tour drew no Japanese as text, so any left on its shots is a picture; they were not all looked through.
- **Limits of the debug tool:** a scene is proven when it starts (its text or picture is on screen), not played to its end; `NOSTOP=1` plays on.
  Four boxes that need a rare situation are shown by swapping the string or skipping the test (`quote`, `weapon_note`, `weapon_cost`,
  `chant`).
- **Open bugs:** none.
- **Not checked:**
  - The Japanese of the character introductions (`CV040`, `CV041`, 103 lines) is a machine transcription nobody has checked by ear.
  - Keyboard input in the emulator's window. Scripted input works, and the default bindings are sane (Enter = Start), but key
    messages posted to the unfocused window did not reach the pad. To test: run `tools/pcsx/pcsx-redux.exe`, load the disc,
    press Enter at the title.
- **Waiting on the user:** nothing.
