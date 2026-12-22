# Skill gotchas

One line each: the skill file it belongs in, then the fact.

- `references/setup.md`: PS1 `--selfcheck` at the default 900 frames failed (Start does nothing during the VING logo); `--frames 1650` passes.
- `references/setup.md`: the GUI keyboard check can't be automated by posting WM_KEYDOWN to PCSX-Redux's unfocused window: the pad never sees it. It needs a person, or real focus.
- `scripts/doctor.py`: "hook committed" fails until the hook is in a commit, so commit `tools/hooks/` first, then run the phase 0 check.
