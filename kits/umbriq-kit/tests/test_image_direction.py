"""Keep the creative request separate from the local review and bridge protocol."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

from PIL import Image
from pipeline import art_direction as art, review
from scripts import team

EXAMPLES = team.ROOT / "references/examples"


class ArtTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.sheet = self.root / "study.png"
        Image.new("RGB", (16, 9)).save(self.sheet)
        self.print = EXAMPLES / "coast-print.json"
        self.edit = EXAMPLES / "coast-edit.json"

    def job(self, kind, brief, *attachments):
        with redirect_stdout(io.StringIO()):
            return team.build(kind, brief, attachments, self.root)

    def test_real_briefs_distinct_and_cached(self):
        job = self.job("art", self.print)
        other = self.job("art", EXAMPLES / "coast-model.json")
        self.assertNotEqual(job, other)
        self.assertEqual(job, self.job("art", self.print))
        prompt = review.read(job / "prompt.txt")
        data = review.get(self.print)
        self.assertIn(data["detail"], prompt)
        self.assertIn("16:9", prompt)
        self.assertNotIn(data["firstRead"], prompt)
        self.assertNotIn("JSON", prompt)
        self.assertNotIn(review.get(job / "reply-format.json")["id"], prompt)

    def test_edit_needs_base_and_protects_layout(self):
        with self.assertRaises(ValueError):
            self.job("art", self.edit)
        job = self.job("art", self.edit, self.sheet)
        prompt = review.read(job / "prompt.txt")
        self.assertIn("Change only", prompt)
        self.assertIn("Preserve", prompt)
        self.assertIn("Image 1 (study.png)", prompt)
        self.assertNotIn("Make one original", prompt)

    def test_reference_order_and_named_roles(self):
        data = review.get(self.print)
        with self.assertRaises(ValueError):
            self.job("art", self.print, self.sheet)
        second = self.sheet.with_name("ink.png")
        second.write_bytes(self.sheet.read_bytes())
        data["references"] = {"ink.png": "ink only", "study.png": "layout only"}
        brief = self.root / "new.json"
        review.put(brief, data)
        job = self.job("art", brief, self.sheet, second)
        self.assertIn("Image 2 (ink.png) guides ink only", review.read(job / "prompt.txt"))
        self.assertNotEqual(job, self.job("art", brief, second, self.sheet))
        for key in ("light", "subject", "framing", "detail", "medium"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                art.compile_brief(json.dumps(dict(data, **{key:""})), [self.sheet, second])

    def test_lint_is_advisory(self):
        phrase = "Cinematic masterpiece, breathtaking, 8K"
        self.assertTrue(art.review_text(phrase))
        self.assertFalse(art.review_text("One dark ink line curls around the handle."))
        plain = self.root / "brief.txt"
        plain.write_text(phrase)
        self.assertIn(phrase, review.read(self.job("art", plain) / "prompt.txt"))

    def test_media_return_with_unexpected_crop(self):
        job = self.job("art", self.print)
        Image.new("RGB", (90, 160)).save(job / "returns/vertical.png")
        meta = review.get(job / "job.json")
        reply = dict(id=meta["id"], summary="test", result="fixture", risks=[], media="vertical.png")
        with redirect_stdout(io.StringIO()):
            team.accept(job, reply)
        self.assertIn("framing", review.get(job / "result.json")["inspection"]["warning"])
        self.assertIsNone(art.aspect_note((1920,1080),"16:9"))

    def test_service_boundaries_and_creative_prompts(self):
        for job in ("art-direction", "art-check", "sound-plan", "sound-check", "narration-check", "watch"):
            self.assertEqual(team.JOBS[job][0], "gemini")
        self.assertNotIn("research", team.JOBS)
        self.assertEqual(team.JOBS["art"][0], "flow")
        job = self.job("score", EXAMPLES / "music.txt")
        prompt = review.read(job / "prompt.txt")
        self.assertIn("11 seconds", prompt)
        self.assertIn("bells", prompt)
        for term in ("drone", "single chord", "JSON", "risks", "provenance"):
            self.assertNotIn(term, prompt)
        self.assertTrue((job / "reply-format.json").is_file())


if __name__ == "__main__":
    unittest.main()
