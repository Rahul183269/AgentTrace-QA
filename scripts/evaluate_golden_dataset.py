
import sys
import json
from pathlib import Path
from datetime import datetime, timezone

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.chatbot import generate_response
from app.evaluation import evaluate_response


DATASET_PATH = PROJECT_ROOT / "datasets" / "golden_dataset.json"
REPORT_PATH = PROJECT_ROOT / "reports" / "evaluation_report.json"


def run_evaluation():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        test_cases = json.load(file)

    results = []

    for test_case in test_cases:
        test_id = test_case["id"]
        question = test_case["question"]
        expected = test_case["expected_result"]

        print(f"\nRunning {test_id}...")

        try:
            actual_response = generate_response(question)

            passed = evaluate_response(
                expected,
                actual_response
            )

            result = {
                "test_id": test_id,
                "question": question,
                "expected": expected,
                "actual_response": actual_response,
                "status": "PASS" if passed else "FAIL"
            }

        except Exception as error:
            result = {
                "test_id": test_id,
                "question": question,
                "expected": expected,
                "actual_response": None,
                "status": "ERROR",
                "error": str(error)
            }

        results.append(result)

        print(f"Status: {result['status']}")
        print(f"Response: {result['actual_response']}")

    passed_count = sum(
        result["status"] == "PASS" for result in results
    )

    failed_count = sum(
        result["status"] == "FAIL" for result in results
    )

    error_count = sum(
        result["status"] == "ERROR" for result in results
    )

    report = {
        "run_timestamp": datetime.now(timezone.utc).isoformat(),
        "total_tests": len(results),
        "passed": passed_count,
        "failed": failed_count,
        "errors": error_count,
        "results": results
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total tests: {len(results)}")
    print(f"Passed: {passed_count}")
    print(f"Failed: {failed_count}")
    print(f"Errors: {error_count}")
    print(f"\nReport saved to: {REPORT_PATH}")


if __name__ == "__main__":
    run_evaluation()
