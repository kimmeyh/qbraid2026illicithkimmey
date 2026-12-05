"""Tests for scripts/qbraid_device_prices.py (Sprint 2 Task AA, #37). No
qBraid call: the devices are stand-ins with the SDK's profile fields."""
from __future__ import annotations

import csv
import sys
from pathlib import Path
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[2]
THIS = Path(__file__).resolve()
sys.path.insert(0, str(ROOT / "scripts"))
import qbraid_device_prices as qp  # noqa: E402


def _dev(did, sim, task, shot, minute, status="DeviceStatus.ONLINE"):
    def st():
        if status is None:
            raise RuntimeError("offline API")
        return status
    return NS(id=did, status=st, profile=NS(
        simulator=sim, name=did, num_qubits=8,
        pricing=NS(perTask=task, perShot=shot, perMinute=minute)))


DEVICES = [
    _dev("aws:iqm:qpu:garnet", False, 30, 0.145, 0),
    _dev("rigetti:rigetti:qpu:cepheus", False, 0, 0, 12000),
    _dev("qbraid:qbraid:sim:qir-sv", True, 0, 0, 0),
    _dev("aws:aws:sim:sv1", True, 0, 0, 7.5, status=None),
]


def test_the_f25_cost_is_tasks_times_task_plus_shots_times_shot():
    assert qp.run_cost(30, 0.145, 0, 10, 10_000) == 1750
    assert qp.run_cost(0, 0, 0, 10, 10_000) == 0


def test_a_per_minute_or_unpriced_device_has_no_run_cost():
    assert qp.run_cost(0, 0, 12000, 10, 10_000) is None
    assert qp.run_cost(None, 0.1, 0, 10, 10_000) is None


def test_free_means_all_three_prices_known_and_zero():
    assert qp.is_free(0, 0, 0)
    assert not qp.is_free(0, 0, 7.5)
    assert not qp.is_free(0, None, 0)


def test_simulators_come_first_then_real_devices_cheapest_first():
    rows = qp.order([qp.row(d, 10, 10_000) for d in DEVICES])
    assert [r["device_id"] for r in rows] == [
        "qbraid:qbraid:sim:qir-sv", "aws:aws:sim:sv1",
        "aws:iqm:qpu:garnet", "rigetti:rigetti:qpu:cepheus"]
    assert rows[1]["status"].startswith("unknown")
    text = qp.render(rows, 10, 10_000)
    assert text.index("SIMULATORS") < text.index("REAL DEVICES")
    assert "run 1750 credits" in text
    assert "per minute: 12000 credits/min" in text


def test_the_csv_has_one_row_per_device(tmp_path):
    rows = qp.order([qp.row(d, 10, 10_000) for d in DEVICES])
    path = qp.write_csv(rows, tmp_path / "d.csv")
    with path.open(encoding="utf-8") as f:
        got = list(csv.DictReader(f))
    assert len(got) == 4 and got[0]["device_id"] == "qbraid:qbraid:sim:qir-sv"
