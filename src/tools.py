
import os
import json
import time
import urllib.parse
import urllib.request
import urllib.error

import pymupdf
from dotenv import load_dotenv
from openai import OpenAI

try:
    from .prompts import (
        SYSTEM_PROMPT,
        SUMMARIZE_PAPER_PROMPT,
        COMPARE_PAPERS_PROMPT
    )
except ImportError:
    from prompts import (
        SYSTEM_PROMPT,
        SUMMARIZE_PAPER_PROMPT,
        COMPARE_PAPERS_PROMPT
    )


load_dotenv()

OPENALEX_API_KEY = os.getenv("OPENALEX_API_KEY")
MODEL_NAME = os.getenv("LLM_MODEL")

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)


def fetch_openalex(url: str, max_retries: int = 5):
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "PaperMate/1.0"}
    )

    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return json.loads(
                    response.read().decode("utf-8")
                )

        except urllib.error.HTTPError as error:
            if error.code == 429:
                error_body = error.read().decode(
                    "utf-8",
                    errors="replace"
                )

                try:
                    details = json.loads(error_body)
                except json.JSONDecodeError:
                    details = {}

                reason = details.get("reason", "unknown")

                if reason == "daily_budget":
                    raise RuntimeError(
                        "OpenAlex daily budget exhausted. "
                        "Wait until the reset time."
                    ) from error

                if attempt == max_retries - 1:
                    raise RuntimeError(
                        "OpenAlex rate limit persists after retries."
                    ) from error

                retry_after = error.headers.get("Retry-After")

                try:
                    wait_time = float(retry_after)
                except (TypeError, ValueError):
                    wait_time = 2 ** attempt

                if wait_time > 30:
                    raise RuntimeError(
                        f"OpenAlex asks us to wait {wait_time} seconds. "
                        "Retry later."
                    ) from error

                print(
                    f"OpenAlex rate limit. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)
                continue

            raise RuntimeError(
                f"OpenAlex API error: {error.code} - {error.reason}"
            ) from error

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Connection error: {error.reason}"
            ) from error

    raise RuntimeError("OpenAlex request failed.")


def reconstruct_abstract(inverted_index: dict):
    if not inverted_index:
        return None

    positions = {}

    for word, indexes in inverted_index.items():
        for index in indexes:
            positions[index] = word

    if not positions:
        return None

    return " ".join(
        positions[index]
        for index in sorted(positions)
    )


def search_papers(query: str, per_page: int = 5):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not isinstance(per_page, int) or isinstance(per_page, bool):
        raise TypeError("per_page must be an integer.")

    if not 1 <= per_page <= 100:
        raise ValueError("per_page must be between 1 and 100.")
    normalized_query = query.strip()

    query_corrections = {
        "federal learning": "federated learning",
        "federal lerning": "federated learning",
        "federated lerning": "federated learning"
    }

    normalized_query = query_corrections.get(
        normalized_query.lower(),
        normalized_query
    )
    candidate_count = min(per_page * 5, 100)

    params = {
        "search": normalized_query,
        "filter": "type:article",
        "per_page": candidate_count
    }

    if OPENALEX_API_KEY:
        params["api_key"] = OPENALEX_API_KEY

    url = (
        "https://api.openalex.org/works?"
        + urllib.parse.urlencode(params)
    )

    data = fetch_openalex(url)

    papers = []

    for work in data.get("results", []):
        authors = [
            authorship.get("author", {}).get("display_name")
            for authorship in work.get("authorships", [])
            if authorship.get("author")
        ]

        abstract = reconstruct_abstract(
            work.get("abstract_inverted_index")
        )

        best_location = work.get("best_oa_location") or {}
        primary_location = work.get("primary_location") or {}

        landing_page_url = (
            best_location.get("landing_page_url")
            or primary_location.get("landing_page_url")
        )

        pdf_url = best_location.get("pdf_url")

        paper = {
            "id": work.get("id"),
            "title": work.get("title"),
            "type": work.get("type"),
            "authors": authors,
            "year": work.get("publication_year"),
            "doi": work.get("doi"),
            "abstract": abstract,
            "open_access": (
                work.get("open_access", {}).get("is_oa", False)
            ),
            "landing_page_url": landing_page_url,
            "pdf_url": pdf_url,
            "pdf_url_available": bool(pdf_url)
        }

        papers.append(paper)

    papers.sort(
        key=lambda paper: paper["abstract"] is not None,
        reverse=True
    )

    return papers[:per_page]


