import pandas as pd
from src.metrics import (
    evaluate_dataframe,
    normalize_plate,
    normalized_edit_distance,
)


def test_normalization():
  assert normalize_plate(" 34 abc 123 ") == "34ABC123"
  assert normalize_plate(None) == ""
  assert normalize_plate(float("nan")) == ""


def test_exact_match_and_zero_distance():
  assert normalized_edit_distance("34ABC123", "34abc123") == 0.0


def test_empty_prediction_handling():
  assert normalized_edit_distance("34ABC123", "") == 1.0


def test_partial_error_calculation():
  assert normalized_edit_distance("34ABC123", "34ABC128") == 0.125
  df = pd.DataFrame({
      "image_id": ["1", "2"],
      "actual_plate": ["34ABC123", "16XYZ789"],
      "predicted_plate": ["34ABC123", ""],
      "condition": ["day", "night"],
      "inference_ms": [40.0, 60.0],
  })
  res = evaluate_dataframe(df)
  assert res["is_exact_match"].tolist() == [True, False]