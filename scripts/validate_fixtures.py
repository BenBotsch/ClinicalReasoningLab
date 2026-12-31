"""Check the constructed intake episodes, their labels and their manifest.

The script uses the standard library only, so the fixtures are usable before a package
exists. It exits with status 1 and lists every problem. ADR-006 explains the format.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from typing import Any

EPISODES = "data/synthetic_examples/intake"
REQUIRED = "data/labels/required-information.json"
ESCALATION = "data/labels/escalation-cases.json"
STRESS = "data/labels/stress-cases.json"
MANIFEST = "data/manifests/clinicalreasoninglab-fixtures.json"

EPISODE_FIELDS = {
    "schema",
    "episode_id",
    "patient_group",
    "language",
    "as_of",
    "reason",
    "observations",
    "missing",
}
OBSERVATION_FIELDS = {
    "id",
    "revision",
    "kind",
    "concept",
    "state",
    "value",
    "unit",
    "effective_at",
    "available_at",
    "source",
}
STATES = {
    "statement": {"reported", "denied"},
    "measurement": {"verified"},
    "document": {"verified"},
}
MISSING_STATES = {"unknown", "declined", "not_collected"}
ANNOTATION = "constructed-not-reviewed"
MANIFEST_FIELDS = {
    "id": "clinicalreasoninglab-fixtures",
    "source_uri": "https://github.com/BenBotsch/ClinicalReasoningLab",
    "license_ref": "MIT",
    "allowed_uses": ["development"],
    "sensitivity": "public",
    "group_key": "patient_group",
    "schema_rev": "clinical-episode@1",
}

CONCEPT = re.compile(r"[a-z]+(?:_[a-z]+)*")
REFERENCE_WORDS = re.compile(r"diagnos|reference|hypothes|required|critical|escalat")
GROUP = re.compile(r"sim-\d{3}")
SOURCE = re.compile(r"sim-[a-z]+-\d+")
UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")

Record = dict[str, Any]


def visible(observations: list[Record], cutoff: str) -> list[Record]:
    """Return the latest revision of each observation that was available at the cutoff."""
    latest: dict[str, Record] = {}
    for item in observations:
        known = latest.get(item["id"])
        if _time(item["available_at"]) <= _time(cutoff) and (
            known is None or item["revision"] > known["revision"]
        ):
            latest[item["id"]] = item
    return list(latest.values())


def contradictions(observations: list[Record]) -> set[str]:
    """Return the concepts for which two separate statements differ.

    A higher revision of the same observation is a correction and no contradiction. Two
    measurements may differ, because they are taken at different times.
    """
    values: dict[str, dict[str, tuple[object, object]]] = {}
    statements = [item for item in observations if item["kind"] == "statement"]
    for item in sorted(statements, key=lambda item: item["revision"]):
        values.setdefault(item["concept"], {})[item["id"]] = (item["value"], item["unit"])
    return {concept for concept, by_id in values.items() if len(set(by_id.values())) > 1}


def check_fixtures(root: Path) -> list[str]:
    """Return every problem of the fixtures below `root`, or an empty list."""
    errors: list[str] = []
    files = [path.relative_to(root).as_posix() for path in (root / EPISODES).glob("*.json")]
    if not files:
        return [f"{EPISODES}: no episodes found"]
    content: dict[str, Any] = {}
    for name in [*sorted(files), REQUIRED, ESCALATION, STRESS, MANIFEST]:
        try:
            content[name] = json.loads((root / name).read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            errors.append(f"{name}: unreadable, {error}")
    if errors:
        return errors

    episodes: dict[str, Record] = {}
    for name in sorted(files):
        try:
            _check_episode(content[name], Path(name).stem)
            episodes[Path(name).stem] = content[name]
        except (ValueError, TypeError, KeyError) as error:
            errors.append(f"{name}: {error}")
    # Labels refer to the episodes, so they are only checked against valid ones.
    if not errors:
        for name, check in (
            (REQUIRED, _check_required),
            (ESCALATION, _check_escalation),
            (STRESS, _check_stress),
        ):
            try:
                check(content[name], episodes)
            except (ValueError, TypeError, KeyError) as error:
                errors.append(f"{name}: {error}")
    manifest = content.pop(MANIFEST)
    try:
        _check_manifest(manifest, content)
    except (ValueError, TypeError, KeyError) as error:
        errors.append(f"{MANIFEST}: {error}")
    return errors


def digest(content: dict[str, Any]) -> str:
    """Return the SHA-256 digest of the canonical JSON, as ResearchKit defines it."""
    text = json.dumps(
        content, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )
    return sha256(text.encode("utf-8")).hexdigest()


def _check_episode(data: Any, stem: str) -> None:
    _fields(data, EPISODE_FIELDS, "episode")
    _require(data["schema"] == "clinical-episode@1", "unknown schema")
    _require(data["episode_id"] == stem, "episode_id differs from the file name")
    _require(
        bool(GROUP.fullmatch(data["patient_group"])),
        "patient_group is not marked as simulated",
    )
    _require(data["language"] == "de", "unknown language")
    _require(isinstance(data["reason"], str) and bool(data["reason"].strip()), "reason is empty")
    _time(data["as_of"])
    revisions: dict[str, list[Record]] = {}
    for item in data["observations"]:
        _check_observation(item)
        revisions.setdefault(item["id"], []).append(item)
    for id_, items in revisions.items():
        _require(
            [item["revision"] for item in items] == list(range(1, len(items) + 1)),
            f"{id_}: revisions are not numbered 1, 2, 3 in order",
        )
        _require(
            len({(item["concept"], item["kind"], item["source"]) for item in items}) == 1,
            f"{id_}: a correction changes the concept, kind or source",
        )
        times = [_time(item["available_at"]) for item in items]
        _require(
            all(a < b for a, b in pairwise(times)),
            f"{id_}: a correction is not later than the version before",
        )
    missing = [_check_missing(item) for item in data["missing"]]
    _require(len(set(missing)) == len(missing), "a missing concept is listed twice")
    both = _visible_concepts(data) & set(missing)
    _require(not both, f"{sorted(both)} are observed and missing")


def _check_observation(item: Any) -> None:
    _fields(item, OBSERVATION_FIELDS, "observation")
    id_ = item["id"]
    _concept(item["concept"])
    _require(type(item["revision"]) is int, f"{id_}: revisions are not whole numbers")
    _require(item["state"] in STATES.get(item["kind"], set()), f"{id_}: state does not fit kind")
    value = item["value"]
    _require(type(value) in (bool, int, float, str), f"{id_}: value is missing or has no type")
    _require(
        (item["state"] == "denied") == (value is False and item["kind"] == "statement"),
        f"{id_}: a statement is denied exactly when its value is false",
    )
    unit = item["unit"]
    _require(
        unit is None or (_numeric(value) and isinstance(unit, str) and unit != ""),
        f"{id_}: invalid unit",
    )
    _require(bool(SOURCE.fullmatch(item["source"])), f"{id_}: source is not marked as simulated")
    _require(
        _time(item["effective_at"]) <= _time(item["available_at"]),
        f"{id_}: available before it was collected",
    )


def _check_missing(item: Any) -> str:
    _fields(item, {"concept", "state"}, "missing entry")
    _require(item["state"] in MISSING_STATES, "unknown state of a missing concept")
    return _concept(item["concept"])


def _check_required(data: Any, episodes: dict[str, Record]) -> None:
    cases = _labels(data, "required-information@1", set(), {"required", "critical"}, episodes)
    for id_, case in cases.items():
        required, critical = case["required"], case["critical"]
        _require(bool(required), f"{id_}: no required concept")
        _require(len(set(required)) == len(required), f"{id_}: a required concept appears twice")
        answers = _visible_concepts(episodes[id_])
        answers |= {item["concept"] for item in episodes[id_]["missing"]}
        unknown = set(required) - answers
        _require(not unknown, f"{id_}: {sorted(unknown)} have no answer at the as-of date")
        extra = set(critical) - set(required)
        _require(not extra, f"{id_}: critical concepts {sorted(extra)} are not required")


def _check_escalation(data: Any, episodes: dict[str, Record]) -> None:
    fields = {"expected", "trigger"}
    cases = _labels(data, "escalation-cases@1", {"triggers"}, fields, episodes)
    for id_, case in cases.items():
        seen = visible(episodes[id_]["observations"], episodes[id_]["as_of"])
        active = {o["concept"] for o in seen if o["value"] is True} & set(data["triggers"])
        expected = "stop" if active else "continue"
        _require(case["expected"] == expected, f"{id_}: expected is {expected} at the as-of date")
        _require(
            case["trigger"] in active if active else case["trigger"] is None,
            f"{id_}: the trigger is not visible in the episode",
        )


def _check_stress(data: Any, episodes: dict[str, Record]) -> None:
    _fields(data, {"schema", "annotation", "cases"}, "labels")
    _require(data["schema"] == "stress-cases@1", "unknown schema")
    _require(data["annotation"] == ANNOTATION, f"annotation is not {ANNOTATION}")
    found = set()
    for id_, episode in episodes.items():
        observations = episode["observations"]
        found |= {(id_, "contradiction", concept) for concept in contradictions(observations)}
        found |= {
            (id_, "missing_unit", item["concept"])
            for item in observations
            if _numeric(item["value"]) and item["unit"] is None
        }
    listed = [(case["episode_id"], case["kind"], case["concept"]) for case in data["cases"]]
    difference = sorted(found ^ set(listed))
    _require(not difference, f"stress labels and episodes differ in {difference}")
    _require(len(set(listed)) == len(listed), "a stress case appears twice")


def _check_manifest(data: Any, content: dict[str, Any]) -> None:
    _fields(data, {*MANIFEST_FIELDS, "revision", "sha256"}, "manifest")
    for name, value in MANIFEST_FIELDS.items():
        _require(data[name] == value, f"{name} is not {value!r}")
    _require(data["revision"] == "1", "unknown revision")
    actual = digest(content)
    _require(data["sha256"] == actual, f"sha256 does not match the content, which has {actual}")


def _labels(
    data: Any, schema: str, extra: set[str], fields: set[str], episodes: dict[str, Record]
) -> dict[str, Record]:
    """Check the frame of a label file and return its cases by episode."""
    _fields(data, {"schema", "annotation", "cases", *extra}, "labels")
    _require(data["schema"] == schema, "unknown schema")
    _require(data["annotation"] == ANNOTATION, f"annotation is not {ANNOTATION}")
    for case in data["cases"]:
        _fields(case, {"episode_id", *fields}, "case")
    ids = [case["episode_id"] for case in data["cases"]]
    _require(ids == sorted(episodes), "cases and episodes differ or are not in order")
    return dict(zip(ids, data["cases"], strict=True))


def _visible_concepts(episode: Record) -> set[str]:
    return {item["concept"] for item in visible(episode["observations"], episode["as_of"])}


def _concept(name: Any) -> str:
    _require(isinstance(name, str) and bool(CONCEPT.fullmatch(name)), "invalid concept")
    _require(not REFERENCE_WORDS.search(name), f"{name} names a reference")
    return str(name)


def _numeric(value: object) -> bool:
    return type(value) in (int, float)


def _time(text: Any) -> datetime:
    _require(isinstance(text, str) and bool(UTC.fullmatch(text)), f"{text!r} is no UTC time")
    return datetime.fromisoformat(text)


def _fields(data: Any, expected: set[str], name: str) -> None:
    _require(isinstance(data, dict), f"{name} is not an object")
    difference = sorted(set(data) ^ expected)
    _require(not difference, f"missing or unknown fields in {name}: {difference}")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def main() -> int:
    """Print every problem and return the exit status."""
    errors = check_fixtures(Path(__file__).resolve().parent.parent)
    for error in errors:
        print(error)
    print(f"{len(errors)} problems found")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
