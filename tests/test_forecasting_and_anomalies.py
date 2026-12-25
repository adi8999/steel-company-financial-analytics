"""
Phase 7 — Automated Time-Series Forecasting & Anomaly Detection Tests
=====================================================================
Validates temporal train/test ordering (zero look-ahead leakage), partial-month
exclusion (`2026-09`), baseline comparisons, prediction-interval ordering, and
explainable non-fraud anomaly detection rules.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def load_fc_module():
    p = ROOT / "scripts" / "15_financial_forecasting_engine.py"
    spec = importlib.util.spec_from_file_location("fc_test_mod", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_rolling_origin_backtest_has_zero_temporal_leakage_and_excludes_partial_sep():
    bt = pd.read_csv(ROOT / "reports" / "forecasts" / "rolling_backtest_predictions.csv")
    fc = pd.read_csv(ROOT / "reports" / "forecasts" / "financial_forecasts_3m_6m_12m.csv")
    ev = pd.read_csv(ROOT / "reports" / "forecasts" / "model_backtest_evaluation.csv")

    assert len(bt) > 0
    # Strict chronological split: train_end_month < test_month on every single row
    assert (bt["train_end_month"] < bt["test_month"]).all()
    # Partial 2026-09 never used in training or walk-forward fitting
    assert (bt["test_month"] <= "2026-08").all()
    assert (fc["forecast_origin"] == "2026-08").all()

    # Every target evaluates Naive_Last_Value and selects exactly 1 champion
    for t_key, grp in ev.groupby("target_key"):
        assert "Naive_Last_Value" in set(grp["model_name"]), f"Missing Naive baseline for {t_key}"
        assert int(grp["is_champion"].sum()) == 1, f"Expected 1 champion for {t_key}"
        champ_mae = float(grp.loc[grp["is_champion"] == 1, "mae_aed"].iloc[0])
        assert abs(champ_mae - float(grp["mae_aed"].min())) < 1e-6


def test_forecast_intervals_are_non_negative_monotonic_and_cover_3m_6m_12m():
    fc = pd.read_csv(ROOT / "reports" / "forecasts" / "financial_forecasts_3m_6m_12m.csv")
    assert set(fc["target_key"].unique()) == {
        "total_net_revenue_aed",
        "net_domestic_revenue_aed",
        "export_revenue_aed",
        "total_procurement_aed",
        "total_verified_opex_aed",
    }
    # No Net Profit or Cash Flow fabricated targets
    for forbidden in ("net_profit", "gross_profit", "cash_flow"):
        assert not fc["target_key"].str.contains(forbidden, case=False).any()

    assert (fc["lower_95_aed"] >= 0.0).all()
    assert (fc["lower_95_aed"] <= fc["lower_80_aed"] + 1e-6).all()
    assert (fc["lower_80_aed"] <= fc["point_forecast_aed"] + 1e-6).all()
    assert (fc["point_forecast_aed"] <= fc["upper_80_aed"] + 1e-6).all()
    assert (fc["upper_80_aed"] <= fc["upper_95_aed"] + 1e-6).all()

    # Status-quo KSA Export post-halt forecast is 0.00
    exp_fc = fc[fc["target_key"] == "export_revenue_aed"]
    assert (exp_fc["point_forecast_aed"] == 0.0).all()


def test_forecaster_unit_math():
    fc_mod = load_fc_module()
    arr = np.array([100.0, 200.0, 300.0, 600.0])
    assert np.allclose(fc_mod.fc_naive(arr, 3), [600.0, 600.0, 600.0])
    assert np.allclose(fc_mod.fc_moving_avg_3m(arr, 2), [366.6666667, 366.6666667], rtol=1e-4)
    met = fc_mod.compute_accuracy_metrics(np.array([100.0, 200.0]), np.array([120.0, 180.0]))
    assert met["mae_aed"] == 20.0
    assert met["bias_aed"] == 0.0


def test_anomaly_register_completeness_and_non_fraud_governance():
    anom = pd.read_csv(ROOT / "reports" / "anomalies" / "financial_anomalies_and_risks.csv")
    req_cols = {
        "anomaly_id", "risk_category", "severity_tier", "detection_method",
        "affected_metric", "relevant_period", "observed_value",
        "expected_range_or_baseline", "deviation", "reason_for_flagging",
    }
    assert req_cols.issubset(anom.columns)
    assert len(anom) >= 10
    assert not anom[list(req_cols)].isna().any().any()
    # Must never label anomalies as fraud
    combined_text = " ".join(anom["risk_category"].tolist() + anom["reason_for_flagging"].tolist()).lower()
    assert "fraud" not in combined_text
