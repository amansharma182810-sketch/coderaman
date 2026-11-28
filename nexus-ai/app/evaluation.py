import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, recall_score, f1_score


def classification_metrics(y_true: list[int], y_pred: list[int]) -> dict[str, float]:
    """Reusable evaluation utility for labeled binary classification experiments."""
    if len(y_true) != len(y_pred) or not y_true:
        raise ValueError("y_true and y_pred must have the same non-zero length")
    truth = np.asarray(y_true, dtype=int)
    pred = np.asarray(y_pred, dtype=int)
    return {
        "precision": float(precision_score(truth, pred, zero_division=0)),
        "recall": float(recall_score(truth, pred, zero_division=0)),
        "f1": float(f1_score(truth, pred, zero_division=0)),
    }


def summarize_run_cost(rows: list[dict]) -> dict:
    """Summarize recorded per-agent latency/cost rows using Pandas."""
    frame = pd.DataFrame(rows)
    if frame.empty:
        return {"agents": 0, "total_latency_ms": 0.0, "estimated_cost_usd": 0.0}
    return {
        "agents": int(frame["agent"].nunique()) if "agent" in frame else 0,
        "total_latency_ms": float(frame["latency_ms"].sum()) if "latency_ms" in frame else 0.0,
        "estimated_cost_usd": float(frame["cost_usd"].sum()) if "cost_usd" in frame else 0.0,
    }
