# Discs, archives, compression, memory

"The prequel" is Kakusei-hen (ACT.1), "Hishou-hen" is ACT.2, whose third disc this is. These notes began as the ones of the
Hishou-hen repo and hold here because the files are the same; what was tested again on this disc names a test of this
repo. `tools/portmap.py` finds where any prequel address lies here.

## The disc - verified (`tests/test_sister.py`)
- **`SLPS_014.48` is Hishou-hen's `SLPS_014.46` byte for byte, and so are all 27 files of `DATA/`**, scripts and names
  included. `CV001`-`CV029` and `CV031` are Hishou-hen's, `CV030` is the prequel's; `MOV033`, `034`, `036` and `BTL.STR` are Hishou-hen's.
- **Only on this disc:** `EV_ACT1/` (29 archives of digest pictures, `graphics.md`), `CV033`, `034`, `040`, `041` (`voices.md`),
  `DISK.ID` (`バックガイナー ACT.2 CD 3`) and `SYSTEM.CNF`.
- **The three discs are swapped while the game runs**, and the executable in memory is then the one of the disc that was booted:
  after stage 9 this one asks for disc 1, and Hishou-hen's discs ask for this one (digest, events of stages 1-9). So
  the English executable has to work with the `DATA/` of the other patched discs and the other way round: buffer
  sizes, text codes, archive layout (D11). Tables of the disc check: `debug.md`.
- `tools/disc.py` unpacks the disc to `work/disc/tree`.
- No padding file here, and none is needed: files may grow (next section).

## Rebuilding the disc - verified (`tests/test_identity_disc.py`)
`disc.pack()` runs `mkpsxiso` on the unpacked tree; with no edits the image equals the dump. **Files may grow and move:** the
game opens every file by name. `tools/debug/grown.py` writes a disc whose executable is 0x4000 bytes longer, so that all other
files sit at new sectors, with every entry of `TALK.BPE` and `EV_ACT1/` at a new offset. 16 scenes on it (2026-12-23: title,
opening, digest, introductions, story, battle, `mov36`) all started and showed the original's pictures; the title and the
battles differ only by the moment of the shot. Voice and battle-movie reads followed too: the start sectors the game keeps
(`CV` files at 8006F430 + 4 * number, `BTL.STR` at 800818B4) were the new ones. Sound itself was not listened to.

| File | Holds |
|---|---|
| `TALK.BPE` | event scripts: all story text (`scripts.md`) |
| `STATUS.BPE` | unit, pilot and weapon records with names (`text.md`) |
| `PARTS.BPE` | 0: 8x8 font, 1: 12x12 font, 2: 12x12 symbols, 3: small sprites |
| `BG`, `WALL0-3`, `WALL5`, `FACE`, `SPR0-4`, `EFF0-2`, `PILOT`, `MAP`, `ADV` (`.BPE`) | images (`graphics.md`); `WALL5` is new |
| `BGM.PAC`, `SE0-2.PAC` | sequences and sounds, uncompressed entries |
| `CV/*.XA` | voice clips (`voices.md`) |
| `AMOV.BIN`, `BTL.BIN` | tables, no text |

No other file has text: every entry of `DATA/` was unpacked and searched for kana runs; the only hits outside `TALK` and
`STATUS` are pixels (`WALL0`, `3`, `5`).

## Archive and compression - verified
As in the prequel: `u32 count, u32 file size, count * (u32 offset, u32 size)`; `FACE.BPE` with an id in front; `WALL1`
entries 0-58 are archives themselves. Entries start at multiples of 0x800, or of 4 in `EV_ACT1/` and eight files of `DATA/`
(`SMALL` in `tests/test_identity.py`). `BPEver@` byte-pair blocks: all 1398 expand to the size in their header, and
`bpe.compress()` gives back every one byte for byte, as `bpe.pack()` does the 54 archives (`tests/test_identity.py`).
`TALK.BPE` has 127 entries, the most its table read can hold.

## Memory - verified by reading the code
- EXE loads at 80010000, size 0x5D000. Startup (8004B8CC) clears the BSS 8006CBB0-800963E0. $gp is 8006C86C.
- The heap runs from 800963E0 to the stack below 80200000. The game takes one 0x140000-byte block (80021B84) and cuts it
  into five 0x40000-byte chunks, chunk pointers at 8007D7A8.

| Buffer | Chunk | Size | Pointer |
|---|---|---|---|
| script A, script B (`TALK` entries) | 0 | 0x5000 each | 8006CE08, 8006CE0C |
| 8x8 font | 0 | 0x800 | 8006CDF4 |
| 12x12 font | 1 | 0x1E3B0 | 8006CE1C |
| symbols | 1 | 0x69C | 8006CD34 |

- **The largest script is 0x46FB bytes, so English will not fit 0x5000.** Unlike the prequel, chunk 0 is nearly full
  (0x3EF70 used). In a battle chunk 2 uses only 0x16B40, but that is not free space: 80020D0C loads a whole `EV_ACT1/` archive
  of the digest from chunk 2's start over chunks 2 and 3, at most 0x70804 of their 0x80000 bytes. So only 0xF7FC bytes are free.
  The English build moves 0x5800 of them to chunk 0 (sizes in the table at 800676F4, in KB) for two script buffers of 0x7C00
  (`engine.md`). About 0x29000 bytes of heap above the block are unused as well; the text engine lives there.
- While the opening movie plays, chunks 2 and 3 are free; the English build keeps its cards there (new file `ZMOV/CARDS.BIN`, `engine.md`).

## Free space in the EXE - candidates, not proven
Zero runs: 8006AD3D (0x106B bytes), 8006C138 (0x420). They lie among data tables. New RAM (above) is the better route.
