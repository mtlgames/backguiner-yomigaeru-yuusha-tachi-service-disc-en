# Debug tool, game flow and saves

**Verified** unless marked: every scene in `tools/debug/scenes.tsv` is reached from a cold boot by `tools/debug/regen.py`, and edited
saves load. The executable is Hishou-hen's, so all of this holds there too. `TALK` numbers here are the game's (file index + 1), as in
`tools/debug/`; `voices.md` and `graphics.md` count from 0 where they say "file index".

## Tools
| File | Use |
|---|---|
| `tools/debug/warp.lua`, `scenes.lua` | the warp and its scene table (fields: head of `scenes.lua`). `--var "SCENE='talk3'"`; `NOSTOP=1` plays on; `PRESS="'60 circle'"` replaces the scene's keys |
| `tools/debug/scenes.tsv` | scene list for `scene_states.py regen` |
| `tools/debug/view.py`, `view.lua` | string viewer: any `TALK`, EXE or `STATUS` string in the game's own windows, one shot per page: `view.py 054 030:0314 exe:01` |
| `tools/debug/save.py` | save editor (`show`, `edit`) |
| `tools/debug/regen.py` | runs all of the above: the phase-2 check. `--build marker` or `en` for the discs of `build.py`; `--only scenes` or `view`; `--resume` keeps proven scenes |
| `tools/debug/stress.py` | saves with the longest names and extreme numbers, walked through every menu on both discs |
| `tools/debug/speechtour.py`, `opentour.py` | every subtitle; the opening movie, both discs at the same movie frames. `--check` judges the last tour again |
| `tools/debug/qasheets.py` | review sheets, English beside Japanese, from all of the above: `work/qa/tour/<group>/` |
| `tools/debug/cover.py` | was every translated string drawn, was anything drawn in the Japanese font (waivers: `docs/text_unshown.tsv`) |
| `tools/debug/units.lua`, `freeram.lua` | list the units on the field; is the RAM the tools use left alone by the game |
| `tools/debug/playstart.py`, `cheat.lua` | sessions for the agent playtests, one per chapter, on a frozen copy of the disc; our units lose no HP, enemies fall to the first hit |
| `tools/debug/swap.lua` | changes the disc while the game runs (D23) |

## QA tour (phase 8, after a change of the disc)
`tools/phase8.py` says what is missing. In this order, never beside a build; the parts of step 1 can run side by side (`regen.py --only scenes`
and `--only view` too) as long as memory holds, about 300 MB per emulator:

1. `python -X utf8 tools/debug/regen.py --build en`, `stress.py`, `speechtour.py --jobs 10`, `opentour.py`, and the publisher card:
   `emu.py build/backguiner_service_en.cue --out work/qa/boot/en --frames 850 --shots 840` (original: `work/qa/boot/jp`).
