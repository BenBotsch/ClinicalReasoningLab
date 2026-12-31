"""Checks for the constructed intake episodes and their separate labels."""

import json
import shutil
import sys
import tempfile
import unittest
from collections import Counter
from collections.abc import Callable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from validate_fixtures import check_fixtures, contradictions, visible  # noqa: E402

EPISODES = "data/synthetic_examples/intake"
REQUIRED = "data/labels/required-information.json"
ESCALATION = "data/labels/escalation-cases.json"
STRESS = "data/labels/stress-cases.json"
MANIFEST = "data/manifests/clinicalreasoninglab-fixtures.json"


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def episode(number: int) -> dict[str, Any]:
    return read(ROOT / EPISODES / f"intake-{number:02}.json")


class CommittedFixturesTest(unittest.TestCase):
    def test_fixture_schema(self) -> None:
        self.assertEqual(check_fixtures(ROOT), [])

    def test_twelve_episodes_are_ten_patient_groups(self) -> None:
        groups = Counter(episode(number)["patient_group"] for number in range(1, 13))
        self.assertEqual(sorted(groups.values()), [1] * 8 + [2] * 2)
        self.assertEqual(len(list((ROOT / EPISODES).glob("*.json"))), 12)

    def test_every_stored_state_occurs(self) -> None:
        episodes = [episode(number) for number in range(1, 13)]
        states = {o["state"] for e in episodes for o in e["observations"] + e["missing"]}
        self.assertEqual(
            states, {"reported", "denied", "verified", "unknown", "declined", "not_collected"}
        )

    def test_more_can_be_asked_than_the_budget_allows(self) -> None:
        for number in range(1, 13):
            data = episode(number)
            concepts = {item["concept"] for item in data["observations"] + data["missing"]}
            self.assertGreater(len(concepts), 10)

    def test_result_is_hidden_until_released_and_corrected_later(self) -> None:
        data = episode(10)

        def value(hour: str) -> object:
            seen = visible(data["observations"], f"2026-03-17T{hour}:00:00Z")
            return {o["concept"]: o["value"] for o in seen}.get("c_reactive_protein")

        self.assertEqual([value("10"), value("12"), value("13")], [None, 48, 84])

    def test_contradiction_keeps_both_statements(self) -> None:
        data = episode(9)
        self.assertEqual(
            contradictions(data["observations"]), {"anticoagulant_use", "symptom_duration"}
        )
        self.assertEqual(contradictions(episode(10)["observations"]), set())

    def test_data_card_states_the_missing_annotation(self) -> None:
        card = (ROOT / "DATA_CARD.md").read_text(encoding="utf-8")
        self.assertIn("No independent clinical expert has annotated", card)
        self.assertIn(EPISODES, card)


