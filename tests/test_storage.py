import json
import unittest
from pathlib import Path


class StorageAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.games = json.loads((root / "storage.json").read_bytes())["games"]

    def test_multidisc_and_collections_use_only_the_selected_media(self):
        blue = self.games["blue-dragon"]
        self.assertEqual(sum(disc["size"]["bytes"] for disc in blue["components"]), blue["media"]["bytes"])
        lost = self.games["lost-odyssey"]["variants"]
        self.assertEqual(lost[0]["media"]["bytes"] * 4, lost[1]["media"]["bytes"])
        for game_id in ("pikmin-pikmin-2", "grand-theft-auto-liberty-city-stories-vice-city-stories",
                        "golden-sun-golden-sun-the-lost-age"):
            first, second, both = [variant["media"]["bytes"] for variant in self.games[game_id]["variants"]]
            self.assertEqual(first + second, both)

    def test_regions_and_representations_stay_distinct(self):
        ascension = self.games["god-of-war-ascension"]
        usa, eu, uk, folder = ascension["variants"]
        self.assertGreater(usa["media"]["bytes"], eu["media"]["bytes"])
        self.assertGreater(eu["media"]["bytes"], uk["media"]["bytes"])
        self.assertIsNone(folder["media"])
        self.assertNotIn("installed", ascension)

    def test_update_and_dlc_are_not_folded_into_the_game_size(self):
        unleashed = self.games["sonic-unleashed"]
        self.assertEqual(unleashed["media"]["bytes"], 7_835_492_352)
        self.assertEqual(unleashed["components"][0]["size"]["bytes"], 3_158_016)
        self.assertEqual(unleashed["preparation"]["value"], 6)
        self.assertEqual(unleashed["options"][0]["preparation"]["value"], 10)
        self.assertEqual(self.games["infamous-second-son"]["components"][0]["kind"], "included_update")

    def test_unknown_and_preliminary_data_do_not_become_measured_bytes(self):
        self.assertNotIn("media", self.games["gran-turismo-7"])
        self.assertEqual(self.games["god-of-war-iii-remastered"]["confidence"], "low")
        self.assertEqual(self.games["donkey-kong-bananza"]["media"]["retail_reference"], True)
        self.assertNotIn("bytes", self.games["donkey-kong-bananza"]["media"])
