# The script files

`tools/extract.py` writes `script/` from the disc and keeps English that is already there (by id; it stops if the
Japanese of a translated row would change). `tests/test_extract.py` proves that the Japanese column encodes back to the
original bytes and that no text is left out. The codec is `tools/gametext.py`. Format, codes and box names are the
prequel's (Kakusei-hen), so its English can be taken over by matching the `jp` column.

| File | Rows | Content |
|---|---|---|
| `script/talk/NNN.tsv` (53) | 2684 | event script NNN (the game's number, file index + 1): messages, captions, choices, objectives |
| `script/speakers.tsv` | 44 | speaker names; each stands for every op 59 with that name (1928) |
| `script/exe.tsv` | 600 | menus, battle quotes, profiles, memory card, forecast, event and character lists |
| `script/status.tsv` | 320 | unit, pilot and weapon names |
| `script/keep_jp.txt` | 43 | ids that stay Japanese with the reason: the developers' menus 120, 121 |

Columns, tab-separated, no quoting: `id`, `box`, `speaker`, `en`, `jp`. `jp` is last because a file-edit tool drops the
tab of an empty last column. Ids: `054:02fe` = script and offset of the instruction in the original file,
`exe:013640` = address, `sta1:012` = table and record, `spk:03`. `tools/debug/view.py` takes the same ids.
**Offsets and addresses are not the prequel's**: the same line can have another id there.

`box` is the window or column the string is drawn in. The names are given by the code or table that uses the string
(`extract.BOXES`); phase 5 measures them into `docs/boxes.tsv`. New beside the prequel's: `config_head`, `start_menu`,
`start_help`, `wait_prompt`, `item_pop`, `intro_name` (script 46), `upgrade` and `upgrade_head` (script 110).

`speaker` of EXE lines comes from the game's own tables (`docs/re/text.md` §Who says a line). Where the original forgot to
change the name plate, `extract.MISSED_NAMES` has the right speaker (D14). In a row whose speaker is a group (`雫＆絵里`) they
speak together.

## Codes in the text
Everything in `[...]` is a code; all other characters are what the player sees. Commas, `#`, `$`, `&` and the like are
written as they are: the encoder adds the game's escape.

| Code | Game | Meaning |
|---|---|---|
| `[n]` | `@` | new line |
| `[wait]` | `_` | waits for the button; ends a message |
| `[pause]` | `,` | waits half a second or for a button |
| `[clear]` `[home]` `[cr]` `[cleareol]` `[clearline]` | `$C $R $A $K $L` | clear the window, move the pen, clear part of a line |
| `[c:X]` | `#X` | text colour 0-F; `[c:F]` is the usual one; `[c:%c]` is filled in by the code |
| `[type:X]` `[bg:X]` `[ink2:X]` | `$TX $BX $SX` | typing sound, background colour, second glyph colour |
| `[cell16]` `[cell12]` | `$[` `$]` | new in this game: the window's cell becomes 16 or 12 px wide |
| `[half]` `[/half]` | `[` `]` | spaces are 8 px wide in between |
| `[wide]` `[/wide]` | `{` `}` | digits are drawn full-width in between |
| `[f1000]` `[/f1000]` | `<` `>` | flag 0x1000, use not known |
| `[&]` | `&` | escape before a character that needs none (`[&]%%` = a drawn %) |
| `[lb]` `[rb]` | `&[` `&]` | a drawn square bracket |
| `[1D]` | that byte | any other byte: glyphs such as the arrows 1C and 1D |

`%d`, `%s`, `%-40s` are printf fields: keep them, in the same order.

The codec also knows the codes of the prequel's English engine (`[vwf]`, `[mono]`, `[x:N]`, `[str:N]`). They do nothing here
until phase 5 brings that engine over; the original text has none of them.

What to keep from the Japanese when a string is a piece of a screen:
- `[n]` at the start or end: the next piece starts there. A prompt that ends in `[n]  ` is followed by its choices.
- Spaces at the start or end: they make room for a cursor or join a number.
- `の攻撃` (`exe:06CB68`) follows the attacker's name; `%s獲得` and `%sで回復` follow an item's; `メモリーカード差込口１` is followed
  by one of the lines that start with `の` or `に`.
