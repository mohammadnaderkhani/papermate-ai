
import json
from pathlib import Path

try:
    from src.tools import search_papers
except ImportError:
    from tools import search_papers


BASE_DIR = Path(__file__).resolve().parent
CASES_FILE = BASE_DIR / "test_cases.json"
RESULTS_FILE = BASE_DIR / "eval_results.json"


def load_test_cases():
    with open(CASES_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def run_search_test(test):
    test_id = test["id"]
    name = test["name"]
    query = test.get("query", "")

    print(f"\n{'=' * 60}")
    print(f"TEST: {test_id}")
    print(f"NAME: {name}")
    print(f"QUERY: {query}")
    print("=" * 60)

    try:
        papers = search_papers(
            query=query,
            per_page=test.get("per_page", 5)
        )

        for index, paper in enumerate(papers, start=1):
            print(f"\nPaper {index}")
            print("Title:", paper.get("title"))
            print("Year:", paper.get("year"))

        return {
            "id": test_id,
            "category": test["category"],
            "name": name,
            "status": "EXECUTED",
            "count": len(papers),
            "papers": papers
        }

    except Exception as error:
        print("ERROR:", str(error))

        return {
            "id": test_id,
            "category": test["category"],
            "name": name,
            "status": "ERROR",
            "error": str(error)
        }


def run_evaluation():
    test_cases = load_test_cases()
    results = []

    categories = {}

    for test in test_cases:
        category = test["category"]
        categories.setdefault(category, []).append(test)

    print(f"\nTotal test cases: {len(test_cases)}")

    for category, tests in categories.items():
        print(f"{category}: {len(tests)}")

    for test in test_cases:
        if test["category"] == "search":
            result = run_search_test(test)
        else:
            result = {
                "id": test["id"],
                "category": test["category"],
                "name": test["name"],
                "status": "NOT_IMPLEMENTED",
                "message": "Evaluator for this category is not implemented yet."
            }

        results.append(result)

    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=4,
            default=str
        )

    executed = sum(
        result["status"] == "EXECUTED"
        for result in results
    )

    not_implemented = sum(
        result["status"] == "NOT_IMPLEMENTED"
        for result in results
    )

    errors = sum(
        result["status"] == "ERROR"
        for result in results
    )

    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)
    print("Total:", len(results))
    print("Executed:", executed)
    print("Not implemented:", not_implemented)
    print("Errors:", errors)
    print("Results saved to:", RESULTS_FILE)


if __name__ == "__main__":
    run_evaluation()
