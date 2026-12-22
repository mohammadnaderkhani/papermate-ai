import json
from unittest.mock import patch

from src.agent import PaperMateAgent


def test_agent_stops_after_daily_budget_error():

    agent = PaperMateAgent()

    fake_tool_call = {
        "id": "call_quota_test",
        "type": "function",
        "function": {
            "name": "search_papers",
            "arguments": json.dumps({
                "query": "deep learning",
                "per_page": 2
            })
        }
    }

    fake_message = {
        "role": "assistant",
        "content": None,
        "tool_calls": [fake_tool_call]
    }

    class FakeResponse:
        class Choice:
            message = type(
                "Message",
                (),
                {
                    "tool_calls": [
                        type(
                            "ToolCall",
                            (),
                            {
                                "id": "call_quota_test",
                                "function": type(
                                    "Function",
                                    (),
                                    {
                                        "name": "search_papers",
                                        "arguments": json.dumps({
                                            "query": "deep learning",
                                            "per_page": 2
                                        })
                                    }
                                )()
                            }
                        )()
                    ],
                    "model_dump": lambda self, exclude_none=True: {
                        "role": "assistant",
                        "tool_calls": fake_message["tool_calls"]
                    }
                }
            )()

        choices = [Choice()]

    with patch(
        "src.agent.client.chat.completions.create",
        return_value=FakeResponse()
    ) as mock_llm:

        with patch(
            "src.agent.execute_tool",
            side_effect=RuntimeError(
                "OpenAlex daily budget exhausted. "
                "Wait until the reset time."
            )
        ) as mock_tool:

            result = agent.chat("Find papers about deep learning.")

    assert "daily API budget" in result
    assert mock_tool.call_count == 1
    assert mock_llm.call_count == 1

    print("Quota handling test passed.")