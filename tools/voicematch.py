"""Where the digest's voice clips come from in the prequel's movies, so its timed subtitles can be taken over.

    python -X utf8 tools/voicematch.py [CV033_00 ...]     default: every work/voice/CV033_*.wav and CV034_*.wav

Writes work/voice/match.tsv: clip, start s, movie, start s there, correlation. Each STEP seconds of a clip are searched in
all of the prequel's movies (work/mov/*.wav in its repo; read only). A correlation near 1 is the same recording; under
MIN is no match (the row says so): that part is new or mixed differently, and has to be transcribed.
"""
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from numpy import fft

ROOT = Path(__file__).resolve().parents[1]
PREQUEL = ROOT.parent / "backguiner-yomigaeru-yuusha-tachi-kakusei-hen-guiner-tensei-en"
VOICE = ROOT / "work/voice"
RATE, STEP, MIN = 2100, 6, 0.5
N = STEP * RATE
WORKERS, BATCH = 3, 8  # small transforms, few at a time: about 100 MB in all


def load(path: Path) -> np.ndarray:
    """Mono sound at RATE."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, "<i2").astype(np.float32)


def search(film: np.ndarray, parts: np.ndarray) -> list[tuple[float, float]]:
    """For each part (unit energy, or all zero): best normalised correlation in the film, and where (s)."""
    size = 1 << (len(film) + N).bit_length()
    spectrum = fft.rfft(film, size)
    energy = np.concatenate([[0.0], np.cumsum(film.astype(np.float64) ** 2)])
    power = np.sqrt(np.maximum(energy[N:] - energy[:-N], 1e6)).astype(np.float32)
    found = []
    for k in range(0, len(parts), BATCH):
        corr = fft.irfft(spectrum * np.conj(fft.rfft(parts[k:k + BATCH], size)), size)[:, :len(power)] / power
        best = corr.argmax(axis=1)
        found += [(float(c[b]), b / RATE) for c, b in zip(corr, best)]
    return found


def main() -> int:
    clips = [VOICE / f"{n}.wav" for n in sys.argv[1:]] or sorted(VOICE.glob("CV03[34]_*.wav"))
    films = sorted((PREQUEL / "work/mov").glob("MOV*.wav"))
    if not clips or not films:
        print("no clips (tools/voices.py CV033 CV034) or no movie sound in the prequel's repo")
        return 1
    with ThreadPoolExecutor(WORKERS) as pool:
        sound = dict(zip(clips + films, pool.map(load, clips + films)))
        jobs = [(c, t) for c in clips for t in range(0, len(sound[c]) // RATE - STEP + 1, STEP)]
        parts = np.stack([sound[c][t * RATE:t * RATE + N] for c, t in jobs])
        norm = np.sqrt((parts.astype(np.float64) ** 2).sum(axis=1))
        silent = norm < 1000
        parts = (parts / np.maximum(norm, 1000)[:, None]).astype(np.float32)
        films = [f for f in films if len(sound[f]) > N]
        per_film = list(pool.map(lambda f: search(sound[f], parts), films))
    good = 0
    with open(VOICE / "match.tsv", "w", encoding="utf-8", newline="\n") as out:
        out.write("clip\tstart\tmovie\tmovie_start\tcorrelation\n")
        for j, (clip, t) in enumerate(jobs):
            (score, at), film = max((row[j], f.stem) for row, f in zip(per_film, films))
            good += score >= MIN
            name = "silence" if silent[j] else film if score >= MIN else "none"
            out.write(f"{clip.stem}\t{t}\t{name}\t{at:.2f}\t{score:.2f}\n")
    print(f"{good} of {len(jobs)} parts of {STEP} s found in the prequel's movies")
    return 0


if __name__ == "__main__":
    sys.exit(main())
