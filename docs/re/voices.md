# The digest and the character introductions: voice without text

The parts only this disc can play. Both are speech over pictures with **no text on screen**, so both need subtitles drawn
by us: done, `engine.md` "Subtitles over stills". Tools: `tools/voices.py` (cuts the clips, `--list`), `tools/voicematch.py` (finds them in the prequel's movies).

## The digest - verified (`tests/test_formats.py`; the first scene and stage 1 after it seen in the game)
`TALK` file index 42 (the game's number 43). Entry 01 is the prologue (`OP`), 02 plays `EV01A`, `B` and `C`, 05-1D play one archive
of `EV_ACT1/` each, in the order of their names: 29 archives, 29 clips. 1E plays nothing. The stories call them (`05 2B entry`): scripts
29-32, 53, 58, and 110 for the prologue (39, a developers' script by the look of it, too).

| Op | In the digest |
|---|---|
| 5E path | opens the picture archive; 5E alone closes it |
| 45 target | where start skips to; 45 0 ends that |
| 4C xa, channel, s, 1/100 s, s, 1/100 s | plays a voice clip from one time to another (all start at 0); 4C alone stops it |
| 43 n | n = 0: sets the frame counter 800818A8 to 0, right after the clip starts. n < 0: waits until the counter has reached -n (`F89E` = 1890 = 31.5 s at 60 a second). The last wait of the first scene is 9390 = 156.5 s, the clip's own length |
| 38 .. n | shows picture n of the archive (guess from its place between the waits) |

Handler of 43: 8002ACA0, wait routine 8002C0EC (listing read). So subtitle times can be given as values of the counter
800818A8.

**29 clips, 36 minutes of speech, all of it already subtitled in English by us.** Verified by correlating the sound: 348 of 350
six-second parts were found in the prequel's movies, the other two are silence. Every clip starts where its movie starts
(offset 0.00 s) except `CV033`/3, which is `MOV003` from 160.73 s on. The movies' subtitles are in the prequel's
`movies/subs.tsv`, timed, with the Japanese.

| Clips | Movies |
|---|---|
| `CV033` 0, 1, 2 | `MOV001`, `002`, `003` |
| `CV033` 3 | `MOV003` from 160.73 s (correlation 0.76-0.95: mixed a little differently) |
| `CV033` 4-15 | `MOV005`-`016`, in order |
| `CV034` 0-12 | `MOV017`-`029`, in order (the last clip: 0.85 and up, mixed a little differently) |

## Character introductions - verified (all 26 started in the game, scenes `intro_01`-`intro_1a`)
Options, third line (キャラ紹介). `TALK` file index 45: 26 characters; up to three speak, their names are the only text (op 1C). Clips
`CV040` 0-15 and `CV041` 0-4: 21 different ones, about 7 minutes, some used for several characters. They are new recordings, on
no other disc. The Japanese in `movies/subs.tsv` (103 lines) is a machine transcription of the sound (Whisper, `tools/voice_whisper.py`),
translated in phase 6: **unverified, no one has checked it by ear**. The text is coherent and names match the glossary.
Entries 04, 0D, 0E, 10 and 11 play the first one's clip (`CV040` 0) with its names over picture 508: the game's own data, not a warp
error. They look like unfinished entries (guess); one subtitle track covers all six.

## XA files - verified
2336-byte sectors: file, channel, submode, coding, then the same four again. Up to 16 channels interleaved, coding 05 =
stereo, 18.9 kHz: one sector is 0.1067 s. In the four new files each channel is one clip.

| File | Holds | Where from |
|---|---|---|
| `CV001`-`CV029` | battle voices; their quotes are text in the EXE | Hishou-hen's files |
| `CV030` | story voices of stages 1-9 | the prequel's file; the lines are text in the scripts |
| `CV031` | story voices of Hishou-hen | its file; not reached from this disc |
| `CV033`, `CV034` | the digest | only here |
| `CV040`, `CV041` | the introductions | only here |
