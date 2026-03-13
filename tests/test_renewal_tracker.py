"""
Tests for renewal_tracker.py
Run with: python -m pytest tests/ -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from datetime import date
from renewal_tracker import (
    score_renewal_window, score_headcount_change, score_exec_sponsor,
    score_support_sentiment, score_auto_renewal, score_overdue_invoices,
    score_qbr_recency, get_risk_label, calculate_risk, filter_accounts,
)

TODAY = date(2026, 3, 12)

def test_renewal_far_away():    assert score_renewal_window("2027-01-01", TODAY) == 100
def test_renewal_within_30d():  assert score_renewal_window("2026-03-30", TODAY) == 10
def test_renewal_expired():     assert score_renewal_window("2025-01-01", TODAY) == 0
def test_headcount_growing():   assert score_headcount_change("15") == 100
def test_headcount_stable():    assert score_headcount_change("0") == 75
def test_headcount_major_cut(): assert score_headcount_change("-35") == 0
def test_exec_engaged():        assert score_exec_sponsor("yes") == 100
def test_exec_not_engaged():    assert score_exec_sponsor("no") == 0
def test_sentiment_positive():  assert score_support_sentiment("positive") == 100
def test_sentiment_neutral():   assert score_support_sentiment("neutral") == 50
def test_sentiment_negative():  assert score_support_sentiment("negative") == 0
def test_auto_renewal_yes():    assert score_auto_renewal("yes") == 100
def test_auto_renewal_no():     assert score_auto_renewal("no") == 30
def test_no_overdue():          assert score_overdue_invoices("0") == 100
def test_many_overdue():        assert score_overdue_invoices("4") == 0
def test_qbr_recent():          assert score_qbr_recency("2026-02-20", TODAY) == 100
def test_qbr_very_old():        assert score_qbr_recency("2024-01-01", TODAY) == 0
def test_label_high():          assert get_risk_label(20) == "high"
def test_label_medium():        assert get_risk_label(50) == "medium"
def test_label_low():           assert get_risk_label(80) == "low"

def test_healthy_account_low_risk():
    a = {"contract_end":"2027-06-01","headcount_change_pct":"10","exec_sponsor_engaged":"yes",
         "support_sentiment":"positive","auto_renewal":"yes","invoices_overdue":"0","last_qbr_date":"2026-02-01"}
    score, label, _, _ = calculate_risk(a, TODAY)
    assert label == "low", f"Expected low, got {label} (score: {score})"

def test_atrisk_account_high_risk():
    a = {"contract_end":"2026-03-25","headcount_change_pct":"-40","exec_sponsor_engaged":"no",
         "support_sentiment":"negative","auto_renewal":"no","invoices_overdue":"4","last_qbr_date":"2024-06-01"}
    score, label, _, _ = calculate_risk(a, TODAY)
    assert label == "high", f"Expected high, got {label} (score: {score})"

def test_filter_by_csm():
    accounts = [{"csm_owner":"Maria Lopez","contract_end":"2027-01-01"},
                {"csm_owner":"Jose Reyes","contract_end":"2027-01-01"}]
    result = filter_accounts(accounts, 0, "Maria Lopez", TODAY)
    assert len(result) == 1 and result[0]["csm_owner"] == "Maria Lopez"

def test_filter_by_days():
    accounts = [{"csm_owner":"X","contract_end":"2026-03-20"},
                {"csm_owner":"X","contract_end":"2027-01-01"}]
    result = filter_accounts(accounts, 30, "", TODAY)
    assert len(result) == 1
