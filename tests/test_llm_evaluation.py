
import json
from pathlib import Path
from datetime import datetime, timezone

import pytest

from app.chatbot import generate_response
from app.evaluation import evaluate_response


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_ROOT / "datasets" / "golden_dataset.json"
REPORT_PATH = PROJECT_ROOT / "reports" / "llm_pytest_report.json"

with open(DATASET_PATH, "r", encoding="utf-8") as file:
    GOLDEN_DATASET = json.load(file)

REPORT = {
    "run_timestamp": datetime.now(timezone.utc).isoformat(),
    "total_tests": len(GOLDEN_DATASET),
    "passed": 0,
    "failed": 0,
    "results": []
}


def save_report():
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(REPORT, file, indent=4)


@pytest.mark.parametrize(
    "test_case",
    GOLDEN_DATASET,
    ids=[case["id"] for case in GOLDEN_DATASET]
)
def test_llm_golden_dataset(test_case):
    actual_response = generate_response(test_case["question"])

    passed = evaluate_response(
        test_case["expected_result"],
        actual_response
    )

    status = "PASS" if passed else "FAIL"

    result = {
        "test_id": test_case["id"],
        "question": test_case["question"],
        "expected": test_case["expected_result"],
        "actual_response": actual_response,
        "status": status
    }

    REPORT["results"].append(result)

    if passed:
        REPORT["passed"] += 1
    else:
        REPORT["failed"] += 1

    save_report()

    assert passed, (
        f"LLM evaluation failed: {test_case['id']}\n"
        f"Expected: {test_case['expected_result']}\n"
        f"Actual: {actual_response}"
    )
