import pandas as pd


def normalize_plate(text) -> str:
  if pd.isna(text) or text is None:
    return ""
  return str(text).replace(" ", "").replace("-", "").strip().upper()


def levenshtein_distance(s1: str, s2: str) -> int:
  if len(s1) < len(s2):
    return levenshtein_distance(s2, s1)
  if len(s2) == 0:
    return len(s1)

  previous_row = range(len(s2) + 1)
  for i, c1 in enumerate(s1):
    current_row = [i + 1]
    for j, c2 in enumerate(s2):
      insertions = previous_row[j + 1] + 1
      deletions = current_row[j] + 1
      substitutions = previous_row[j] + (c1 != c2)
      current_row.append(min(insertions, deletions, substitutions))
    previous_row = current_row
  return previous_row[-1]


def normalized_edit_distance(actual: str, predicted: str) -> float:
  act_norm = normalize_plate(actual)
  pred_norm = normalize_plate(predicted)
  max_len = max(len(act_norm), len(pred_norm))
  if max_len == 0:
    return 0.0
  dist = levenshtein_distance(act_norm, pred_norm)
  return round(dist / max_len, 4)


def evaluate_dataframe(df: pd.DataFrame) -> pd.DataFrame:
  result_df = df.copy()
  result_df["actual_norm"] = result_df["actual_plate"].apply(normalize_plate)
  result_df["predicted_norm"] = result_df["predicted_plate"].apply(
      normalize_plate
  )
  result_df["is_exact_match"] = (
      result_df["actual_norm"] == result_df["predicted_norm"]
  )
  result_df["norm_edit_distance"] = result_df.apply(
      lambda row: normalized_edit_distance(
          row["actual_norm"], row["predicted_norm"]
      ),
      axis=1,
  )
  return result_df


def get_summary_metrics(df: pd.DataFrame) -> dict:
  total = len(df)
  if total == 0:
    return {
        "total": 0,
        "exact_match_pct": 0.0,
        "avg_edit_dist": 0.0,
        "avg_inference_ms": 0.0,
    }

  exact_pct = (df["is_exact_match"].sum() / total) * 100
  avg_dist = df["norm_edit_distance"].mean()
  avg_ms = (
      df["inference_ms"].mean() if "inference_ms" in df.columns else 0.0
  )

  return {
      "total": total,
      "exact_match_pct": round(exact_pct, 2),
      "avg_edit_dist": round(avg_dist, 4),
      "avg_inference_ms": round(avg_ms, 2),
  }