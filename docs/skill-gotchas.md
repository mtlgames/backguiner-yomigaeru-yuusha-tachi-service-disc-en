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