2. `python -X utf8 tools/debug/qasheets.py [GROUP]`: scenes, stress, speech, opening, text; the groups can run side by side.
3. The skill's `qa_gate.py init work/qa/manifest.tsv work/qa/tour --glob "*.png" --build build/backguiner_service_en.bin`, `qa_gate.py todo ...
   --out-dir work/qa/chunks`, `vqa.py <agent> <chunks> --verdicts work/qa/verdicts --brief docs/visual-qa-brief.md --glossary glossary.md`.
   Sheets whose pixels are the same keep their verdict.
4. `python -X utf8 tools/phase8.py`.

`regen.py --resume` compares a shot's time with the disc, not with `scenes.lua`: after an edit of a scene delete its `.png`, `.sstate` and
`_run/<scene>` in `work/states/en` and `work/states/scenes`.
Pictures of part two that no scene of this disc shows: `wall1_*`, `wall2_*`, `wall3_*` (any picture of a `WALL` archive, by the game's own loader
8001F804: number = archive * 100 + entry + 1) and `upgrade_0b` to `_15` (`TALK` 110, one per entry point).

## How the warp works
No breakpoints: `scene_states.py` starts PS1 runs without `--debugger`. Once the EXE is in RAM, `warp.lua` patches it:

| Address | Patch |
|---|---|
| 80033028, 80032D1C, 80032DB8 | title: start pressed, cursor on new game, confirmed |
| 80032A60, 80032A74 | new-game menu: confirmed; on this line (0 Hishou-hen, 1 import, 2 digest) |
| 8003237C, 8003238C | digest: `li $a1, stage` = first stage; `li $a2, 1` = part of the series |
| 80035398 | the unit of ours the cursor starts on |
| 8001621C | no opening movie |
| 8001B264 | the call that plays the chapter's story waits in a stub at 8000C100 until Lua has put the scene's own event code at offset 0x1000 of the script buffer |
| 80025CB8, 80026448, 800264F8, 800278B0, 80027A10, 80027C20 | the text routines log string, caller and window to a ring at 801F0000 (0x4000 bytes): the `S` lines of a run, with `BOXES=1` also `B` lines (window, pen, cell); with `GLYPHS=1` putchar 80025884 gives `J` lines (2-byte characters drawn by the game's own font) |

**A build that moves or changes these instructions must keep them, or update `warp.lua`** (it waits for the original words at 8001B264,
8003237C, 80033028 and 8006C918, so a mismatch shows as "no PATCHED line"). Menu scenes are proven by the EXE address of a string they
draw (`shows`). Free RAM used: 8000C000-8000C8FF and the ring; a build must leave both alone.
A scene's `swap = { from, to }` draws another string where the game draws `from`: for boxes that need a rare situation.

## Flow
main 80015E7C -> title -> title menu 80032CE4 -> new-game menu (near 80032880) -> stage loop 800350CC. New stage (turn variable -1):
8001BF38 loads `TALK` 111 and plays entry 64 (story before the battle) or 6E (after it), looping while flag 30D (adventure mode) is on;
then the stage's script: C8 set-up, D2 start of a player turn, DC and E6 enemy turn, F0 won, FA objectives. Turn loop 8003641C,
game over 80033ECC, save screen 800345F8, movie player 80030A14, after the last stage 80035550.

- Title menu: ゲームスタート, データロード (cursor starts here), オプション. New game opens a second menu, confirmed with **circle** (start does
  nothing there): 飛翔編から始める; 覚醒編の続きから (imports a cleared save of the prequel, `BISLPS-01217`); 覚醒編ダイジェスト版.
- The third line plays on this disc: digest prologue (`TALK` 43), then stage 1 of the prequel. The first asks for disc 1 (scene
  `disc_prompt`); the second reads the memory card (scene `import`), then needs disc 1 (guess).
- After stage 9: "record?" (scene `record9`), then the prompt for disc 1 (scene `swap_prompt`). This is the end of what this disc plays.
- Options: event replay (77 titles; `前回のあらすじ` asks for disc 1), 25 music tracks, 26 character introductions (`TALK` 46), which play here.
- Start skips digest scenes, circle advances text. Voiced scenes are timed by the frame counter 800818A8.

| `TALK` | Content |
|---|---|
| 1-9 | battles of stages 1-9 |
| 30-33 | the prequel's story scenes |
| 43, 46 | voiced digest scenes 01-1D (03 and 04 don't exist); character introductions 01-1A |
| 54-59 | adventure mode of stages 4-9; 101-109 its rooms |
| 111 | chapter flow |
| 120 | developers' menu: stage, event, movie and room picker |

## Disc check - read in the listing, prompt seen
80023B30 asks 80023914 which disc is in the drive: 800234D0 opens `DISK.ID`, compares it with `バックガイナー ACT.2` and returns the number.
The byte 80081FA4 is the part of the series: 0 = 覚醒編, 1 = 飛翔編, 2 = 完結編. Tables by part: 8006C918 = 09 12 1B (its last stage),
8006C91C = 02 03 03 (its number of discs), 8006C920 = 05 0D 16 (last stage of its first disc).
Wanted disc: 3 if the part isn't 0 and the stage is one of an earlier part (1-9 for 飛翔編); else 1 up to the first disc's last
stage, 2 after it. The current disc is kept at 80081909 and in variable 17C for the scripts.

## Variables, flags, script engine
Variables: s16 at 8007D968 + 2n (get 8002C638, set 8002C670). 83 turn (-1 new stage, 1000 cleared), 85 stage, 10E room script, 10F
adventure script. Flags: bit array at 8007D7C0, top bit first (set 8002C280, clear 8002C2D4, get 8002C32C). 309 ask to save, 30A lost,
30B won, 30D adventure mode.
Run entry of a loaded script 80028D98(entry); of another script 80028D1C(script, entry), slot B; interpreter 80028A54. Buffers
8006CE08 / 0C, loaded numbers u16 8006CCF4 / F6, running 80081902, context pointer 8006C9D4 (+0 buffer, +4 entry, +6 offset,
+8 slot). Opcodes: `scripts.md`, and the table in the prequel's `docs/re/debug.md`.
Op 60 (menu with set flags) is (cursor variable, 2 text colours, (target, flag) pairs, string).

## Units
Pointers at 800961D8 + side * C0 + 4 * i, counts 80081F56 / 57. Record: +22 HP, +24 synchro (100 per level), +26 burning, +28 EXP,
+2A state (bit 1: has acted).

## Saves
One 8 KB block per save, `BISLPS-01446...` on all three discs of Hishou-hen; 0x200 header and icons, then:

| Offset | Content |
|---|---|
| 004 | title, Shift-JIS, with the chapter number |
| 200-27D | copy of 80081F38; 210 turn, 220 stage: what the load screen shows |
| 27E | checksum of 200-27D |
| 280, 380 | flags (0x100 bytes), variables (0x300 bytes) |
| B00 + side * 540 + slot * 1C | units: x, y, unit, pilot, -, level, ..., +12 HP, +14 synchro, +16 burning, +18 EXP |
| 1580 | checksum of 200-157F |

Checksum (8002E02C): sum of each byte times (the byte before it + 1, low 8 bits), low 16 bits. A wrong one keeps the save from
loading. `stage=N turn=-1` (between chapters) starts any chapter with its story.

## Address map, prequel to here
Found with `tools/portmap.py`; use it for any other address in the prequel's notes, and read the listing (`tools/exedis.py ADDR`) before
patching. Not named above: ｶﾞｲﾅｰﾁｪﾝｼﾞ 8003F540 -> 80041124.
