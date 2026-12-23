# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state. `tools/release.py` needs every line ticked.

## 2026-12-24 agent playtest of the release candidate
Eleven playtesters (`docs/playtester-brief.md`) on the disc of phase 8 (sha1 f11c15543b7e): one per chapter 1 to 9 with `tools/debug/cheat.lua`
(starts: `tools/debug/playstart.py`), one for the digest's voiced scenes and stage 1 by hand, one for the title and options menus. No freeze, no
place to get stuck, no garbage. The fixes are in the disc of v1.0 (sha1 162c141077d0). Sessions and reports: `work/playtest/rc1/c1` to `c9`, `cdigest`, `cmenus`.

### Text and layout
- [x] cmenus 0009-0012, 0026: Options, Events, an event of another disc: the box only said "Disc 1", its first line had scrolled away. Fixed: "Please insert Back Guiner,[n]Soaring Chapter, Disc 1" (`exe:0102C0`), Hishou-hen's wording (D11). This box is 224 px and 2 lines, the one measured before 288 and 3: new scene `events_disc`, width gate narrowed. The code's other calls that draw text and that no tour had reached were looked through: memory card messages, all in the 288 px window (seen with an unformatted card), and no second box of another size.
- [x] c5 0068: "Galderant" a pixel lower than the "RE-99" beside it. Fixed (`tools/redraw.py`).
- [x] Visual review of the fixed disc: the light behind "Load Data" in the title menu ended right after the text but began 14 px before it. Fixed: 84 px wide, as in Hishou-hen's patch (`exe:0130FC`; the options menu, 72 px, is a box group of its own now).
- [x] cmenus 0003: a trace of the Japanese in the fade of the opening's last credit. Ruled: D22.
- [x] c8 0049: Natsumi's portrait touches the last letters of "Special Police HQ, Natsumi Midorikawa's Room". Ruled: readable, the prequel's patch has the same.

### Wording
All of these are the prequel's finished text, word for word; none is an error, so they stay the same on both discs (D11).
- [x] c2 0013 `CV033_05:03` "That's right. You are a cruel one, Shin."; c2 0022 `002:0361` "till she gets back".
- [x] c3 0064 `CV033_09:02`, `:03` two questions in a row; c3 0057 `exe:01143C` "This much is nothing to worry about."; c3 0032 "Rigolz attacks!".
- [x] c4 0085 `CV033_12:03` "overstepping yourself"; c4 0007 `030:2e89` "talks so large".
- [x] c8 0026 "I leave the rest to you, Shin-kun."; c8 0058 `032:053d` "had us themselves"; c8 0093 `008:13ac` "fall back to here".
- [x] c9 0069 `059:3422` "Yashiro knows already.": 矢代は知っているわね can be said to her or about her.
- [x] cdigest 0090 `030:086c` "Natsumi's Hospital"; cmenus 0022 `CV034_00:07` "What an incredible... She's even got Kaname-san beat!": the Japanese breaks off there too.
- [x] cmenus 0044: the first two help texts of New Game have no full stops, the third has. Kept: the game's menu texts have none, the third is three sentences.

### Looked at, not bugs
- Allies hitting their own side at the end of stage 1 (c1, cdigest): the cheat had already killed the scripted target.
- No results screen after a stage, 1100 frames of still picture before some voiced scenes, "No Data" in a slot until "Saved" is closed: the game's own.
