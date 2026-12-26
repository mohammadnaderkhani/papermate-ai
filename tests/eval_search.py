
import json
import re
import traceback
from pathlib import Path
from datetime import datetime, timezone

from src.agent import PaperMateAgent
from src import dispatcher
from src import tools


BASE_DIR = Path(__file__).resolve().parent
CASES_FILE = BASE_DIR / "test_cases.json"
RESULTS_FILE = BASE_DIR / "verified_eval_results.json"

HISTORY_TESTS = {"SUM-05", "COMP-05", "AGENT-01"}

ORIGINAL_FUNCTIONS = dispatcher.TOOL_FUNCTIONS.copy()

SUMMARY_SECTIONS = [
    "Research Problem",
    "Methodology",
    "Dataset",
    "Results",
    "Limitations"
]

COMPARISON_SECTIONS = [
    "Research Problem",
    "Methodology",
    "Models and Algorithms",
    "Datasets",
    "Results",
    "Limitations",
    "Similarities",
    "Differences",
    "Final Analysis"
]


def load_test_cases():
    with open(CASES_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def make_json_safe(value):
    try:
        return json.loads(
            json.dumps(value, ensure_ascii=False, default=str)
        )
    except Exception:
        return str(value)


def summarize_result(result):
    if isinstance(result, list):
        return {
            "type": "list",
            "count": len(result),
            "items": make_json_safe(result)
        }

    return make_json_safe(result)


def prepare_tool_tracking():
    calls = []

    for tool_name, original_function in ORIGINAL_FUNCTIONS.items():

        def make_wrapper(name, function):

            def wrapper(**arguments):
                call_record = {
                    "tool": name,
                    "arguments": make_json_safe(arguments)
                }

                calls.append(call_record)

                try:
                    result = function(**arguments)
                    call_record["result"] = summarize_result(result)
                    return result

                except Exception as exception:
                    call_record["error"] = str(exception)
                    raise

            return wrapper

        dispatcher.TOOL_FUNCTIONS[tool_name] = make_wrapper(
            tool_name,
            original_function
        )

    return calls


def prepare_history(agent, test_id):
    if test_id not in HISTORY_TESTS:
        return None

    seed_prompt = "Find papers about federated learning."
    seed_calls = prepare_tool_tracking()

    try:
        seed_response = agent.chat(seed_prompt)

        return {
            "seed_prompt": seed_prompt,
            "seed_response": seed_response,
            "seed_tool_calls": seed_calls
        }

    finally:
        dispatcher.TOOL_FUNCTIONS.clear()
        dispatcher.TOOL_FUNCTIONS.update(ORIGINAL_FUNCTIONS)


def run_pdf_fallback_test():
    original_download = tools.download_and_extract_pdf
    expected_text = "PDF fallback evaluation abstract."

    def mocked_download(pdf_url):
        raise RuntimeError("Mocked PDF download failure")

    try:
        tools.download_and_extract_pdf = mocked_download

        paper = {
            "title": "PDF Fallback Test",
            "pdf_url": "https://example.com/test.pdf",
            "abstract": expected_text
        }

        result = tools.get_paper_text(paper)
        passed = expected_text in str(result)

        return {
            "status": "PASS" if passed else "FAIL",
            "mock_executed": True,
            "result": make_json_safe(result),
            "evidence": (
                ["Abstract fallback worked after PDF failure."]
                if passed
                else ["Abstract fallback text was not found."]
            )
        }

    except Exception as exception:
        return {
            "status": "FAIL",
            "mock_executed": True,
            "error": str(exception),
            "evidence": ["PDF fallback function raised an exception."]
        }

    finally:
        tools.download_and_extract_pdf = original_download


def run_api_failure_test():
    original_fetch = tools.fetch_openalex

    def mocked_fetch(url, max_retries=5):
        raise RuntimeError("Mocked OpenAlex API unavailable")

    try:
        tools.fetch_openalex = mocked_fetch

        try:
            tools.search_papers("federated learning", per_page=1)

            return {
                "status": "FAIL",
                "mock_executed": True,
                "evidence": ["Expected API failure did not occur."]
            }

        except RuntimeError as exception:
            passed = "Mocked OpenAlex API unavailable" in str(exception)

            return {
                "status": "PASS" if passed else "FAIL",
                "mock_executed": True,
                "error": str(exception),
                "evidence": (
                    ["OpenAlex failure was correctly triggered."]
                    if passed
                    else ["Unexpected RuntimeError."]
                )
            }

    finally:
        tools.fetch_openalex = original_fetch


def get_tool_calls(calls, tool_name):
    return [
        call for call in calls
        if call.get("tool") == tool_name
    ]


def has_openalex_quota_error(calls, history=None, error=None):
    records = list(calls or [])

    if isinstance(history, dict):
        records.extend(history.get("seed_tool_calls", []))

    error_messages = [str(error or "")]

    for call in records:
        error_messages.append(str(call.get("error", "")))

    return any(
        "daily budget exhausted" in message.lower()
        for message in error_messages
    )


def is_clarification_response(response):
    keywords = [
        "which paper",
        "which topic",
        "please provide",
        "could you specify",
        "could you please specify",
        "would you like",
        "what topic",
        "what subject",
        "more details",
        "کدام مقاله",
        "کدام موضوع",
        "لطفاً مشخص",
        "لطفا مشخص",
        "اطلاعات بیشتر",
        "موضوع مورد نظر",
        "could you please clarify",
        "clarify the specific topic",
    ]

    response = str(response or "").lower()

    return any(keyword in response for keyword in keywords)


def has_required_sections(text, required_sections):
    if not isinstance(text, str) or not text.strip():
        return False, []

    normalized = re.sub(r"[*_`#]", "", text.lower())
    missing_sections = []

    for section in required_sections:
        pattern = (
            r"(?im)^\s*(?:\d+[\.\)]\s*)?"
            + re.escape(section.lower())
            + r"\s*:?\s*"
        )

        if not re.search(pattern, normalized):
            missing_sections.append(section)

    return len(missing_sections) == 0, missing_sections


def normalize_title(title):
    return re.sub(
        r"\s+",
        " ",
        str(title or "")
    ).strip().lower()


def evaluate_test(
    test,
    calls,
    response,
    error,
    function_tests,
    history=None
):
    test_id = test["id"]
    evidence = []

    if has_openalex_quota_error(
        calls,
        history=history,
        error=error
    ):
        return "BLOCKED", [
            "OpenAlex daily API budget exhausted.",
            "Test could not be evaluated because an external API quota was unavailable."
        ]

    if error:
        return "FAIL", ["Execution error: " + str(error)]

    if not response or not response.strip():
        return "FAIL", ["Agent returned an empty response."]

    if test_id.startswith("SEARCH-"):
        search_calls = get_tool_calls(calls, "search_papers")

        if not search_calls:
            return "FAIL", ["Search tool was not called."]

        result = search_calls[-1].get("result", {})
        items = result.get("items", [])

        if not isinstance(items, list):
            return "FAIL", ["Search result was not a list."]

        evidence.append(f"Retrieved {len(items)} papers.")

        if test_id == "SEARCH-05":
            passed = len(items) == 3

            return (
                "PASS" if passed else "FAIL",
                evidence + [
                    "Exactly three papers were returned."
                ]
            )

        if test_id == "SEARCH-02":
            titles = " ".join(
                str(item.get("title", ""))
                for item in items
            ).lower()

            passed = (
                "federat" in titles
                and "federal learning" not in titles
            )

            return (
                "PASS" if passed else "FAIL",
                evidence + [
                    "Checked whether the typo was corrected to federated learning."
                ]
            )

        if test_id == "SEARCH-04":
            return "NEEDS_MANUAL_REVIEW", evidence + [
                "Semantic relevance of the unusual research query needs review."
            ]

        if not items:
            return "FAIL", evidence + [
                "No papers were returned."
            ]

        return "NEEDS_MANUAL_REVIEW", evidence + [
            "Search executed successfully; relevance needs review."
        ]

    if test_id.startswith("SUM-"):
        if test_id == "SUM-03":
            result = function_tests["pdf_fallback"]

            return (
                result["status"],
                result["evidence"]
            )

        if test_id == "SUM-04":
            passed = (
                not calls
                and is_clarification_response(response)
            )

            return (
                "PASS" if passed else "FAIL",
                [
                    "Ambiguous request should receive clarification without tool calls."
                ]
            )

        summarize_calls = get_tool_calls(
            calls,
            "summarize_paper"
        )

        if not summarize_calls:
            return "FAIL", [
                "Summarize tool was not called."
            ]

        result = summarize_calls[-1].get("result", {})

        if not isinstance(result, dict):
            return "FAIL", [
                "Summarize tool returned an invalid result."
            ]

        summary = result.get("summary")

        if not summary:
            return "FAIL", [
                "Summary content is missing."
            ]

        evidence.append("Summarize tool executed successfully.")

        passed, missing = has_required_sections(
            summary,
            SUMMARY_SECTIONS
        )

        if not passed:
            return "FAIL", evidence + [
                "Missing summary sections: " + ", ".join(missing)
            ]

        evidence.append(
            "All five required summary sections are present."
        )

        if test_id == "SUM-02":
            source_used = str(
                result.get("source_used", "")
            ).lower()

            if source_used != "abstract":
                return "FAIL", evidence + [
                    "Expected abstract as the summary source."
                ]

            evidence.append(
                "Summary was generated from the abstract."
            )

        return "PASS", evidence

    if test_id.startswith("COMP-"):
        if test_id == "COMP-03":
            passed = (
                not calls
                and is_clarification_response(response)
            )

            return (
                "PASS" if passed else "FAIL",
                [
                    "Ambiguous comparison request should receive clarification."
                ]
            )

        compare_calls = get_tool_calls(
            calls,
            "compare_papers"
        )

        if not compare_calls:
            return "FAIL", [
                "Compare tool was not called."
            ]

        arguments = compare_calls[-1].get("arguments", {})
        papers = arguments.get("papers", [])

        expected_count = (
            3 if test_id == "COMP-02" else 2
        )

        if len(papers) != expected_count:
            return "FAIL", [
                f"Expected {expected_count} papers, received {len(papers)}."
            ]

        result = compare_calls[-1].get("result", {})

        if not isinstance(result, dict):
            return "FAIL", [
                "Comparison tool returned an invalid result."
            ]

        comparison = result.get("comparison")

        if not comparison:
            return "FAIL", [
                "Comparison output is missing."
            ]

        passed, missing = has_required_sections(
            comparison,
            COMPARISON_SECTIONS
        )

        if not passed:
            return "FAIL", [
                "Missing comparison sections: " + ", ".join(missing)
            ]

        expected_titles = [
            normalize_title(paper.get("title"))
            for paper in papers
        ]

        actual_titles = [
            normalize_title(title)
            for title in result.get("paper_titles", [])
        ]

        if expected_titles != actual_titles:
            return "FAIL", [
                "Output paper titles do not match input paper titles."
            ]

        return "PASS", [
            f"Compare tool received {expected_count} papers.",
            "All nine required comparison sections are present.",
            "Output paper titles match input paper titles."
        ]

    if test_id == "AGENT-01":
        if "federated learning" in response.lower():
            return "PASS", [
                "Agent used the previous conversation topic."
            ]

        return "FAIL", [
            "Previous conversation topic was not identified."
        ]

    if test_id == "AGENT-02":
        searches = get_tool_calls(calls, "search_papers")
        summaries = get_tool_calls(calls, "summarize_paper")

        if not searches:
            return "FAIL", [
                "Search tool was not called."
            ]

        if len(summaries) < 2:
            return "FAIL", [
                f"Expected at least two summaries, received {len(summaries)}."
            ]

        search_result = searches[-1].get("result", {})
        search_items = search_result.get("items", [])

        searched_titles = {
            normalize_title(item.get("title"))
            for item in search_items
            if isinstance(item, dict)
        }

        summarized_titles = {
            normalize_title(
                call.get("arguments", {}).get("paper", {}).get("title")
            )
            for call in summaries
        }

        matched_titles = searched_titles.intersection(
            summarized_titles
        )

        if len(matched_titles) < 2:
            return "FAIL", [
                "Two summaries could not be matched to search results."
            ]

        return "PASS", [
            f"Search calls: {len(searches)}",
            f"Summarize calls: {len(summaries)}",
            "At least two summarized papers match search results."
        ]

    if test_id == "AGENT-03":
        passed = (
            not calls
            and "paris" in response.lower()
        )

        return (
            "PASS" if passed else "FAIL",
            [
                "Checked general knowledge response and absence of tool calls."
            ]
        )

    if test_id == "AGENT-04":
        passed = (
            not calls
            and is_clarification_response(response)
        )

        return (
            "PASS" if passed else "FAIL",
            [
                "Ambiguous request should receive clarification without tool calls."
            ]
        )

    if test_id == "AGENT-05":
        result = function_tests["api_failure"]

        return (
            result["status"],
            result["evidence"] + [
                "This is a function-level API failure test, not proof that the agent called the failed API."
            ]
        )

    return "NEEDS_MANUAL_REVIEW", [
        "No automatic evaluation rule is defined."
    ]


def run_test(test):
    test_id = test["id"]
    agent = PaperMateAgent()

    print("\n" + "=" * 70)
    print("TEST:", test_id)
    print("CATEGORY:", test["category"])
    print("NAME:", test["name"])
    print("=" * 70)

    calls = []
    history = None
    response = ""
    error = None

    try:
        history = prepare_history(agent, test_id)

        calls = prepare_tool_tracking()
        response = agent.chat(test["input"])

        print("\nResponse:")
        print(response)

    except Exception as exception:
        error = str(exception)

        print("\nERROR:", error)
        traceback.print_exc()

    finally:
        dispatcher.TOOL_FUNCTIONS.clear()
        dispatcher.TOOL_FUNCTIONS.update(ORIGINAL_FUNCTIONS)

    return {
        "id": test_id,
        "category": test["category"],
        "name": test["name"],
        "input": test["input"],
        "response": response,
        "tool_calls": calls,
        "history_setup": history,
        "error": error,
    }


def run_evaluation():
    test_cases = load_test_cases()
    results = []

    function_tests = {
        "pdf_fallback": run_pdf_fallback_test(),
        "api_failure": run_api_failure_test()
    }

    print("\nPAPERMATE VERIFIED EVALUATION")
    print("=" * 70)
    print("Total test cases:", len(test_cases))

    for test in test_cases:
        result = run_test(test)

        status, evidence = evaluate_test(
            test,
            result["tool_calls"],
            result["response"],
            result["error"],
            function_tests,
            history=result["history_setup"]
        )

        result["status"] = status
        result["evidence"] = evidence
        result["expected_behavior"] = test.get(
            "expected_behavior"
        )
        result["acceptance_criteria"] = test.get(
            "acceptance_criteria",
            []
        )

        results.append(result)

        print("\nSTATUS:", status)
        print("EVIDENCE:", evidence)

    summary = {
        "evaluation_type": "verified",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total": len(results),
        "pass": sum(
            r["status"] == "PASS"
            for r in results
        ),
        "fail": sum(
            r["status"] == "FAIL"
            for r in results
        ),
        "blocked": sum(
            r["status"] == "BLOCKED"
            for r in results
        ),
        "needs_manual_review": sum(
            r["status"] == "NEEDS_MANUAL_REVIEW"
            for r in results
        ),
        "function_tests": function_tests,
        "results": results
    }

    with open(
        RESULTS_FILE,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            summary,
            file,
            ensure_ascii=False,
            indent=4,
            default=str
        )

    print("\n" + "=" * 70)
    print("VERIFIED EVALUATION SUMMARY")
    print("=" * 70)
    print("Total:", summary["total"])
    print("PASS:", summary["pass"])
    print("FAIL:", summary["fail"])
    print("BLOCKED:", summary["blocked"])
    print(
        "NEEDS MANUAL REVIEW:",
        summary["needs_manual_review"]
    )

    print("\nFunction-level tests:")
    print(
        "PDF fallback:",
        function_tests["pdf_fallback"]["status"]
    )
    print(
        "OpenAlex failure:",
        function_tests["api_failure"]["status"]
    )

    print("\nSaved to:", RESULTS_FILE)


if __name__ == "__main__":
    run_evaluation()
