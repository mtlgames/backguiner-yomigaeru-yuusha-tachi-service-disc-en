# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise. The executable and `DATA/` are Hishou-hen's byte for
byte, so its repo's notes and addresses hold here too, and a finding made there needs no second proof.

| File | Covers | State |
|---|---|---|
| `archives.md` | disc contents, what it shares with its sisters, archives, compression, memory buffers, free space | verified; free space is candidates only |
| `voices.md` | the digest and the character introductions: voice clips, their timing, where the English subtitles come from | verified |
| `text.md` | text drawing, control codes, fonts, EXE strings and their tables, `STATUS.BPE` names | verified |
| `engine.md` | the English text engine: memory, hooks, wider windows, subtitles over stills, cards of the opening movie, marker disc | verified by `tests/test_engine.py`, `test_build.py`, `test_speech.py`, `test_opening.py` and the tours |
| `scripts.md` | `TALK.BPE` event scripts: format, text opcodes, branch offsets, which are played here | verified |
| `graphics.md` | image formats and the graphics-text survey | verified; survey limits listed there |
| `debug.md` | the debug tool, game flow, disc check, variables and flags, saves | verified by `tools/debug/regen.py` |

Tools: `tools/disc.py` (unpack the disc), `tools/bpe.py`, `tools/tak.py`, `tools/gfx.py`, `tools/movies.py`, `tools/moviesheets.py`,
`tools/voices.py`, `tools/voicematch.py`, `tools/exedis.py` (annotated listing), `tools/exerefs.py` (who refers to an EXE address),
`tools/portmap.py` (prequel address -> this disc's), `tools/debug/charlog.lua` + `readlog.py` (log drawn text). English build:
`tools/speech.py` (subtitles), `tools/opening.py` (movie cards), `tools/pictures.py` (redrawn pictures; run it for a sheet), and the tours
`tools/debug/speechtour.py` (every subtitle, 1 to 2 min) and `tools/debug/opentour.py` (opening movie on both discs, 30 s).
