# Back Guiner: Yomigaeru Yuusha-tachi - Service Disc English translation

Unofficial English fan translation of the **Service Disc of Back Guiner: Yomigaeru Yuusha-tachi** (PlayStation, SLPS-01448,
Ving, 1998): the source text and tools that build the patch. It is disc 3 of *Hishou-hen "Uragiri no Senjou"*, in English
*Back Guiner: The Heroes Reborn - Soaring Chapter "Battlefield of Betrayal"*. The disc retells the first game, the Awakening
Chapter: voiced scenes, then its nine stages with the full story. It also holds the character introductions.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese disc.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
or memory card helps most.

## Translation status

| Part | Status |
|---|---|
| Story, adventure mode, battle dialogue | Translated |
| Menus, help texts, units, weapons, profiles, system messages | Translated |
| Voiced scenes of the digest, character introductions | English subtitles |
| Opening movie | Title and staff cards translated |
| Title screen, logos, chapter cards | Translated (signs and markings inside the art stay Japanese) |
| Songs | Not subtitled |
| Voices | Japanese |

Tested in PCSX-Redux with a Japanese BIOS: all nine stages, the digest, the introductions and the menus were played by AI
playtesters, the stages one by one with a cheat that shortens the battles. Not tested on a real console.

Known issues: the subtitles of the character introductions and the readings of a few staff names were made by ear or are best
guesses. The opening movie starts 2 seconds later than the original's, its logo fades in a little less smoothly, and small smears
show where Japanese lettering stood on moving pictures. See also [Issues](../../issues).

**Changing discs:** after stage 9 the game offers to save, then asks for disc 1. Save, then start again with disc 1 and load that
save. Changing discs without a restart works too, but each disc's patch brings the subtitles for its own voiced scenes and movies
only, so they would be missing until the next restart.

## The disc it needs

| Disc (Japan), one MODE2/2352 track | Size | CRC32 | SHA-1 |
|---|---|---|---|
| Service Disc | 562,951,200 bytes | `D6E6A75D` | `2036bd26e0544693567ef00a5b92a0cdb28fd6ff` |

Memory card saves of the Japanese version work with the patch. Savestates don't: they hold the old text and code, so start
from a fresh boot.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `movies/`, `graphics/` | Subtitles and movie cards; the redrawn pictures. |
| `glossary.md` | Binding names, terms and style rules. |
| `build.py`, `tools/` | Python build chain: extract, insert, lint, emulator QA, release. |
| `tests/` | Tests (those that need the disc skip when it is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched disc

Needs Python 3.12+ and your own dump of the Japanese disc.

```sh
git clone https://github.com/mtlgames/backguiner-yomigaeru-yuusha-tachi-service-disc-en
cd backguiner-yomigaeru-yuusha-tachi-service-disc-en
pip install unicorn numpy pillow capstone
# copy the disc (.bin and .cue) to rom/, named as in rom.sha1; the build refuses any other dump
python -X utf8 build.py                                # -> build/backguiner_service_en.cue
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is Ving's and is included only so
the translation can be checked against it. Back Guiner is (c) 1998 Ving; this project is not affiliated with them.
Do not share patched ROMs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
