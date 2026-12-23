# Skill gotchas

One line each: the skill file it belongs in, then the fact.

- `references/setup.md`: PS1 `--selfcheck` at the default 900 frames failed (Start does nothing during the VING logo); `--frames 1650` passes.
- `references/setup.md`: the GUI keyboard check can't be automated by posting WM_KEYDOWN to PCSX-Redux's unfocused window: the pad never sees it. It needs a person, or real focus.
- `references/pipeline.md` §Recon: before any reverse engineering of a multi-disc or sister release, hash every file against the sisters' unpacked discs (same size first, then SHA-1; 1 second for 560 MB): here the executable and all of `DATA/` were already documented elsewhere.
- `references/translation.md` §Voiced FMV: voice clips that reuse movie sound can be proven by normalised cross-correlation (2.1 kHz mono, 6 s parts, one FFT per movie): 45 s for 36 minutes against 34 movies, and it gives the time offset for the subtitles (`tools/voicematch.py`).
- `references/platform-ps1.md`: `CV/*.XA` as 2336-byte sectors: write one channel's sectors behind a sync header and `ffmpeg -f psxstr` decodes it (`tools/voices.py`).
- `references/emulator-qa.md` §Debug tool: a sister game's warp ports in one session when its addresses are matched by code first (`tools/portmap.py`); check the free RAM and heap ring again on the new disc without the warp loaded (`tools/debug/freeram.lua`), in a battle too, not only at boot.
- `references/pipeline.md` §Identity build: the identity test proves nothing about growth. Build one disc with the executable padded and every archive entry shifted (`tools/debug/grown.py`), run some 16 warp scenes on it (11 s) and compare the shots with the original's.
- `references/pipeline.md` §Identity build: Gage's BPE packer in Python runs twice as fast, byte-exact, with a dict for his hash probing and `bytearray` searches for the best pair (`tools/bpe.py`; the sister repos have the slow one).
- `references/pipeline.md` §Extract: compare the extractor's ids with the string viewer's own list, both ways. A scan that walks from zero to zero skipped 16 texts that stand right behind a jump table (no zero between them) or have no Japanese letter.
- `references/translation.md`: name plates the original forgot to change: compare each line's portrait number with its plate, majority vote per portrait; 1776 lines gave 16 to read and one real slip.
- `scripts/doctor.py`: "hook committed" fails until the hook is in a commit, so commit `tools/hooks/` first, then run the phase 0 check.
- `references/pipeline.md` §Marker: before trusting a width gate with no English in it, lay the finished translation of a sister game over the strings with the same Japanese (in memory, matched by text) and tour 30 scenes: 2 minutes gave four place names, a chapter title and a save slot that were too narrow, which the marker text had not shown.
- `references/pipeline.md` §Marker: a marker label wider than its box wraps and can scroll the other lines away (labels of three skills in 36 px); that is the marker, not the engine. Check with `fit.py ID TEXT` before looking for a bug.
- `references/pipeline.md` §Marker: a sheen or cursor effect that runs over a selected menu line breaks an exact pixel match of the id; allow a few extra bright pixels in scene shots only.
- `references/emulator-qa.md` §Debug tool: flag numbers in a ported scene list are the sister game's; compare such a scene's shot with the plain one (goal7 and goal7_child were the same picture for three phases).
- `references/platform-ps1.md`: a memory chunk that looks free in battle can be the target of a whole-archive load elsewhere (here the digest's stills over two chunks). Look for loads into the chunk pointer, not only at what is in it.
- template `.gitignore`: `tools/*/` also hides `tools/asm/`, so a new engine source is silently left out of the commit. Look for it in `git status` before the first engine commit; the template should carry `!tools/asm/`.
