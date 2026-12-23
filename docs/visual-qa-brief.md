# Visual-QA reviewer brief - Back Guiner, Service Disc

You review contact sheets from the English build of the Back Guiner Service Disc (PlayStation, 1998) and give each one a
verdict. Read-only on everything except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- `glossary.md`: the binding names (search it, don't read it whole).

## Judge
Every row of a sheet is one screen, twice: **the English build on the left, the original Japanese game on the right**.
Japanese on the right is expected and never an issue. The yellow line above a row names the string or scene.
Look at every row, and read the English letter by letter. An `issue` is any of these on the LEFT:
- Japanese still visible;
- text overflowing its window or column, clipped by a frame, touching the next column, or running off the screen;
- text off-centre where the original centres it;
- garbage, wrong or missing letters, a strike or stray pixels across letters, leftovers of an earlier text;
- a word split over two lines, or a page that ends in the middle of a sentence where the original's page does not;
- a window that is empty where the original has text (a row of dots in the original is dots in English too);
- a cursor or icon over a letter, two choices joined on one line, a name plate that doesn't fit its name;
- a number, name or label that is gone or at the wrong place compared with the original;
- English that is wrong: a typo, broken grammar, a meaning that contradicts the Japanese beside it, a name that differs
  from the glossary.

A defect that repeats across rows or sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor" or
"nit" is never a reason for `ok`.

Not a bug, `ok`:
- Sheets `text/`: strings shown one after another by a debug viewer on a black background. Lines are split over windows
  and pages differently from the Japanese on purpose. Menu strings and names (`exe:`, `sta`) stand there in a generic window,
  not in their real one, so `%d` and `%s` are printed as they are, and a window much too big, a missing second column, or a
  line that wraps there is no bug. Judge only their letters, spelling and meaning. The game prints `%%` as one `%`.
- Windows and name plates wider than the original's: widened for English.
- A "..." line whose window shows dots; text still typing out; a cursor mid-blink; a fade; an animation or a walking
  unit caught at another moment than the original's (scene `room8`: the lift's door slides, its red mark is the original's); a random damage number or hit that differs.
- **Subtitles** of the digest (at the bottom) and the character introductions (at the top): they have no counterpart in the
  original, which has only speech. White bold letters with a dark edge, without a box, are the style. The right side of the
  `speech/` sheets is a machine transcription of the speech in our own letters: it can have mishearings. Judge if the
  English can be read, fits, is good English and doesn't contradict what is said.
- Scenes `wall..` are single pictures of the survey on a black screen; `upgrade_..` is the upgrade screen of part two,
  started without a game behind it (0 modules, a picture may be missing on both sides).
- **Opening movie:** title logo and staff cards are drawn in English in place of the Japanese, on the moving picture. A frame at
  the start or end of a card is faded on purpose. Judge leftovers of Japanese strokes, streaks and fringes: an issue when
  a piece of a Japanese character can be recognised or a spot draws the eye in a moving picture; a slightly soft or speckled
  patch where the Japanese stood is accepted (D22). So are, on the logo card (movie frames 221-339), short level smears in the
  gaps between and just around the English letters, and faint traces on a moving picture while a card fades in or out (under a second). English lettering has to
  be right and readable on every card. English lettering
  of the original stays as it is. The two sides may be up to a second apart.
- Made-up saves with the longest names and extreme numbers, so units, pilots and stats that make no sense together are
  meant. If the original's screen breaks in the same way, it is the game's own. If the two sides show different screens:
  `issue`, "screens differ".
- Emblems painted on robots (特機, 特警) and the scroll in the dojo (武) stay Japanese (D12). The scribbled signature on a
  framed picture in the digest is scenery.
- The developers' menus, scripts 120 and 121, stay Japanese (D19).
- Rulings in `docs/decisions.md`, `docs/polish.md` and `script/glossary_ok.txt` (names shortened because the column holds no more):
  search all three for the id or word before you call wording an issue. Among them:
  "Ground Soldier" for 陸自隊員 in the pilot column (the full name is wider than the column);
  save titles and slots say only "Awakening", "Soaring", "Final" (D15); `054:14cb` has Shizuku's name on the plate where the
  original has Shin's (D14); titles of chapters 10-18 are shortened to fit (D17).
- Bars of HP, SYNCHRO, BURNING and EXP pulse between dark and bright on both discs: another shade is no bug.
- Capital labels the original has in English (HP, UNIT, PILOT, WEAPON, Normal, TARGET, Player Turn...).

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which row, which text, what is wrong).
