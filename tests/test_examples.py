"""Checks for the constructed example episode."""

import json
import unittest
from datetime import datetime
from pathlib import Path

EPISODE = Path(__file__).resolve().parent.parent / "data/synthetic_examples/sim-042-v2.json"


class ExampleEpisodeTest(unittest.TestCase):
    def test_measurements_have_a_unit_and_precede_the_as_of_date(self) -> None:
        episode = json.loads(EPISODE.read_text(encoding="utf-8"))
        as_of = datetime.fromisoformat(episode["as_of"])
        measurements = [o for o in episode["observations"] if o["kind"] == "measurement"]
        self.assertTrue(measurements)
        for observation in measurements:
            self.assertTrue(observation["unit"])
            self.assertLessEqual(datetime.fromisoformat(observation["observed_at"]), as_of)


if __name__ == "__main__":
    unittest.main()
