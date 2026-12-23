# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

D1-D9 come from the owner's standing answers for unattended runs (harness prompt, 2026-12-23).

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-23 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western name order (given name first). |
| D2 | 2026-12-23 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-23 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-23 | Abbreviations | engine work first (default), abbreviate | Skill default: full names and terms, engine work before shortening. |
| D5 | 2026-12-23 | Graphics text left in Japanese | none (default), list | None: translate all of it (titles, menus, banners, cards). Keep the Japanese logo only if it has no official English version. |
| D6 | 2026-12-23 | Specs and plans | need approval, pre-approved | Pre-approved; keep going through every checkpoint. |
| D7 | 2026-12-23 | Existing saves or states | any the user has | None provided; build the debug tool as usual. |
| D8 | 2026-12-23 | Review agent | agent[:model[:effort]] | `claude:claude-opus-5-6:high`, through the skill's `scripts/review_agent.py` (harness setting). |
| D9 | 2026-12-23 | Publishing | - | Commit and push to main. Never run `gh release create`, never change the repo's visibility: the run ends at a built and verified release zip. |
| D10 | 2026-12-23 | Names shared with the two main games (pre-approved) | decide again, follow the sister repos | Follow the glossary of our Kakusei-hen translation (and Hishou-hen's for its new names), so all discs read as one story. Change a spelling only if this disc shows an official one, and note it here. |
| D11 | 2026-12-23 | The executable and `DATA/` are Hishou-hen's files, and the discs are swapped while the game runs (pre-approved) | our own engine and text; the same as the Hishou-hen patch | The same: start from the prequel's build chain as that repo does, take its English for shared text wherever it exists, keep buffer sizes, text codes and archive layout compatible, and test the swap both ways with its patched disc 1 before the release. If that build doesn't exist by then, say so in the README. |
| D12 | 2026-12-23 | Markings inside the art (survey row G35: 特機/特警 on robots) (pre-approved) | redraw, keep | Kept, as in both main games (Hishou-hen D12, Kakusei-hen D16): scenery, not information. |
| D13 | 2026-12-23 | The digest and the character introductions are speech with no text on screen (pre-approved) | leave, subtitle | English subtitles in the style of the prequel's movies. The digest's lines and times come from the prequel's `movies/subs.tsv` (same recordings); the introductions are transcribed here. |
| D14 | 2026-12-23 | `054:14cb`: Shizuku speaks (her portrait, her words) under Shin's name plate, an original slip (pre-approved) | keep, fix | Fixed, as in the prequel (its D28): `extract.MISSED_NAMES` has the speaker, the build adds the missing name. |
| D15 | 2026-12-23 | Names of the three chapters in saves (pre-approved) | full names, short | Running text and menus say "Awakening Chapter", "Soaring Chapter", "Final Chapter". Save titles and save slots say only "Awakening", "Soaring", "Final": the console's title field holds 32 characters, the slot 142 px, and `exe:06C9E4`, `exe:06C9EC` and `exe:0126B4` serve both. The slot leaves out "Back Guiner". |
| D16 | 2026-12-23 | New names of part two (pre-approved) | - | In `glossary.md` "Part 2", the first of our repos to need them; Hishou-hen's patch should take them from here (D11). Lieutenant Colonel Kanda is "Colonel Kanda" when addressed, his first name 真人 is read Masato (guess: no recording says it). 改 in machine names is "Kai" (Baisch Kai): "Custom" doesn't fit. Hio is the planet ヒオウ. |
| D17 | 2026-12-23 | Chapter titles 10-18 (pre-approved) | literal, to fit | One wording for the card and the list (136 px). 壊滅! 空自基地 is "The Fall of an Air Base!", 激闘! 民間空港 "Fierce Airport Battle!": the literal ones are too long. |
| D18 | 2026-12-23 | Staff cards and logo in the opening movie (pre-approved) | cover with a band as in the prequel, fill the strokes | Fill the strokes: the lettering stands on moving pictures, where a band would hide them. English in the same places, white with a dark edge. Staff names as the prequel's opening spells them in English. |
| D19 | 2026-12-23 | The developers' menus 120 and 121 (43 texts) (pre-approved) | translate, keep | Kept in Japanese (`script/keep_jp.txt`), an exception to D5: no player ever sees them. |
| D20 | 2026-12-23 | Where the subtitles of the stills live and stand (pre-approved) | in the executable, behind the script that plays them; at the bottom everywhere | Behind the scripts 43 and 46, so the executable stays the same as Hishou-hen's patch can use (D11). The digest's stand at the bottom, the introductions' at the top: their portraits and names are at the bottom. |
| D21 | 2026-12-23 | How the opening movie gets its English cards (pre-approved) | encode the movie again, draw them while it plays | Draw them while it plays, from a new file `ZMOV/CARDS.BIN`: no loss of quality and no footage in the patch, except one small averaged picture of the Japanese logo that is needed to take it out. The logo's two fades (66 frames, 4.4 seconds) run at about 11 instead of 15 frames per second; sound and length stay right. The movie starts 2 seconds later. Accepted, listed in `docs/status.md`. |
