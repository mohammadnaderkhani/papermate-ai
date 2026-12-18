
try:
    from .tools import (
        search_papers,
        summarize_paper,
        compare_papers
    )
except ImportError:
    from tools import (
        search_papers,
        summarize_paper,
        compare_papers
    )


TOOL_FUNCTIONS = {
    "search_papers": search_papers,
    "summarize_paper": summarize_paper,
    "compare_papers": compare_papers
}


def execute_tool(tool_name: str, arguments: dict):
    if tool_name not in TOOL_FUNCTIONS:
        raise ValueError(f"Unknown tool: {tool_name}")

    if not isinstance(arguments, dict):
        raise TypeError("Tool arguments must be a dictionary.")

    tool_function = TOOL_FUNCTIONS[tool_name]

    return tool_function(**arguments)
