import json
from pathlib import Path
import shutil
import tempfile
import unittest

import demo
import video_check

ROOT = Path(__file__).resolve().parents[1]


class TestDemo(unittest.TestCase):
    def test_published_receipt(self):
        receipt = json.loads((ROOT/"preview/proof.json").read_text())
        self.assertEqual(receipt["render"]["sha256"], video_check.digest(ROOT/"preview/comparison.mp4"))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_real_conversion_and_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)/"test"
            proof = demo.build(out)
            items = proof["inputs"]
            self.assertEqual(items["source.png"]["sha256"], items["a.jpg"]["sha256"])
            self.assertEqual(items["a.jpg"]["codec_name"], "png")
            self.assertEqual(items["b.jpg"]["codec_name"], "mjpeg")
            self.assertEqual(proof["render"]["nb_frames"], "300")
            with self.assertRaises(FileExistsError):
                demo.build(out)

    def test_silent_film_is_incomplete(self):
        doc = video_check.read(ROOT/"cases/demo.json")
        result = video_check.audit(doc, ROOT/"preview/comparison.mp4")
        self.assertEqual(result["binding"], "matched")
        self.assertEqual(result["status"], "INSUFFICIENT")
        self.assertEqual([r["status"] for r in result["rows"] if r["channel"] == "screen"],
                         ["MET", "MET"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_samples_with_and_without_audio(self):
        import review
        import subprocess
        with tempfile.TemporaryDirectory() as tmp:
            doc = video_check.read(ROOT/"cases/demo.json")
            movie = ROOT/"preview/comparison.mp4"
            path = Path(tmp)
            index = review.extract(doc, movie, path/"silent")
            self.assertFalse(index["audio"])
            self.assertEqual(len(index["samples"]), 2)
            alt = path/"audio.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(movie), "-f", "lavfi", "-i",
                            "anullsrc=r=44100:cl=mono", "-t", "12", "-c:v", "copy", "-c:a", "aac",
                            str(alt)], check=True)
            with self.assertRaises(ValueError):
                review.extract(doc, alt, path/"stale")
            self.assertFalse((path/"stale").exists())
            doc["media_sha256"] = video_check.digest(alt)
            doc["claims"][0]["observations"]["speech"] = {
                "ms":[400, 1600], "media_sha256":doc["media_sha256"]}
            index = review.extract(doc, alt, path/"audio")
            self.assertEqual(len(index["samples"]), 1)
            self.assertTrue(index["samples"][0]["file"].endswith(".wav"))
