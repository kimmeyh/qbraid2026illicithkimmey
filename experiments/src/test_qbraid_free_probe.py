"""Tests for scripts/qbraid_free_probe.py (Sprint 2 Task AD, #41). No
qBraid call: quotes and prices are stand-ins with the SDK's fields."""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

ROOT = Path(__file__).resolve().parents[2]
THIS = Path(__file__).resolve()
sys.path.insert(0, str(ROOT / "scripts"))
import qbraid_free_probe as fp  # noqa: E402


def test_only_a_device_listed_at_zero_on_all_three_prices_is_probed():
    assert fp.listed_free(NS(perTask=0, perShot=0, perMinute=0))
    assert not fp.listed_free(NS(perTask=30, perShot=0.145, perMinute=0))
    assert not fp.listed_free(NS(perTask=0, perShot=0, perMinute=12000))
    assert not fp.listed_free(NS(perTask=0, perShot=None, perMinute=0))
    assert not fp.listed_free(None)


def test_a_quote_above_zero_stops_the_send():
    ok, why = fp.quote_allows(NS(pricingAvailable=True, estimatedCost=3.5))
    assert not ok and "3.5" in why
    assert fp.quote_allows(NS(pricingAvailable=True, estimatedCost=0))[0]
    ok, why = fp.quote_allows(NS(pricingAvailable=False, reason="no data"))
    assert ok and "no data" in why


def test_each_send_has_its_own_job_identity():
    a = fp.job_hash("x:y:qpu:a", 10)
    assert a != fp.job_hash("x:y:qpu:b", 10)
    assert a != fp.job_hash("x:y:qpu:a", 100)


def test_the_probe_file_round_trips(tmp_path):
    out = tmp_path / "p.json"
    doc = fp.load(out)
    doc["devices"]["d"] = {"status": "COMPLETED", "cost": 0.0}
    fp.save(doc, out)
    assert fp.measured_free(out) == {"d"}
    assert "updated" in fp.load(out)


def test_the_quote_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest
    target = "test_a_quote_above_zero_stops_the_send"
    assert_can_fail(
        [Mutation(ROOT / "scripts" / "qbraid_free_probe.py",
                  "        return cost == 0, f\"quoted {cost:g} credits\"\n",
                  "        return True, f\"quoted {cost:g} credits\"\n",
                  expect_occurrences=1)],
        lambda: run_pytest(f"{THIS}::{target}", ROOT), target)


if __name__ == "__main__":
    raise SystemExit(pytest.main([str(THIS)]))
