"""A choice stands behind its question in the same window of three lines: with too many lines the game scrolls the first away."""
import re
import sys
import unittest
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1] / "tools"))
import extract  # noqa: E402
import font  # noqa: E402

LINES, WIDTH = 3, 288


def width(text: str) -> int:
    glyphs = font.glyphs()
    return sum(glyphs[c][0] for c in re.sub(r"\[[^\]]*\]", "", text))


class ChoiceTest(unittest.TestCase):
    def test_question_and_options_fit_one_window(self):
        before, seen = None, 0
        for sid, row in extract.load().items():
            if row["box"] == "choice" and row["en"]:
                question = re.split(r"\[clear\]|\[wait\]", before["en"])[-1].split("[n]")
                options = row["en"].split("[n]")
                with self.subTest(sid):
                    self.assertLessEqual(len(question) - 1 + len(options), LINES)
                    self.assertLessEqual(width(question[-1]) + max(map(width, options)), WIDTH)
                seen += 1
            before = row
        self.assertGreater(seen, 70)


if __name__ == "__main__":
    unittest.main()
