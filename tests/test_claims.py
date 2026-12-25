import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import video_check as vc

ROOT = Path(__file__).resolve().parents[1]


class ClaimTests(unittest.TestCase):
    def setUp(self):
        self.doc = vc.read(ROOT / "cases/cap.json")
        self.claim = self.doc["claims"][0]
        self.rows = self.claim["observations"]
        for obs in self.rows.values():
            obs.update(reviewed=True, fields=self.claim["source"]["fields"].copy(),
                       observer="synthetic test oracle")
        self.speech = self.rows["speech"]

    def status(self):
        return vc.audit(self.doc)["status"]

    def test_verified_synthetic_control(self):
        self.assertEqual(self.status(), "MET")

    def test_mutations(self):
        for key, value in [("value", 600000000), ("kind", "cash_received"),
                           ("currency", "CNY"), ("period", "one_year")]:
            with self.subTest(key=key):
                self.rows["screen"]["fields"] = dict(self.claim["source"]["fields"], **{key: value})
                self.assertEqual(self.status(), "REJECTED")

    def test_missing_currency_is_not_filled_by_screen(self):
        self.speech["fields"]["currency"] = None
        self.assertEqual(self.status(), "INSUFFICIENT")

    def test_retained_caption_cannot_replace_listening(self):
        self.rows["speech"] = self.rows["caption"]
        self.assertEqual(self.status(), "INSUFFICIENT")

    def test_missing_channel(self):
        del self.rows["screen"]
        self.assertEqual(self.status(), "INSUFFICIENT")

    def test_wrong_number_in_stale_render_is_inconclusive(self):
        self.speech["media_sha256"] = "f"*64
        self.speech["fields"]["value"] = 1
        self.assertEqual(self.status(), "INSUFFICIENT")

    def test_wrong_number_in_asr_is_only_a_lead(self):
        self.speech.update(method="asr")
        self.speech["fields"]["value"] = 10
        self.assertEqual(self.status(), "INSUFFICIENT")

    def test_reliable_contradiction_precedes_gap_elsewhere(self):
        del self.rows["screen"]
        self.speech["fields"]["kind"] = "invoice"
        self.assertEqual(self.status(), "REJECTED")

    def test_outside_timeline(self):
        self.speech["ms"] = [20000, 45000]
        self.assertEqual(self.status(), "INSUFFICIENT")

    def test_invalid_source_and_empty_policy(self):
        for name, val in [("source", {}), ("required", {})]:
            doc = copy.deepcopy(self.doc)
            doc["claims"][0][name] = val
            with self.assertRaises(ValueError):
                vc.audit(doc)

    def test_dupes(self):
        with self.assertRaises(ValueError):
            json.loads('{"currency":"USD","currency":"USD"}', object_pairs_hook=vc.unique)
        self.doc["claims"].append(self.claim)
        with self.assertRaises(ValueError):
            vc.audit(self.doc)

    def test_file_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp)/"render.bin"
            f.write_bytes(b"one")
            self.doc["media_sha256"] = vc.digest(f)
            for obs in self.rows.values():
                obs["media_sha256"] = self.doc["media_sha256"]
            self.assertEqual(vc.audit(self.doc, f)["status"], "MET")
            f.write_bytes(b"two")
            self.assertEqual(vc.audit(self.doc, f)["status"], "INSUFFICIENT")

    def test_changed_policy_is_not_a_win(self):
        other = copy.deepcopy(self.doc)
        other["claims"][0]["required"]["speech"].remove("currency")
        with self.assertRaises(ValueError):
            vc.compare(self.doc, other)

    def test_replay_pair(self):
        a, b = (vc.read(ROOT/f"cases/purchase-{v}.json") for v in "ab")
        result = vc.compare(a, b)
        self.assertEqual([result["before"], result["after"]], ["INSUFFICIENT"]*2)
        self.assertEqual([c["after"]["status"] for c in result["changes"]
                          if c["after"]["channel"] == "caption"], ["MET", "MET"])

    def test_zero_and_positive_are_both_unjustified(self):
        for value in ("paid", "zero"):
            doc = vc.read(ROOT/"cases/purchase-b.json")
            row = doc["claims"][1]["observations"]["caption"]
            row["fields"]["payment"] = value
            self.assertEqual(vc.audit(doc)["status"], "REJECTED")

    def test_cli_incomplete(self):
        p = subprocess.run([sys.executable, str(ROOT/"video_check.py"), str(ROOT/"cases/cap.json")],
                           capture_output=True)
        self.assertEqual(p.returncode, 3)
        self.assertEqual(json.loads(p.stdout)["binding"], "replay")
