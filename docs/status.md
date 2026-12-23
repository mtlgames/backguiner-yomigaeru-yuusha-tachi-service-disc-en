# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator is next (phase 7, Insert, fit, check, passed 2026-12-23: `python -X utf8 tools/phase7.py`, about 1 min, builds the disc).
- **Phase 7:** everything is on the disc: text, redrawn pictures (`tools/pictures.py`), subtitles over the 53 voiced scenes of the digest and the
  introductions (`tools/speech.py`, D20) and the opening movie's 12 cards (`tools/opening.py`, D21). How they work: `docs/re/engine.md`.
  Against the original disc 7 files differ and `ZMOV/CARDS.BIN` is new; `phase7.py` unpacks the built disc to prove it. Toured on
  the final build: every scene, save and string (`regen.py --build en`), all 529 subtitles (`speechtour.py`), the opening on both discs
  (`opentour.py`), new game to stage 1 from a cold boot. Two independent reviews (code, shots): all their Importants are fixed (fades a frame
  ahead, streaks where the staff names were taken out, a ghost of the Japanese in fades) but one, a blocky patch on a face for a
  third of a second at movie frame 1365: a dense kanji stood there, what is under it can only be guessed.
- **Phase 6:** all 3648 texts are English but for the 43 of the developers' menus (D19). What this disc shares with the prequel reads the same as
  there, word for word (D11). Subtitle lines: `movies/subs.tsv` (29 digest clips, the prequel's; 21 introductions, new).
  A chapter whose text changes needs `python -X utf8 tools/story_review.py` again (`phase6.py` names it). Minors: `docs/polish.md`.
- **Phase 5:** the prequel's engine runs here. On the marker disc every scene and string was toured: 5526 of 5526
  strings show their id, no Japanese is drawn, every box is measured (`docs/boxes.tsv`). Windows widened: list in `engine.md`.
- **Phases 0-4:** phase 1: `docs/re/` (start at its `README.md`). Phase 2: `tools/debug/` (`docs/re/debug.md`): 201 scenes from a
  cold boot, 10 edited saves, all 5532 strings shown in the game's own windows (`work/qa/view`, index `strings.tsv`). Phase 3:
  `disc.pack()`, `bpe.pack()` and `bpe.compress()` give back the disc, all 54 archives and all 1398 packed blocks byte for byte;
  files may grow and move (`docs/re/archives.md`). Phase 4: `script/` holds all 3648 texts
  (`docs/script-format.md`), same columns, codes and box names as the prequel's; the string viewer lists the same ones.
- **What the disc is:** CD 3 of Hishou-hen (ACT.2). Its executable and `DATA/` are that game's, byte for byte. The third line of the
  new-game menu plays the digest of the prequel (Kakusei-hen, ACT.1): voiced stills, then stages 1-9 with the full story text.
  After stage 9 it asks for disc 1. The options' character introductions play here too.
- **Where the English comes from:** the prequel's text by the `jp` column, never by id (offsets differ); D11, D15-D18 have the rest.
- **Next:** phase 8. `docs/visual-qa-brief.md` and `docs/playtester-brief.md` are ready (the prequel's, adapted). Its tools for the sheets
  (EN beside JP, manifest) are in the prequel's `tools/`; none of them is copied here yet.
  - Pictures of the survey seen in the running game: publisher, both title logos, chapter cards 1-9, opening cards, Galderant (scene `digest_0e`).
    **Not seen in the running game**, only in the built archives (`python -X utf8 tools/pictures.py` -> `work/gfx/in_build.png`): `WALL1` 94, chapter
    cards 10-18, "Title Undecided", Mission Preparation (`WALL2` 27, 28), the upgrade screen (`WALL3` 59). They belong to part two or are
    unused; find a scene for them or show them by swapping the picture number.
- **Known limits:** the logo in the opening movie fades in and out at about 11 frames per second instead of 15 (D21); the movie starts 2 s
  later than the original's (black screen, it loads the cards); soft patches beside the staff's names where Japanese stood.
- **For the Hishou-hen repo:** take over our English of `exe:012368`, `exe:014740` and `exe:014824` (same Japanese, reviewed here); the weapon names
  `sta2:144`-`176` are that repo's wording since 2026-12-23, so compare them again if it changes them (D11). Its pilot page still cuts the "g" of "Shooting"; `engine.asm` 8003CA98 here has the fix. Names of part two are in our
  `glossary.md` (D16). Its discs hold the same scripts 43 and 46, `MOV036` and movie player, so `speech.*`, `opening.*` and their hooks fit as they are.
  With our executable in memory and a disc without `ZMOV/CARDS.BIN` in the drive the opening stays Japanese, nothing worse.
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
