"""Published coverage must match implemented types and recorded evidence."""

import json
import re
from pathlib import Path

from app.schemas import EntityType

ROOT = Path(__file__).resolve().parents[2]
CATALOGUE = json.loads((ROOT / "docs/identifier-coverage.json").read_text(encoding="utf-8"))
ROWS = CATALOGUE["identifiers"]
METRICS = (ROOT / "docs/metrics.txt").read_text(encoding="utf-8")


def test_every_entity_type_has_exactly_one_measured_covered_row() -> None:
    covered = [row for row in ROWS if row["current_coverage"] == "covered"]
    assert len({row["id"] for row in ROWS}) == len(ROWS)
    assert len(covered) == len(EntityType)
    assert {row["entity_type"] for row in covered} == {entity.value for entity in EntityType}
    for row in covered:
        evidence = row["measured_accuracy"]
        assert evidence["source"] == "docs/metrics.txt"
        assert evidence["row"] == row["entity_type"]
        match = re.search(
            rf"^{re.escape(evidence['row'])}\s+(\d+)\s+(\d+)\s+(\d+)\s+"
            r"([\d.]+)%\s+\[([^]]+)\]\s+([\d.]+)%\s+\[([^]]+)\]",
            METRICS, re.MULTILINE,
        )
        assert match is not None, row["id"]
        gold, found, tp, precision, precision_ci, recall, recall_ci = match.groups()
        assert [evidence[key] for key in ("gold", "found", "true_positive")] == [int(gold), int(found), int(tp)]
        assert evidence["precision_percent"] == float(precision)
        assert evidence["recall_percent"] == float(recall)
        assert evidence["precision_ci"] == precision_ci
        assert evidence["recall_ci"] == recall_ci


def test_unmeasured_and_unverified_entries_do_not_claim_evidence() -> None:
    for row in ROWS:
        assert row["current_coverage"] in {"covered", "not covered", "planned"}
        if row["current_coverage"] != "covered":
            assert row["measured_accuracy"] == "not measured", row["id"]
            assert row["entity_type"] is None, row["id"]
        if row["format_status"] == "unverified":
            assert row["source_url"] == row["date_verified"] == "", row["id"]
        else:
            assert row["format_status"] == "verified"
            assert row["source_url"].startswith("https://")
            assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["date_verified"])


def test_markdown_accuracy_has_a_metrics_source_on_every_numeric_row() -> None:
    document = (ROOT / "docs/nigerian-identifiers.md").read_text(encoding="utf-8")
    for line in document.splitlines():
        if line.startswith("| ") and re.search(r"\d+(?:\.\d+)?%", line):
            assert "[metrics.txt](metrics.txt)" in line
    assert "not lite-mode accuracy measurements" in document
    assert "not an independent audit" in document
