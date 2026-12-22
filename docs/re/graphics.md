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

| # | Text | Where | Notes |
|---|---|---|---|
| G1-G9 | chapter cards 第1話 to 第9話 | `WALL2` 0-8 | **reached on this disc**; the prequel's titles, its redraws can be reused |
| G10-G18 | chapter cards 第10話 to 第18話 (titles: Hishou-hen's `docs/re/graphics.md`) | `WALL2` 9-17 | not reached here (stage 10 asks for disc 1); same file, so same redraw |
| G19 | タイトル未定 ("title undecided") | `WALL2` 18-26 | placeholders; guess: never shown |
| G20 | 作戦準備 | `WALL2` 27, 28 | "mission preparation", left and right |
| G21 | バックガイナー logo + よみがえる勇者たち | `WALL1` 89 | title |
| G22 | same + 覚醒編「ガイナー転生」 | `WALL1` 94 | the prequel's title (guess: shown in the digest part) |
| G23 | same + 飛翔編「うらぎりの戦場」 | `WALL1` 95 | title |
| G24 | ビング株式会社 under VING | `WALL3` 0 | publisher card |
| G25 | 機体改造, 機体, 搭乗者, 強化項目 | `WALL3` 59 | upgrade screen: heading and three labels |
| G26 | title logo, as G23 | `MOV036` ~16-24 s | opening; fades in and out |
| G27 | staff cards (list in Hishou-hen's `docs/re/graphics.md`) | `MOV036` ~24-138 s | fade in and out over moving pictures |
| G35 | 特機 / 特警 on robots | `WALL3` 26 and others, `BTL.STR` | markings inside the art: stay Japanese (D12) |
| G37 | ガルデラント RE-99 | `EV12A` 1 | **only on this disc**: caption at the bottom left of a digest picture (`EV_ACT1/EV12A.BPE`). The prequel's scrolling caption in `MOV014` is longer: 特機隊専用輸送機 ガルデラント RE-99, there "Mobile Unit Transport Galderant RE-99" |

Already English in the digest pictures: POLICE, WILD WIND, the HUD print of the cockpits. A framed picture on the wall of `EV01A` 4 has
scribbles for a signature: scenery, not text.

Already English elsewhere: WEAPON, UNIT, PILOT, Normal, TARGET, OK, Player Turn, Enemy Turn, STAGE CLEAR, GAME OVER, BACK GUINER.
PUSH START BUTTON is a string in full-width letters, not a picture.

## Movies
STR, 320x240 (`BTL` 192x144), 15 fps, with XA sound. `MOV036` is the opening (song, no speech), `033` and `034` the two
transformations (no lettering; the prequel's notes: cries only, no words). `DATA/AMOV.BIN` holds the length in frames of
movies 1-75, u16 each (0: none). The story movies of the prequel are not here: the digest shows stills instead (`voices.md`).
