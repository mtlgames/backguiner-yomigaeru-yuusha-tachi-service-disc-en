# Graphics and the graphics-text survey

`tools/gfx.py render ARCHIVE OUT` draws every image; `sheet` makes a contact sheet. `tools/movies.py` cuts the movies from the
disc, `tools/moviesheets.py` makes a contact sheet of each.

Formats: TIM, `SPR`, `BG0`, `QMP` as in both main games - verified (every image of `EV_ACT1/` renders here; the archives of
`DATA/` are Hishou-hen's files byte for byte, `archives.md`, and were all rendered in its repo).

## Survey: every Japanese element drawn as graphics
Method (2026-12-23): `DATA/`, `BTL.STR` and the three movies are byte for byte Hishou-hen's files, so its survey holds; the rows
keep its numbers (G28-G34 and G36 are in movies this disc doesn't have). New here is `EV_ACT1/`: all 182 pictures looked at on
contact sheets and read by local OCR, those with signs or lettering again at 2x. Not seen by this: lettering too small to
read on a sheet; movie text on screen for under a second.

| # | Text | Where | Notes | English |
|---|---|---|---|---|
| G1-G9 | chapter cards 第1話 to 第9話 | `WALL2` 0-8 | **reached on this disc**; the prequel's titles, its redraws can be reused | drawn: `graphics/en/WALL2_0` to `_8`, the prequel's |
| G10-G18 | chapter cards 第10話 to 第18話 (titles: Hishou-hen's `docs/re/graphics.md`) | `WALL2` 9-17 | not reached in play (stage 10 asks for disc 1), scenes `wall2_9` to `_17` show them; same file, so same redraw | drawn: `WALL2_9` to `_17` |
| G19 | タイトル未定 ("title undecided") | `WALL2` 18-26 | placeholders; guess: never shown | drawn: `WALL2_18` to `_26` |
| G20 | 作戦準備 | `WALL2` 27, 28 | "mission preparation", left and right | drawn: `WALL2_27`, `_28` |
| G21 | バックガイナー logo + よみがえる勇者たち | `WALL1` 89 | title | drawn: `WALL1_89`, the prequel's |
| G22 | same + 覚醒編「ガイナー転生」 | `WALL1` 94 | the prequel's title (guess: shown in the digest part) | drawn: `WALL1_94`, the prequel's |
| G23 | same + 飛翔編「うらぎりの戦場」 | `WALL1` 95 | title | drawn: `WALL1_95` |
| G24 | ビング株式会社 under VING | `WALL3` 0 | publisher card | composed: `redraw.publisher()` |
| G25 | 機体改造, 機体, 搭乗者, 強化項目 | `WALL3` 59 | upgrade screen: heading and three labels | composed: `redraw.upgrades()` |
| G26 | title logo, as G23 | `MOV036` ~16-24 s | opening; fades in and out | drawn: `movies/MOV036_c0` |
| G27 | staff cards (list in Hishou-hen's `docs/re/graphics.md`) | `MOV036` ~24-138 s | fade in and out over moving pictures | drawn: `movies/MOV036_c1` to `_c11` |
| G35 | 特機 / 特警 on robots | `WALL3` 26 and others, `BTL.STR` | markings inside the art: stay Japanese (D12) | kept: D12 |
| G37 | ガルデラント RE-99 | `EV12A` 1 | **only on this disc**: caption at the bottom left of a digest picture (`EV_ACT1/EV12A.BPE`). The prequel's scrolling caption in `MOV014` is longer: 特機隊専用輸送機 ガルデラント RE-99, there "Mobile Unit Transport Galderant RE-99" | composed: `redraw.galderant()` |

English column (phase 6; `tools/phase6.py` checks it): *drawn* = file in `graphics/en/`, lettering only, made by `tools/redraw.py` or
`tools/movtext.py`; *composed* = drawn over the picture of the player's disc when the build runs, never committed. `tools/pictures.py` puts them into the
archives, the engine draws the cards into the movie (`engine.md`). The cards of `MOV036`: frames, fades and places in `movies/cards.tsv`,
measured on the decoded movie. They stand on moving pictures, so only the strokes of the Japanese are filled, from the
pixels beside them: the logo row by row, the staff's from the two nearest (`_jp.png` = strokes). The logo's strokes are the outline of `WALL1` 95, which stands on the same pixels; its
English has an alpha channel. `tools/phase6.py` fails when orange of the Japanese logo lasts outside strokes and English. The staff
cards have no such test (white can also be the drawing); they were looked at on the preview `work/gfx/movie_cards.png`.

The logo's fades (frames 221-250 and 304-339, straight lines; `movtext.py --measure` prints measured/used strength): the logo is too
large to fill while the English is faint, the ship behind it would be torn into streaks. There it is taken out of the mixture:
`(frame - k * logo) / (1 - k)` on the pixels of `WALL1` 95, k = strength. `logo` is the logo **as the movie shows it**, the mean of
the frames at full strength (`movtext.look()`; 11665 pixels): `WALL1` 95 itself has other levels and leaves coloured outlines.
From k = 0.35 to 0.65 this blends over to the fill (`UNMIX`), as noise grows with 1 / (1 - k). `phase6.py` tests every frame of
the fades for torn picture and Japanese left. The staff's thin lettering is taken out below half strength too, with an opacity per pixel (it is white). The engine does the same as
`movtext.shown()`, but fills nothing that the English covers wholly; `look()` is made when the build runs, never committed.

Already English in the digest pictures: POLICE, WILD WIND, the HUD print of the cockpits. A framed picture on the wall of `EV01A` 4 has
scribbles for a signature: scenery, not text.

Already English elsewhere: WEAPON, UNIT, PILOT, Normal, TARGET, OK, Player Turn, Enemy Turn, STAGE CLEAR, GAME OVER, BACK GUINER.
PUSH START BUTTON is a string in full-width letters, not a picture.

## Movies
STR, 320x240 (`BTL` 192x144), 15 fps, with XA sound. `MOV036` is the opening (song, no speech), `033` and `034` the two
transformations (no lettering; the prequel's notes: cries only, no words). `DATA/AMOV.BIN` holds the length in frames of
movies 1-75, u16 each (0: none). The story movies of the prequel are not here: the digest shows stills instead (`voices.md`).
