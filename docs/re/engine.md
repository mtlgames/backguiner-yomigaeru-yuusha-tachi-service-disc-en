# The English text engine

Code `tools/asm/engine.asm` (armips), builder `tools/engine.py`, font `tools/font.py`, inserter `tools/insert.py`. Ported from the
prequel's repo, whose `docs/re/engine.md` has its history; the addresses here are this executable's (which is Hishou-hen's, so that
repo can take the files as they are). Proven by `tests/test_engine.py` (the built EXE's own routines in an emulated CPU),
`tests/test_build.py` (what a build writes) and the marker disc (below). How the game itself draws text: `text.md`.

## What it does
- **Proportional 12 px font** for English, cut from the game's own full-width Latin letters. Any x, not only even ones. Letters are
  2-10 px wide, digits all 7 px, a space 4 px (`font.widths()`). Same font as the prequel's, so its line breaks hold here.
- **Which font:** a string with a lowercase letter starts in the new font; any other string is drawn as the game always did. So
  untranslated Japanese and number formats need no change. `gametext.english()` adds `[vwf]` to lines without lowercase.
- **The 8 px font** (`[mono]`) has capitals, digits and half-width kana only. Windows with 8 px lines need it (unit list, LV/EXP).
- **Codes** 01-04, which the original text never has: `script-format.md`, `[vwf] [mono] [x:N] [str:N]`. An argument byte is
  0x60 + 5 bits, so no routine takes it for a character of its own (`%`, `@`, `_`, 0, the lead of a 2-byte character).
- **EXE strings stay at their address.** The original string is overwritten with the 3-byte code `[str:N]`; the text is in a table in
  new RAM. No reference is patched. `STATUS.BPE` names of up to 16 bytes (weapons: 8, as the unit menu copies four of them into one
  `%s`) stay in their record; a longer one becomes `[str:N]` too. An inserted string can't insert another one.
- **Numbers that scripts print** (op 34, format at 8006C9AC) use the proportional font.
- **Typing** (script op 58): a letter waits 3/8 of the frames the game waits for a Japanese character.
- `printf` has a buffer of 0x400 bytes instead of 0x100. A `%s` still takes at most 0x50 bytes, and `sprintf` callers have small
  buffers of their own (`fit.BYTES`).
- `[f1000]` (bold) adds a pixel to each letter.

## Memory
| Address | Content |
|---|---|
| 800963E0 | end of the BSS; start of the heap in the original |
| 800963F0 | code (`CODE`), at most 0x1800 bytes |
| 80097BF0 | font (`FONT`): 95 records of u8 advance, u8 "print reads it as a code", 12 u16 rows |
| 800985F0 | addresses of up to 1024 strings (`PTRS`) |
| 800995F0 | the strings; the EXE file ends behind them |
| 800AF800 | `LIMIT`: the heap must start below it. Its start is patched at 8004B91C |

With the prequel's English on the 2432 texts both games have, the strings end at 8009D800, so some 0x12000 bytes are left for the rest
and for subtitles. The game takes one block of 0x140000 bytes from the heap and nothing else (`archives.md`). `warp.lua` uses
801F0000-801F3FFF, also in the unused part.

**Script buffers** (two) are 0x7C00 bytes instead of 0x5000. Chunk 0 is full, so it grows by 0x5800 bytes at the cost of chunk 2: sizes
in KB in the table at 800676F4. The digest's picture archives, the largest data in chunks 2 and 3, still fit (0x70804 of 0x7A800); all 27
digest scenes look the same to the pixel on the marker disc. `insert.talk()` stops the build if a script is larger, packed or not.

## Hooks
| Address | Original | Now |
|---|---|---|
| 80025CB8 | `print(window, string)` | looks through the string for the font first |
| 80025CE0 | head of its loop | codes 01-04 and proportional letters; everything else goes back to the game |
| 80026068, 8002658C | calls of `putchar` | round the pen to an even x first: the game can't draw at odd ones |
| 80026448 | `printf` | same, larger buffer |
| 800208D4 | `vsprintf` | a format that is `[str:N]` is looked up first |
| 80027918, 80027A80, 80027CC8 | `strcpy` in `menu` and its two forms with flags (ops 5F, 60) | copies inserted strings in, because the menu splits its text at `@` itself |
| 800264F8, 8002663C | `message` | font choice; proportional letters are typed one by one |

Hooks at the start of a function are `j new; nop`, so `warp.lua` can still move those two instructions into its log stub. Unlike the
prequel's, this game's `message` keeps the string in s0 and the skip flag in s1, and its `menu` has the two forms with flags.

## Wider windows
Windows are drawn into a layer (80080120) that stays until something erases it: 80024728 fills a rectangle (layer, x, y, w, h, colour;
0 = see-through), 800241F4 the whole layer. So a window that got wider also needs a wider eraser: `plate_clear` before a speaker's
name, op 52 after a name under a portrait. Presets (op 1A): 12 bytes each from 800681B0: x, y, w, h, 1, 1.

Sizes are constants in the code, changed so that full words and names fit (D4); the frame is 8 px larger on each side.

| Window | Original | English |
|---|---|---|
| speaker's name (8002B9A0, `plate_width`) | w 96 | 96, or the name's width rounded up to 4 if that is more (at most 116) |
| unit menu (80035C14, 80035C30) | x 264, w 24 | x 240, w 48 |
| system menu (80036040) | w 60 | 72 |
| new-game menu (800326C8, 8003276C) | x 64, w 96 and x 112, w 180 | both x 56, w 208 |
| save list: page (8002E864, 8002E86C) | x 88, w 48 | x 80, w 56 |
| save list: slots (8002E92C), chapter title (8002EA50) | w 152, title from 56 | w 156, title from 20, after `27.` |
| unit list, pilot column (8003D894, 8003D96C) | x 112 | x 96: units have 80 px, pilots 104 |
| weapon, shots left (8003C73C) | x 208 | x 212: "Ammo" is 30 px |
| status: LV and EXP, their bar (8003CFFC, 8003C0B0) | x 128, 184 | 140, 196: "Natsumi Midorikawa" in bold is 119 px |
| pilot page: names of the fighting skills (8003C9F0), their numbers (8003CA98) | x 128, w 36; numbers x 164 | x 124, w 48: "Shooting" is 45 px; numbers x 172, whose empty first digit clears what is under it (Hishou-hen's repo has the names' x only, so its "g" is still cut) |
| pilot's profile (8003CCCC) | 3 lines of 16 | same window, 4 lines of 12 |
| battle messages and quotes (800425AC-800425E8) | y 184, h 32: 2 lines of 16 | y 183, h 36: 3 lines of 12 |
| pop-ups of items over a unit (80037EB0, 8003ADC8, 8003AE20, 8003AEDC, 8003AFAC) | w 64-96 | 112 |
| pop-up "healed with" (8003FFE8) | w 88 | 128 |
| place and time on the maps (`TALK` 101-109) | preset 6: w 192 | preset 2, unused in the original: 288 (`insert.wider()`); also the long places in `insert.LONG_PLACES` (`fit.py` names any other). A narrower window over a wider one leaves its end on screen unless op 52 stands between them |
| name under a portrait (op 1B in `TALK` 54-59) | x 220, w 84 | x 192, w 112 |
| names in the character introductions (op 1B in `TALK` 46) | up to three side by side, w 84 | as wide as the names need (`insert.intro_windows()`) |

## Marker disc
`build.py --marker`: every line shows its own id and filler as wide as the Japanese (`tools/marker.py`).
- `tools/debug/regen.py --build marker` plays every scene and shows every string on it (2 min).
- `tools/debug/idcheck.py` finds the id of every string in its shot, pixel by pixel: 5526 of 5526.
- `tools/debug/boxlog.py` lists the windows strings were drawn in (measured for `docs/boxes.tsv`); `--japanese` lists 2-byte characters
  that were still drawn: none, so no text is missing from `script/`.
- `tools/fit.py --marker` runs the width gate and both checks on the last tour.

Only seen in the viewer's window, not in the one the game uses: `config_head` and the other `disc` messages; for `exe:06CAF0` (P
module found) see `tools/debug/scenes.lua`. The save titles (`card_title`) are drawn by the console's memory card screen.

## Not done yet
Subtitles over the digest's stills, the introductions and the movies (D13): no code for them is in `engine.asm`. The prequel's
`tools/asm/movies.asm` and `tools/moviedata.py` do the movies; stills need a drawer of their own (`voices.md`).
