"""Tests for Streamlit dashboard helper functions."""

import app


def test_fmt_metric_handles_none_and_numbers():
    assert app.fmt_metric(None) == "N/A"
    assert app.fmt_metric(float("nan")) == "N/A"
    assert app.fmt_metric(9336, decimals=0) == "9,336"
    assert app.fmt_metric(40.42, decimals=2) == "40.42"
