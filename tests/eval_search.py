
import json

try:
    from src.tools import search_papers
except ImportError:
    from tools import search_papers


TEST_CASES = [
    {
        "name": "Exact topic search",
        "query": "federated learning"
    },
    {
        "name": "Typo search",
        "query": "federal lerning"
    },
    {
        "name": "Different topic search",
        "query": "computer vision"
    }
]


def run_evaluation():

    results = []

    for test in TEST_CASES:

        print("\n" + "=" * 60)
        print("TEST:", test["name"])
        print("QUERY:", test["query"])
        print("=" * 60)

        try:
            papers = search_papers(
                query=test["query"],
                per_page=5
            )

            for index, paper in enumerate(papers, start=1):
                print(f"\nPaper {index}")
                print("Title:", paper.get("title"))
                print("Year:", paper.get("year"))
                print("Abstract:", (paper.get("abstract") or "Not available")[:500])

            results.append({
                "test": test["name"],
                "query": test["query"],
                "count": len(papers),
                "papers": papers
            })

        except Exception as error:

            print("ERROR:", str(error))

            results.append({
                "test": test["name"],
                "query": test["query"],
                "error": str(error)
            })

    with open(
        "tests/eval_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            ensure_ascii=False,
            indent=4,
            default=str
        )

    print("\nEvaluation completed.")
    print("Results saved to tests/eval_results.json")


if __name__ == "__main__":
    run_evaluation()
