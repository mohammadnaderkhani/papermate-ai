
TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "search_papers",
            "description": (
                "Search for academic research papers using OpenAlex. "
                "Returns paper titles, authors, abstracts, publication "
                "years, DOIs, and PDF links."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Academic topic or keywords to search for."
                    },
                    "per_page": {
                        "type": "integer",
                        "description": "Number of papers to return, between 1 and 100."
                    }
                },
                "required": ["query"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_paper",
            "description": (
                "Summarize an academic paper using its metadata and abstract "
                "or extracted PDF text. The paper must come from search_papers."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "paper": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "title": {"type": "string"},
                            "type": {"type": "string"},
                            "authors": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "year": {
                                "type": ["integer", "null"]
                            },
                            "doi": {
                                "type": ["string", "null"]
                            },
                            "abstract": {
                                "type": ["string", "null"]
                            },
                            "open_access": {"type": "boolean"},
                            "landing_page_url": {
                                "type": ["string", "null"]
                            },
                            "pdf_url": {
                                "type": ["string", "null"]
                            },
                            "pdf_url_available": {"type": "boolean"}
                        },
                        "required": [
                            "id",
                            "title",
                            "type",
                            "authors",
                            "year",
                            "doi",
                            "abstract",
                            "open_access",
                            "landing_page_url",
                            "pdf_url",
                            "pdf_url_available"
                        ],
                        "additionalProperties": False
                    }
                },
                "required": ["paper"],
                "additionalProperties": False
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_papers",
            "description": (
                "Compare two or three previously summarized academic papers."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "papers": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "source_used": {"type": "string"},
                                "summary": {"type": "string"}
                            },
                            "required": [
                                "title",
                                "summary"
                            ],
                            "additionalProperties": False
                        },
                        "minItems": 2,
                        "maxItems": 3
                    }
                },
                "required": ["papers"],
                "additionalProperties": False
            }
        }
    }
]
