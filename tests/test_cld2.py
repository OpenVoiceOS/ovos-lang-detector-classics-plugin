"""Pycld2Detector answers with the config it gets, or with none."""
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

UNKNOWN = ("Unknown", "un", 0, 0.0)
# answers of pycld2 0.42
PYCLD2_ANSWERS = {
    "era uma vez um assistente de voz":
        (True, 34, (("PORTUGUESE", "pt", 97, 1148.0), UNKNOWN, UNKNOWN)),
    "ok": (False, 4, (UNKNOWN, UNKNOWN, UNKNOWN)),
}

try:
    import pycld2
except ImportError:  # an optional extra, which the CI does not install
    pycld2 = SimpleNamespace(
        detect=lambda text, hintLanguage=None: PYCLD2_ANSWERS[text])
    sys.modules["pycld2"] = pycld2

from ovos_lang_detector_classics_plugin import VotingLangDetectPlugin
from ovos_lang_detector_classics_plugin.neon_cld2 import Pycld2Detector

PORTUGUESE = "era uma vez um assistente de voz"


class TestPycld2Detector(unittest.TestCase):

    def test_detects_without_config(self):
        self.assertEqual(Pycld2Detector().detect(PORTUGUESE), "pt")
        self.assertEqual(Pycld2Detector().detect_probs(PORTUGUESE), {"pt": 0.97})

    def test_unknown_text_gives_the_default_language(self):
        self.assertEqual(Pycld2Detector().detect("ok"), "en-US")
        self.assertEqual(Pycld2Detector({"lang": "pt-PT"}).detect("ok"), "pt-PT")
        self.assertEqual(Pycld2Detector().detect_probs("ok"), {})

    def test_the_hint_needs_boost(self):
        for config, hint in (({}, None),
                             ({"hint_lang": "it"}, None),
                             ({"boost": True, "hint_lang": "it"}, "it"),
                             ({"boost": True, "lang": "pt"}, "pt")):
            for method in ("detect", "detect_probs"):
                with self.subTest(config=config, method=method), \
                        patch.object(pycld2, "detect",
                                     return_value=PYCLD2_ANSWERS[PORTUGUESE]) as cld2:
                    getattr(Pycld2Detector(config), method)(PORTUGUESE)
                    cld2.assert_called_once_with(PORTUGUESE, hintLanguage=hint)

    def test_the_voter_counts_cld2(self):
        weights = {"ovos-lang-detector-plugin-cld2": 0.8}
        with patch("ovos_lang_detector_classics_plugin.load_lang_detect_plugin",
                   return_value=Pycld2Detector):
            voter = VotingLangDetectPlugin({"weights": weights})
        self.assertAlmostEqual(voter.detect_probs(PORTUGUESE)["pt"], 0.776)


if __name__ == "__main__":
    unittest.main()
