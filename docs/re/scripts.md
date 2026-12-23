# Event scripts (`TALK.BPE`, magic `TAK`)

**Verified** (`tests/test_formats.py`, parser `tools/tak.py dis|stats`): all 68 non-empty entries parse to the last byte,
every entry point and all 1958 branch offsets land on an instruction, every string ends at its only zero, and the opcodes
that take a string are exactly those the game's own table marks so.

## File and instruction
As in the prequel: `TAK\0`, u16 size, u16 count, 256 u16 entry points at 8, code from 0x208. An instruction is `u8 op,
u8 argc, u16 length`, two bitmaps (variable, byte), the arguments; a string is the last argument. Op 00 is a single byte.

Handler table 80068204: u32 routine, u32 flags. 0x8000 = the last argument is a string, 0x4000 = any number of arguments,
the low bits the least number of them. Ops 5A-61 are new in this game.

## Opcodes with text
| Op | Arguments | Use | Count |
|---|---|---|---|
| 59 | string | speaker name | 1928 |
| 58 | byte, string | message; the byte is the typing speed | 695 |
| 1C | string | print: messages, place names, objectives | 1864 |
| 1F | targets.., string | choice list, one target per `@` line | 93 |
| 4B | cursor variable, targets.., string | choice that remembers its cursor | 20 |
| 5F (new) | (target, flag).., string | choice; each line knows whether its flag is set. One use: the posters | 1 |
| 60 (new) | cursor variable, 2 text colours, (target, flag).., string | upgrade list; a line whose flag is set is off (already bought) | 11 |
| 5E (new) | file name, or nothing | opens another archive (`EV_ACT1\*.BPE`), nothing = closes it. **Not text** | 29 + 27 |

## Branches: patch these when text moves
A u16 of 0x100 or more is a file offset; a smaller one is an entry number. The jump routine 800283FC is called by the
handlers of 02, 09, 0A, 0B, 0C, 14-19, 1F, 42, 4B, 5F and 60, and by no other; 03 and 45 set targets their own way (as in the prequel).
`tak.targets()` holds the argument positions.

## Entries
File indexes (the game's number is one higher). Characters of text without speaker names: about 67,500.

| Entry | Content | Text also in the prequel |
|---|---|---|
| 0-8 | stages 1-9 (prequel) | nearly all |
| 9-17 | stages 10-18: battle events and objectives | little |
| 29-32, 53-58 | story of the prequel | nearly all |
| 33-35 | story scenes of this game | almost none |
| 60-65 | adventure mode of this game (guess: stages 11-18) | about 15 % |
| 45 | names of the character introductions | half |
| 42 | the digest's voiced scenes (`voices.md`) | no text |
| 49, 100-108 | rooms and doors | all |
| 66, 67 | "prepare for the next mission?" | a little |
| 109 | upgrades of the machines (ops 60, 61) | none |
| 119, 120 | developers' menus: players never see them | half |

**About 28,000 of the 67,500 characters are new**; the rest is the prequel's text to the byte, so its finished
translation can be taken over by matching strings (phase 6). The same holds for 412 of the 553 Japanese strings in the EXE,
and for the names in `STATUS.BPE` except 17 units, 1 pilot and 62 weapons.

**Played on this disc:** 0-8, 29-32, 53-58, 42, 45 and what they call (rooms, 66-67, menus): stages 1-9, nearly all of it the
prequel's text. The rest is played after the swap to Hishou-hen's disc 1, from that disc's own copy of the file.
