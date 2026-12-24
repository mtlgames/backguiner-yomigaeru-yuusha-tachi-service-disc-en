# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release: passed 2026-12-24. `python -X utf8 tools/release.py --version 1.0 --force` builds the disc (sha1 162c141077d0), runs every
  gate, makes `release/BackGuiner_Service_EN_v1.0.zip` (0.9 MB: patch and README), applies the patch again and compares. About 1 min.
  **Published 2026-12-24** as GitHub release `v1.0`, on the owner's word (D9). The gates judge the last QA tour, so after any change of the disc the tour comes first
  (`docs/re/debug.md`, QA tour, about 5 min).
- **Playtest:** eleven agents played the release candidate: chapters 1-9 to their save screens (cheat on), the digest and stage 1 by hand, all menus.
  Findings, fixes and rulings: `docs/bugs.md`. The three small fixes made after it were seen in the tour of the final disc, not played again.
- **Changing discs with Hishou-hen** (its patched disc 1 of 2026-12-24, both ways): the game goes on in English, but without a restart the other
  disc's voiced scenes and movies have no subtitles (D23). A save made after stage 9 loads on its disc 1. Both README files say so.
- **Phase 8:** every scene, edited save, string, subtitle, movie card and 11 made-up saves with the longest names and extreme numbers were shot on the
  final build beside the original and judged by an independent reviewer: 683 sheets, all ok (one note overruled with the reason in
  `work/qa/verdicts/chunk_zzz_ruled.tsv`: a fleck the original movie has too). All 3590 translated strings were drawn, none in the
  Japanese font. Fixed on the way: a choice of three lines that scrolled its first options away (`067:02e5`, `068:02e7`; `tests/test_choices.py`), name
  plates over each other in the introductions, the save list's cursor and place, off-centre pop-ups and options menu, "Special Weapon" cut
  off, "Which machine do you want to upgrade?" running into the list, a mistranslation (`035:0f43`), the staff cards moved onto the Japanese they replace.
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
- **Human QA:** the owner played the v1.0 disc on 2026-12-24 (three sessions, no reports, "all good"): `python -X utf8 tools/debug/humanqa.py` (in the background; reports in
  `work/qa/human/`, skill `references/human-qa.md`). Its card has a save for each chapter and two battles. After a build: `--prepare`.
- **Next:** players' reports (GitHub issues). `tools/clean.py` ran after the release: `build.py` and the skill's `fetch_emu.py` bring back what it
  deleted, `tools/debug/regen.py` the saves and states. When Hishou-hen's patch is released, its README should
  say the same about changing discs, and D23 can be taken up again. A picture of part two that no scene of this disc shows has its own warp
  (`wall1_..`, `wall2_..`, `wall3_..`, `upgrade_..`).
- **Known limits:** the logo in the opening movie fades in and out at about 11 frames per second instead of 15 (D21); the movie starts 2 s
  later than the original's (black screen, it loads the cards); level smears between the letters of the
  opening's logo and soft patches beside the staff's names where Japanese stood (D22).
- **For the Hishou-hen repo:** its load screen shows a chapter 9 save of this disc without its title (only "Opening"; its slots are narrower, the 156 px
  slots of `engine.asm` here show "9. Secret of the P-Weapons"; seen on its build of 2026-12-24). Take over our English of `exe:012368`, `exe:014740` and `exe:014824` (same Japanese, reviewed here); the weapon names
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
- **Waiting on the user** (neither stops the release): publish v1.0 or not; and whether this disc and Hishou-hen's should later share one executable, so
  that subtitles survive a disc change without a restart (D23; work in both repos).
