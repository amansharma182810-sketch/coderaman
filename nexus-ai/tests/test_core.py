import pytest
from app.rag import _split
from app.evaluation import classification_metrics, summarize_run_cost


def test_split_returns_empty_for_empty_input():
    assert _split("   ") == []


def test_split_chunks_overlap_and_reassemble_order():
    text = "a" * 2100
    chunks = _split(text, chunk_size=900, overlap=150)
    assert len(chunks) == 3
    assert chunks[0][-150:] == chunks[1][:150]
    assert chunks[1][-150:] == chunks[2][:150]
    assert "".join([chunks[0], chunks[1][150:], chunks[2][150:]]) == text


def test_classification_metrics():
    result = classification_metrics([1, 0, 1, 0], [1, 0, 0, 0])
    assert result["precision"] == 1.0
    assert result["recall"] == 0.5
    assert result["f1"] == pytest.approx(2 / 3)


def test_classification_metrics_rejects_empty_data():
    with pytest.raises(ValueError):
        classification_metrics([], [])


def test_summarize_run_cost():
    result = summarize_run_cost([
        {"agent": "planner", "latency_ms": 120, "cost_usd": 0.001},
        {"agent": "writer", "latency_ms": 250, "cost_usd": 0.003},
    ])
    assert result == {"agents": 2, "total_latency_ms": 370.0, "estimated_cost_usd": 0.004}