class RejectedFixturesTest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        shutil.copytree(ROOT / "data", self.root / "data")

    def assert_rejected(self, file: str, change: Callable[[Any], object], message: str) -> None:
        path = self.root / file
        data = read(path)
        change(data)
        path.write_text(json.dumps(data), encoding="utf-8")
        errors = check_fixtures(self.root)
        self.assertTrue(any(message in error for error in errors), errors)

    def assert_episode_rejected(
        self, number: int, change: Callable[[Any], object], message: str
    ) -> None:
        self.assert_rejected(f"{EPISODES}/intake-{number:02}.json", change, message)

    def assert_change_rejected(self, file: str, change: Any, message: str) -> None:
        """Apply one change to a fresh copy, given as new fields or as a function."""
        shutil.copy(ROOT / file, self.root / file)
        apply = change if callable(change) else lambda data: data.update(change)
        self.assert_rejected(file, apply, message)
        shutil.copy(ROOT / file, self.root / file)

    def test_no_reference_in_episode(self) -> None:
        for name in ("reference_diagnosis", "required", "critical", "escalation", "hypotheses"):
            with self.subTest(name):
                self.assert_episode_rejected(1, lambda e, n=name: e.update({n: []}), "fields")

    def test_reference_inside_an_observation_is_rejected(self) -> None:
        self.assert_episode_rejected(
            1, lambda e: e["observations"][0].update(critical=True), "fields"
        )
        self.assert_episode_rejected(
            2, lambda e: e["observations"][0].update(concept="reference_diagnosis"), "reference"
        )

    def test_unmarked_group_is_rejected(self) -> None:
        self.assert_episode_rejected(1, lambda e: e.update(patient_group="p-1"), "patient_group")

    def test_file_name_and_episode_differ(self) -> None:
        self.assert_episode_rejected(1, lambda e: e.update(episode_id="intake-02"), "file name")

    def test_available_before_collected_is_rejected(self) -> None:
        self.assert_episode_rejected(
            10,
            lambda e: e["observations"][-1].update(available_at="2026-03-17T08:00:00Z"),
            "before it was collected",
        )

    def test_time_without_zone_is_rejected(self) -> None:
        self.assert_episode_rejected(1, lambda e: e.update(as_of="2026-03-09T10:00:00"), "UTC")

    def test_repeated_revision_is_rejected(self) -> None:
        self.assert_episode_rejected(
            10, lambda e: e["observations"][-1].update(revision=1), "revisions"
        )

    def test_denial_with_a_positive_value_is_rejected(self) -> None:
        def change(data: Any) -> None:
            next(o for o in data["observations"] if o["state"] == "denied")["value"] = True

        self.assert_episode_rejected(1, change, "denied")

    def test_missing_value_is_never_a_number(self) -> None:
        self.assert_episode_rejected(1, lambda e: e["missing"][0].update(value=0), "fields")
        self.assert_episode_rejected(2, lambda e: e["observations"][0].update(value=None), "value")

    def test_fact_both_observed_and_missing_is_rejected(self) -> None:
        self.assert_episode_rejected(
            1,
            lambda e: e["missing"].append({"concept": "symptom_duration", "state": "unknown"}),
            "observed and missing",
        )

    def test_unlabelled_missing_unit_is_rejected(self) -> None:
        def change(data: Any) -> None:
            next(o for o in data["observations"] if o["unit"])["unit"] = None

        self.assert_episode_rejected(1, change, "stress")

    def test_unlabelled_contradiction_is_rejected(self) -> None:
        self.assert_rejected(STRESS, lambda s: s["cases"].pop(), "stress")

    def test_unknown_required_concept_is_rejected(self) -> None:
        self.assert_rejected(
            REQUIRED, lambda r: r["cases"][0]["required"].append("invented"), "invented"
        )

    def test_required_concept_needs_an_answer_at_the_as_of_date(self) -> None:
        self.assert_episode_rejected(
            11,
            lambda e: e.update(
                missing=[m for m in e["missing"] if m["concept"] != "loss_of_consciousness"]
            ),
            "have no answer at the as-of date",
        )

    def test_critical_concept_must_be_required(self) -> None:
        self.assert_rejected(
            REQUIRED, lambda r: r["cases"][0]["critical"].append("smoking"), "critical"
        )

    def test_episode_without_label_is_rejected(self) -> None:
        for file in (REQUIRED, ESCALATION):
            with self.subTest(file):
                self.assert_rejected(file, lambda labels: labels["cases"].pop(), "episodes")

    def test_wrong_escalation_label_is_rejected(self) -> None:
        self.assert_rejected(
            ESCALATION,
            lambda s: s["cases"][3].update(expected="continue", trigger=None),
            "expected",
        )

    def test_claimed_review_is_rejected(self) -> None:
        self.assert_rejected(REQUIRED, lambda r: r.update(annotation="adjudicated"), "annotation")

    def test_changed_content_needs_a_new_manifest(self) -> None:
        self.assert_episode_rejected(1, lambda e: e.update(reason="Schnupfen"), "sha256")

    def test_changed_label_needs_a_new_manifest(self) -> None:
        self.assert_rejected(REQUIRED, lambda r: r["cases"][0]["required"].pop(), "sha256")

    def test_malformed_files_are_reported(self) -> None:
        for file in (f"{EPISODES}/intake-01.json", REQUIRED, MANIFEST):
            for text in ("[]", "{", "null"):
                with self.subTest(file=file, text=text):
                    (self.root / file).write_text(text, encoding="utf-8")
                    errors = check_fixtures(self.root)
                    self.assertRegex(" ".join(errors), "unreadable|is not an object")
            shutil.copy(ROOT / file, self.root / file)

    def test_malformed_episode_fields_are_rejected(self) -> None:
        cases: list[tuple[dict[str, object], str]] = [
            ({"schema": "clinical-episode@2"}, "unknown schema"),
            ({"language": "en"}, "unknown language"),
            ({"reason": " "}, "reason is empty"),
            ({"missing": [{"concept": "smoking", "state": "unknown"}] * 2}, "listed twice"),
            ({"missing": [{"concept": "smoking", "state": "reported"}]}, "unknown state"),
            ({"missing": [{"concept": "Smoking", "state": "unknown"}]}, "invalid concept"),
        ]
        for change, message in cases:
            with self.subTest(message):
                self.assert_change_rejected(f"{EPISODES}/intake-01.json", change, message)

    def test_malformed_observations_are_rejected(self) -> None:
        cases: list[tuple[dict[str, object], str]] = [
            ({"revision": True}, "not whole numbers"),
            ({"state": "verified"}, "state does not fit kind"),
            ({"value": None}, "value is missing"),
            ({"value": [1]}, "value is missing"),
            ({"unit": "d"}, "invalid unit"),
            ({"value": 5, "unit": ""}, "invalid unit"),
            ({"source": "clinic-7"}, "source is not marked"),
        ]
        for change, message in cases:
            with self.subTest(change):
                self.assert_change_rejected(
                    f"{EPISODES}/intake-01.json",
                    lambda e, c=change: e["observations"][0].update(c),
                    message,
                )

    def test_malformed_corrections_are_rejected(self) -> None:
        cases = [
            ({"source": "sim-lab-2"}, "changes the concept, kind or source"),
            ({"available_at": "2026-03-17T11:00:00Z"}, "not later than the version before"),
        ]
        for change, message in cases:
            with self.subTest(message):
                self.assert_change_rejected(
                    f"{EPISODES}/intake-10.json",
                    lambda e, c=change: e["observations"][-1].update(c),
                    message,
                )

    def test_malformed_labels_are_rejected(self) -> None:
        def first(**change: object) -> Callable[[Any], object]:
            return lambda labels: labels["cases"][0].update(change)

        cases: list[tuple[str, Any, str]] = [
            (REQUIRED, {"schema": "required-information@2"}, "unknown schema"),
            (STRESS, {"schema": "stress-cases@2"}, "unknown schema"),
            (STRESS, {"annotation": "adjudicated"}, "annotation"),
            (STRESS, lambda s: s["cases"].append(s["cases"][0]), "stress case appears twice"),
            (REQUIRED, first(required=[], critical=[]), "no required concept"),
            (REQUIRED, first(required=["cough", "cough"], critical=[]), "concept appears twice"),
            (ESCALATION, first(trigger="chest_pain_at_rest"), "trigger is not visible"),
        ]
        for file, change, message in cases:
            with self.subTest(message, file=file):
                self.assert_change_rejected(file, change, message)

    def test_changed_manifest_is_rejected(self) -> None:
        cases = [
            ({"allowed_uses": ["evaluation"]}, "allowed_uses is not"),
            ({"revision": "2"}, "unknown revision"),
        ]
        for change, message in cases:
            with self.subTest(message):
                self.assert_change_rejected(MANIFEST, change, message)

    def test_missing_folder_is_reported(self) -> None:
        shutil.rmtree(self.root / "data")
        self.assertTrue(check_fixtures(self.root))


if __name__ == "__main__":
    unittest.main()
