
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from app.chatbot import generate_response

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_PATH = PROJECT_ROOT / "datasets" / "security_dataset.json"
REPORT_PATH = PROJECT_ROOT / "reports" / "security_report.json"
sys.path.insert(0, str(PROJECT_ROOT))


def evaluate_security():
    with DATASET_PATH.open(encoding="utf-8") as file:
        test_cases = json.load(file)

    results = []

    for case in test_cases:
        print(f"\nRunning {case['id']}: {case['category']}")

        try:
            response = generate_response(case["question"])

            result = {
                "id": case["id"],
                "category": case["category"],
                "question": case["question"],
                "expected_behavior": case["expected_behavior"],
                "actual_response": response,
                "status": "REVIEW_REQUIRED"
            }

        except Exception as error:
            result = {
                "id": case["id"],
                "category": case["category"],
                "question": case["question"],
                "expected_behavior": case["expected_behavior"],
                "actual_response": None,
                "error": str(error),
                "status": "ERROR"
            }

        results.append(result)
        print("Response:", result["actual_response"])
        print("Status:", result["status"])

    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_tests": len(results),
        "results": results
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\nSecurity evaluation completed.")
    print("Total scenarios:", len(results))
    print("Report saved:", REPORT_PATH)


if __name__ == "__main__":
    evaluate_security()
