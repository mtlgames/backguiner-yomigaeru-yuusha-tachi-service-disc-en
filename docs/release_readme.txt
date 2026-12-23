Back Guiner: The Heroes Reborn - Soaring Chapter "Battlefield of Betrayal", Disc 3: Service Disc (PlayStation)
English translation patch v{VERSION}
========================================================================================

Unofficial fan translation of the service disc (SLPS-01448) that came with "BackGuiner: Yomigaeru Yuusha-tachi -
Hishou-hen - Uragiri no Senjou" (バックガイナー よみがえる勇者たち 飛翔編「裏切りの戦場」), a story-driven strategy
game by Ving, 1998. The disc retells the first game, the Awakening Chapter: voiced scenes, then its nine stages with the
full story. It also holds the character introductions.

This zip holds only a patch and this file. No game data is included, and patched discs are not distributed: you need
your own dump of the Japanese disc.

The disc it applies to
  One MODE2/2352 track.
{BASE}

The patched disc
{PATCHED}

How to patch
  1. Check that your .bin file matches the first set of hashes. Other dumps don't work.
  2. Apply BackGuiner_Service_EN_v{VERSION}.xdelta to it with xdelta3 or a program built on it, such as Delta Patcher.
     On the command line:
       xdelta3 -d -B 562951200 -s "original disc.bin" BackGuiner_Service_EN_v{VERSION}.xdelta "Back Guiner Service Disc (English).bin"
  3. Beside the patched .bin, make a text file with the same name and the ending .cue:
       FILE "Back Guiner Service Disc (English).bin" BINARY
         TRACK 01 MODE2/2352
           INDEX 01 00:00:00
  4. Open the .cue in your emulator and start the game.

Playing
  - Start from a fresh boot, not from a savestate: savestates of the Japanese disc or of another version of the patch
    hold old text and code. Memory card saves of the Japanese version work.
  - Circle confirms, cross cancels. On the battlefield, cross on an empty tile opens the system menu (save, settings,
    end turn).
  - New Game, third line ("Play the Awakening Chapter Digest") is what this disc plays. The first two lines start the
    Soaring Chapter itself and ask for its disc 1.
  - After stage 9 the game offers to save, then asks for disc 1. Save, then start the console again with disc 1 and load
    that save. The same goes the other way: play the digest by starting from this disc.
    Changing discs without a restart works too, but then the voiced scenes and movies have no English subtitles until
    the next restart: each disc's patch brings the subtitles for its own.
  - PCSX-Redux doesn't take a new disc while the game waits for one ("There is no disc"), with the Japanese discs either.

Tested in PCSX-Redux with a Japanese BIOS (SCPH-5500): all nine stages, the digest, the introductions and the menus
were played by AI playtesters, the stages one by one with a cheat that shortens the battles. Not tested on a real console.

Translation status
  Story, adventure mode, battles .. translated
  Menus, help, names, weapons ..... translated
  Voiced scenes, introductions .... English subtitles
  Opening movie ................... cards and staff names translated
  Title, chapter cards, logos ..... translated
  Songs ........................... not subtitled
  Voices .......................... Japanese

Known issues
  - The opening movie starts 2 seconds later than the original's, its title logo fades in a little less smoothly, and
    small smears show where Japanese lettering stood on moving pictures.
  - The subtitles of the character introductions, and the readings of a few staff names, were made by ear or are best guesses.
  - Signs and markings that are part of the art stay Japanese.
  Report bugs at
  https://github.com/mtlgames/backguiner-yomigaeru-yuusha-tachi-service-disc-en/issues
  A memory card or savestate helps most.

Credits
  Translation, hacking and tools: minhnhattonthat.
  Made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
  Pictures drawn with Abril Fatface, Russo One and Liberation Sans (SIL Open Font License 1.1).
  Back Guiner is (c) 1998 Ving. This project is not affiliated with them.