def download_and_extract_pdf(pdf_url: str):
    if not isinstance(pdf_url, str) or not pdf_url.startswith("https://"):
        raise ValueError("A valid HTTPS PDF URL is required.")

    request = urllib.request.Request(
        pdf_url,
        headers={"User-Agent": "PaperMate/1.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        pdf_bytes = response.read(12 * 1024 * 1024 + 1)

    if len(pdf_bytes) > 12 * 1024 * 1024:
        raise ValueError("PDF file is larger than 12 MB.")

    if not pdf_bytes.startswith(b"%PDF"):
        raise ValueError("The downloaded file is not a valid PDF.")

    document = pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    extracted_text = []

    try:
        for page in document:
            extracted_text.append(page.get_text())

            if sum(len(text) for text in extracted_text) >= 30000:
                break
    finally:
        document.close()

    text = "\n".join(extracted_text).strip()

    if len(text) < 200:
        raise ValueError("Not enough readable text was extracted from PDF.")

    return text[:30000]


def get_paper_text(paper: dict):
    pdf_url = paper.get("pdf_url")

    if pdf_url:
        try:
            text = download_and_extract_pdf(pdf_url)
            return text, "pdf_extracted_text"

        except Exception as error:
            print(f"PDF extraction failed: {error}")

    abstract = paper.get("abstract")

    if isinstance(abstract, str) and abstract.strip():
        return abstract.strip(), "abstract"

    raise ValueError(
        "Neither PDF text nor abstract is available for this paper."
    )


def summarize_paper(paper: dict):
    if not isinstance(paper, dict):
        raise TypeError("paper must be a dictionary.")

    title = paper.get("title") or "Unknown title"

    paper_text, source_used = get_paper_text(paper)

    prompt = f"""
{SUMMARIZE_PAPER_PROMPT}

Paper title: {title}

Information source: {source_used}

Paper content:
{paper_text}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    summary = response.choices[0].message.content

    if not summary:
        raise RuntimeError("The model returned an empty summary.")

    return {
        "title": title,
        "source_used": source_used,
        "summary": summary
    }


def compare_papers(papers: list[dict]):
    if not isinstance(papers, list):
        raise TypeError("papers must be a list.")

    if not 2 <= len(papers) <= 3:
        raise ValueError("compare_papers accepts 2 or 3 papers.")

    for index, paper in enumerate(papers):
        if not isinstance(paper, dict):
            raise TypeError(
                f"Paper at index {index} must be a dictionary."
            )

        if not paper.get("title"):
            raise ValueError(
                f"Paper at index {index} has no title."
            )

        if not paper.get("summary"):
            raise ValueError(
                f"Paper at index {index} has no summary."
            )

    papers_content = []

    for index, paper in enumerate(papers, start=1):
        papers_content.append(
            f"""
Paper {index}
Title: {paper["title"]}
Information source: {paper.get("source_used", "unknown")}

Summary:
{paper["summary"]}
"""
        )

    prompt = f"""
{COMPARE_PAPERS_PROMPT}

{"".join(papers_content)}
"""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    comparison = response.choices[0].message.content

    if not comparison:
        raise RuntimeError("The model returned an empty comparison.")

    return {
        "paper_titles": [
            paper["title"] for paper in papers
        ],
        "comparison": comparison
    }


if __name__ == "__main__":
    papers = search_papers(
        "machine learning",
        per_page=2
    )

    summaries = []

    for paper in papers:
        result = summarize_paper(paper)
        summaries.append(result)

    result = compare_papers(summaries)

    print("\nPapers:")
    for title in result["paper_titles"]:
        print("-", title)

    print("\nComparison:\n")
    print(result["comparison"])
