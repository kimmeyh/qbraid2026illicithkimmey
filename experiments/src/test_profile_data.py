"""The split and the excluded features are what docs/PROTOCOL_SPLIT.md says
(master plan F14, Sprint 1 Task F).

The rule tests run on small frames everywhere, CI included. The check that
the committed profile's boundaries are reproducible from the raw file runs
only where the data is present. Proven red by
`test_the_split_rule_can_fail`, which breaks each term of the rule in turn.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[1]
THIS = Path(__file__).resolve()
MODULE = SRC / "profile_data.py"
sys.path.insert(0, str(SRC))
import profile_data as pdx  # noqa: E402


def _ts(minutes):
    base = pd.Timestamp("2022-09-01 00:00")
    return pd.Series([base + pd.Timedelta(minutes=m) for m in minutes])


def test_the_boundaries_sit_at_60_and_80_percent_of_the_sorted_rows():
    ts = _ts([9, 0, 1, 2, 3, 4, 5, 6, 7, 8])  # out of order on purpose
    t1, t2 = pdx.boundaries(ts)
    assert (t1, t2) == (_ts([6])[0], _ts([8])[0])


def test_each_row_goes_to_its_split_by_time():
    ts = _ts(range(10))
    split = pdx.assign(ts, *pdx.boundaries(ts))
    assert list(split) == ["train"] * 6 + ["validation"] * 2 + ["test"] * 2


def test_a_boundary_timestamp_goes_to_the_later_split():
    ts = _ts([0, 1, 2, 3, 4, 5, 5, 5, 6, 7])  # 5 straddles the 60% point
    t1, t2 = pdx.boundaries(ts)
    split = pdx.assign(ts, t1, t2)
    assert t1 == _ts([5])[0]
    assert set(split[ts == t1]) == {"validation"}


def test_a_timestamp_at_t2_goes_to_test():
    """Added 2026-11-30 (PR 8 review): the tie test above covers t1 only."""
    ts = _ts([0, 1, 2, 3, 4, 5, 6, 7, 7, 8])  # 7 straddles the 80% point
    t1, t2 = pdx.boundaries(ts)
    split = pdx.assign(ts, t1, t2)
    assert t2 == _ts([7])[0]
    assert set(split[ts == t2]) == {"test"}


# `ts` is the column `load` adds (PR 8 review).
COLS = ["Timestamp", "From Bank", "Account", "To Bank", "Account.1",
        "Amount Paid", "Is Laundering", "ts"]


def test_account_ids_and_the_label_are_never_features():
    assert pdx.feature_columns(COLS) == ["From Bank", "To Bank", "Amount Paid"]


def test_the_raw_timestamp_is_never_a_feature():
    assert "Timestamp" not in pdx.feature_columns(COLS)


def test_the_parsed_timestamp_is_never_a_feature():
    assert "ts" not in pdx.feature_columns(COLS)


def test_too_few_rows_are_refused():
    with pytest.raises(ValueError, match="at least 3"):
        pdx.boundaries(_ts([0, 1]))


def test_the_pattern_file_is_counted_by_type(tmp_path):
    p = tmp_path / "p.txt"
    p.write_text("BEGIN LAUNDERING ATTEMPT - CYCLE:  Max 3 hops\n"
                 "2022/09/01 00:06,1,A,2,B,1.0,Euro,1.0,Euro,ACH,1\n"
                 "END LAUNDERING ATTEMPT - CYCLE\n\n"
                 "BEGIN LAUNDERING ATTEMPT - FAN-IN:  Max 2-degree Fan-In\n"
                 "2022/09/01 00:07,1,A,2,B,1.0,Euro,1.0,Euro,ACH,1\n"
                 "2022/09/01 00:08,1,C,2,B,1.0,Euro,1.0,Euro,ACH,1\n"
                 "END LAUNDERING ATTEMPT - FAN-IN\n\n"
                 "BEGIN LAUNDERING ATTEMPT - STACK\n"
                 "2022/09/01 00:09,1,D,2,E,1.0,Euro,1.0,Euro,ACH,1\n"
                 "a stray note line\n"
                 "END LAUNDERING ATTEMPT - STACK\n", encoding="utf-8")
    assert pdx.pattern_types(p) == {"attempts_by_type": {"CYCLE": 1,
                                                         "FAN-IN": 1,
                                                         "STACK": 1},
                                    "attempts": 3,
                                    "transactions_in_attempts": 4,
                                    "unrecognized_lines": 1}


def test_an_empty_split_has_no_rate():
    assert pdx._rate(0, 0) is None
    assert pdx._rate(1, 1000) == 1.0


def _frame():
    """Ten rows a minute apart, then two rows in the tail; rows 2 and 11
    illicit, row 0 a self-transfer."""
    times = [f"2022/09/01 00:0{m}" for m in range(10)] + [
        "2022/09/11 00:00", "2022/09/12 05:00"]
    df = pd.DataFrame({
        "Timestamp": times,
        "From Bank": ["1"] * 12, "Account": ["A"] + ["B"] * 11,
        "To Bank": ["1"] * 12, "Account.1": ["A"] + ["C"] * 11,
        "Amount Paid": [1.0] * 12,
        "Payment Currency": ["Euro"] * 12, "Receiving Currency": ["Euro"] * 12,
        "Payment Format": ["Reinvestment"] + ["ACH"] * 11,
        "Is Laundering": [0, 0, 1] + [0] * 8 + [1]})
    df["ts"] = pd.to_datetime(df["Timestamp"], format=pdx.TIME_FORMAT)
    return df


def test_the_profile_separates_the_tail_and_lists_every_exclusion():
    doc = pdx.profile(_frame())
    assert doc["test_tail"]["rows"] == 2 and doc["test_tail"]["illicit"] == 1
    assert doc["test_without_tail"]["rows"] == doc["splits"]["test"]["rows"] - 2
    assert doc["excluded_features"] == ["Account", "Account.1", "Timestamp",
                                        "Is Laundering"]
    assert doc["self_transfers"]["rows"] == 1
    assert doc["splits"]["train"]["by_payment_format"]["Reinvestment"] == {
        "rows": 1, "illicit": 0, "illicit_per_1000": 0.0}


def test_a_missing_data_file_is_refused(tmp_path, monkeypatch):
    """No profile is written without the raw file. Added 2026-11-30 (PR 8
    review): CI's diff-coverage gate found this refusal untested."""
    monkeypatch.setattr(pdx, "TRANS", tmp_path / "absent.csv")

    def _fail(*_a, **_k):
        raise AssertionError("a profile was written without the data")
    monkeypatch.setattr(pdx.provenance, "write_result", _fail)
    with pytest.raises(SystemExit, match="REFUSING"):
        pdx.main()


