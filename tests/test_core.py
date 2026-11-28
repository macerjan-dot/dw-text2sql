"""Unit tests for the scoring and SQL extraction (no database or API needed).
    python -m pytest tests        or        python tests/test_core.py"""
import os, sys
from decimal import Decimal
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import same_result, count_joins
from run_experiment import extract_sql
from stats import exact_mcnemar
from agreement import cohen_kappa

def test_row_and_column_order_ignored():
    assert same_result([(1, "a"), (2, "b")], [("b", 2), ("a", 1)])

def test_rounding_to_two_decimals():
    assert same_result([(Decimal("10.004"),)], [(10.0,)])
    assert not same_result([(10.01,)], [(10.02,)])

def test_multiset_duplicates_count():
    assert not same_result([(1,), (1,)], [(1,)])

def test_extra_column_is_wrong():
    assert not same_result([(1, 2)], [(1,)])

def test_null_and_int_float():
    assert same_result([(None, 3)], [(3.0, None)])

def test_extract_sql_code_block():
    assert extract_sql("Here:\n```sql\nSELECT 1;\n```\nDone") == "SELECT 1"
    assert extract_sql("SELECT 2;") == "SELECT 2"
    assert extract_sql("") == ""

def test_count_joins():
    assert count_joins("SELECT * FROM a JOIN b ON 1=1 LEFT JOIN c ON 1=1") == 2

def test_mcnemar():
    assert exact_mcnemar(0, 0) == 1.0
    assert abs(exact_mcnemar(0, 6) - 0.03125) < 1e-12        # 2 * 0.5^6
    assert exact_mcnemar(5, 5) == 1.0

def test_kappa():
    po, k = cohen_kappa([("a", "a"), ("b", "b"), ("a", "b"), ("b", "a")])
    assert po == 0.5 and abs(k) < 1e-12

if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f(); print("ok", name)
