# BackGuiner: Yomigaeru Yuusha-tachi - Service Disc (PS1, SLPS-01448) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `~/.claude/plugins/marketplaces/retro-translation/skills/translate-retro-game/SKILL.md`; the skill directory is what `python tools/skill.py` prints). Read it before ROM, text or QA work. One-time after clone: `git config core.hooksPath tools/hooks`.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py`        -> build/backguiner_service_en.cue (checks the dump against `rom.sha1` first; `--marker`: every line shows its id, `--qa ID=TEXT`: one line replaced)
- Fit:      `python -X utf8 tools/fit.py [ID [TEXT]]` (English against the boxes of `docs/boxes.tsv`; `tools/wrap.py ID TEXT` breaks lines)
- Check:    `python -X utf8 tools/check.py`  (disc hash + tests + lint; the pre-commit hook runs this)
- Story:    `python -X utf8 tools/story_review.py --jobs 10` (the review agent reads each chapter whose text changed, under 1 min; then `tools/phase6.py`)
- Smoke:    `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/backguiner_service_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke` (original: `python -X utf8 tools/doctor_check.py`)
- Warp:     `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/backguiner_service_en.cue --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 3600 --sheet` (scenes: `tools/debug/scenes.tsv`; all of them, saves and string viewer, about 2 min: `python -X utf8 tools/debug/regen.py`; never ask the user to play to a scene)
- Tours:    `python -X utf8 tools/debug/speechtour.py --jobs 10` (every subtitle of the digest and introductions), `python -X utf8 tools/debug/opentour.py` (opening movie against the original), `tools/debug/moviestart.py` (it starts at once, after a change of its card file); not while a build runs. Phase 7 check, builds the disc: `python -X utf8 tools/phase7.py`. Phase 8 check: `python -X utf8 tools/phase8.py`, after the QA tour of `docs/re/debug.md`
- Release:  `python -X utf8 tools/release.py --version X.Y` (build, gates, patch, zip: about 2 min; `--force` overwrites; after a change of the disc the QA tour comes first; never publish without the user). Agent playtest: `tools/debug/playstart.py`, findings in `docs/bugs.md`
- Human QA: `python -X utf8 tools/debug/humanqa.py` (background; the user plays, `humanqa.py watch` of the skill prints the reports; `--prepare` after each build)
- Clean:    `python -X utf8 "$(python tools/skill.py)/scripts/clean.py"` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original disc: `rom/BackGuiner - Yomigaeru Yuusha-tachi - Service Disc (Japan).bin/.cue`, one MODE2/2352 track (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`); `tools/disc.py` unpacks it to `work/disc/`. Emulator: this repo's own PCSX-Redux QA fork in `tools/pcsx/` (release `qa-2`, URL in its `SOURCE.txt`; gitignored), BIOS `tools/bios/scph5500.bin`; disc tools `tools/mkpsxiso/` (v2.30), `tools/armips/` (v0.11.0), `tools/xdelta3/` (v3.1.0); restore any with the skill's `fetch_emu.py --version`. Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/` (TSV; format `docs/script-format.md`, written by `tools/extract.py`, codec `tools/gametext.py`). Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.
- Sister repos on the owner's machine (read only, never edit them from here): `../backguiner-yomigaeru-yuusha-tachi-kakusei-hen-guiner-tensei-en/` (ACT.1, whose events this disc retells) and `../backguiner-yomigaeru-yuusha-tachi-hishou-hen-uragiri-no-senjou-en/` (ACT.2; this is its CD 3). Their `docs/re/`, `tools/`, `glossary.md` and `script/` are the first place to look; prove each finding on this disc before relying on it.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose: their short tool list cuts each agent's start-up context from ~43k to ~9k tokens.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Boot: an opening movie follows the VING logo (start skips it). Start opens the title menu, whose cursor starts on データロード (load), not ゲームスタート (new game).
- Never pipe `emu.py` through tail/head: redirect to a file and read its exit code.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