PROFILE = ROOT / "experiments" / "results" / "data_profile.json"


@pytest.mark.skipif(not pdx.TRANS.exists(),
                    reason="the IBM AML files are gitignored and absent "
                           "here (CI); see data/MANIFEST.md")
def test_the_committed_boundaries_are_reproducible_from_the_raw_file():
    doc = json.loads(PROFILE.read_text(encoding="utf-8"))
    df = pdx.load()
    t1, t2 = pdx.boundaries(df["ts"])
    assert (str(t1), str(t2)) == (doc["t1"], doc["t2"])
    split = pdx.assign(df["ts"], t1, t2)
    for name in pdx.SPLITS:
        assert int((split == name).sum()) == doc["splits"][name]["rows"]


def test_the_split_rule_can_fail():
    from injection import Mutation, assert_can_fail, run_pytest

    def test(name):
        return lambda: run_pytest(f"{THIS}::{name}", ROOT)

    for old, new, target, label in [
            ("TRAIN_END = 0.6\n", "TRAIN_END = 0.5\n",
             "test_the_boundaries_sit_at_60_and_80_percent_of_the_sorted_rows",
             "the train boundary moved"),
            ("VALID_END = 0.8\n", "VALID_END = 0.9\n",
             "test_the_boundaries_sit_at_60_and_80_percent_of_the_sorted_rows",
             "the validation boundary moved"),
            ('    ordered = ts.sort_values(kind="stable")'
             '.reset_index(drop=True)\n',
             "    ordered = ts.reset_index(drop=True)\n",
             "test_the_boundaries_sit_at_60_and_80_percent_of_the_sorted_rows",
             "boundaries read from unsorted rows"),
            ("    out[ts < t1] = \"train\"\n", "    out[ts <= t1] = \"train\"\n",
             "test_a_boundary_timestamp_goes_to_the_later_split",
             "a boundary timestamp put in the earlier split"),
            ('EXCLUDED = ("Account", "Account.1")\n',
             'EXCLUDED = ("Account",)\n',
             "test_account_ids_and_the_label_are_never_features",
             "the destination account ID used as a feature"),
            ("NOT_VALUES = (TIME, LABEL)\n", "NOT_VALUES = (LABEL,)\n",
             "test_the_raw_timestamp_is_never_a_feature",
             "the raw timestamp used as a feature"),
            ("    if n < 3:\n", "    if False:\n",
             "test_too_few_rows_are_refused", "a split of too few rows"),
            ('BEGIN = re.compile(r"^BEGIN LAUNDERING ATTEMPT - ([A-Z-]+)")\n',
             'BEGIN = re.compile(r"^BEGIN LAUNDERING ATTEMPT - ([^:]+):")\n',
             "test_the_pattern_file_is_counted_by_type",
             "a pattern type with no colon detail missed"),
            ("        elif len(line.split(\",\")) == FIELDS:\n",
             "        elif True:\n",
             "test_the_pattern_file_is_counted_by_type",
             "a stray line counted as a transaction"),
            ("    tail = test[test[\"ts\"] >= TAIL_START]\n",
             "    tail = test[test[\"ts\"] > TAIL_START]\n",
             "test_the_profile_separates_the_tail_and_lists_every_exclusion",
             "the first tail minute left out of the tail"),
            ("    if not TRANS.exists():\n", "    if False:\n",
             "test_a_missing_data_file_is_refused",
             "a profile attempted without the data"),
            ('    out[ts >= t2] = "test"\n', '    out[ts > t2] = "test"\n',
             "test_a_timestamp_at_t2_goes_to_test",
             "a t2 timestamp put in validation"),
            ('DERIVED = ("ts",)\n', "DERIVED = ()\n",
             "test_the_parsed_timestamp_is_never_a_feature",
             "the parsed timestamp used as a feature")]:
        assert_can_fail([Mutation(MODULE, old, new, expect_occurrences=1)],
                        test(target), label)
