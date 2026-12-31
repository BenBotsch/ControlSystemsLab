"""Checks for the reference scripts and example records taken from the guide."""

import json
import sqlite3
import subprocess
import sys
import unittest
from datetime import datetime
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def read_json(name: str) -> dict:
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


class ExampleTest(unittest.TestCase):
    def test_reference_scripts_pass_their_assertions(self) -> None:
        for name in ("pi_loop.py", "check_artifact.py"):
            with self.subTest(script=name):
                subprocess.run([sys.executable, str(EXAMPLES / name)], check=True)

    def test_records_are_valid_json(self) -> None:
        for path in EXAMPLES.glob("*.json"):
            with self.subTest(record=path.name):
                read_json(path.name)

    def test_trace_matches_the_described_episode(self) -> None:
        trace = read_json("trace-e01.json")
        occurred = datetime.fromisoformat(trace["occurred_at"])
        observed = datetime.fromisoformat(trace["observed_at"])
        measured = trace["measurements"]
        unserved_kw = measured["required_kw"] - measured["served_kw"]
        self.assertEqual((observed - occurred).total_seconds(), 120)
        self.assertEqual(unserved_kw * trace["interval_seconds"] / 3600, 0.25)

    def test_schema_rejects_a_value_without_a_reason(self) -> None:
        database = sqlite3.connect(":memory:")
        self.addCleanup(database.close)
        database.execute("PRAGMA foreign_keys = ON")
        database.executescript((EXAMPLES / "runs.sql").read_text(encoding="utf-8"))
        database.execute("INSERT INTO runs VALUES ('r1','s','p','x','c',17,1,'done')")
        with self.assertRaises(sqlite3.IntegrityError):
            database.execute("INSERT INTO predictions VALUES ('r1','c1','g','failed',NULL,NULL)")


if __name__ == "__main__":
    unittest.main()
