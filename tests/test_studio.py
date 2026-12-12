"""Local integration tests, using generated inputs only."""
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

import cv2
import numpy as np
from pptx import Presentation
from pptx.util import Inches

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/slide-template-studio/scripts"))
import deck
import frames


def demo(path):
    pres = Presentation()
    for n in range(2):
        slide = pres.slides.add_slide(pres.slide_layouts[6])
        for index, text in enumerate(["Tiêu đề", "Bước một", "Bước hai", "Kết luận"]):
            box = slide.shapes.add_textbox(Inches(1), Inches(1 + index), Inches(6), Inches(.7))
            box.text = f"{n+1}. {text}"
    pres.save(path)


class StudioTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.src = self.folder / "draft.pptx"
        self.fx = self.folder / "effects.pptx"
        demo(self.src)

    def test_fade_and_copy(self):
        plan = {"slides": [{"page": 2, "auto": [{"id": 2, "delay": 150}],
                            "clicks": [[3, {"id": 4, "duration": 500}]], "transition": "fade"}]}
        with ZipFile(self.src) as z:
            deck.apply(z, plan, self.fx)
            with ZipFile(self.fx) as ref:
                self.assertEqual(z.read(deck.slides(z)[0]), ref.read(deck.slides(ref)[0]))
                page = deck.inspect(ref)["slides"][1]
                self.assertEqual([x["type"] for x in page["effects"]], ["withEffect", "clickEffect", "withEffect"])
                self.assertEqual(page["effects"][0]["delay"], "150")
                self.assertIn("500", page["effects"][2]["durations"])
                self.assertEqual(page["transitions"][0]["types"], ["fade"])
                copied = self.folder / "copied.pptx"
                mapping = {"page": 1, "from": 2, "map": {"2": 3, "3": 4, "4": 5}, "copy_transition": True}
                deck.apply(z, {"slides": [mapping]}, copied, ref)
                with ZipFile(copied) as result:
                    deck.validate(result)
                    data = deck.inspect(result)["slides"][0]
                    self.assertEqual([e["targets"] for e in data["effects"]], [["3"], ["4"], ["5"]])
                    self.assertEqual(data["transitions"], page["transitions"])
                self.assertEqual(Presentation(copied).slides[0].shapes[0].text, "1. Tiêu đề")
                del mapping["map"]["4"]
                with self.assertRaisesRegex(ValueError, "Missing mapping"):
                    deck.apply(z, {"slides": [mapping]}, self.folder / "bad.pptx", ref)

    def test_reject_invalid_plan(self):
        with ZipFile(self.src) as z:
            for ids in ([2, 2], [99], [{"id": 2, "delay": -1}]):
                with self.assertRaises(ValueError):
                    deck.apply(z, {"slides": [{"page": 1, "auto": ids}]}, self.fx)
            self.assertFalse(self.fx.exists())
            with self.assertRaises(FileExistsError):
                deck.apply(z, {"slides": [{"page": 1, "auto": [2]}]}, self.src)

    def test_video(self):
        import csv
        video = self.folder / "demo.avi"
        writer = cv2.VideoWriter(str(video), cv2.VideoWriter_fourcc(*"MJPG"), 10, (320, 180))
        self.assertTrue(writer.isOpened())
        for i in range(30):
            writer.write(np.full((180, 320, 3), 255 if i >= 10 else 0, np.uint8))
        writer.release()
        out = self.folder / "sample"
        frames.sample(video, out, start=.2, end=3, rate=5)
        with (out / "frames.csv").open(encoding="utf-8") as f:
            log = list(csv.DictReader(f))
        self.assertEqual(len(log), 14)
        self.assertEqual(float(log[4]["seconds_est"]), 1.0)
        self.assertGreater(float(log[4]["mean_abs_change"]), 245)
        self.assertEqual(len(list(out.glob("*.png"))), 2)


if __name__ == "__main__":
    unittest.main()
