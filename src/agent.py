
import os
import json
from dotenv import load_dotenv
from openai import OpenAI

try:
    from .schemas import TOOLS_SCHEMA
    from .prompts import SYSTEM_PROMPT
    from .dispatcher import execute_tool
except ImportError:
    from schemas import TOOLS_SCHEMA
    from prompts import SYSTEM_PROMPT
    from dispatcher import execute_tool


load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY")
)

MODEL_NAME = os.getenv("LLM_MODEL")


class PaperMateAgent:

    def __init__(self, max_iterations=5):
        self.max_iterations = max_iterations
        self.messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

    def chat(self, user_input):

        self.messages.append({
            "role": "user",
            "content": user_input
        })

        for iteration in range(self.max_iterations):

            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=self.messages,
                tools=TOOLS_SCHEMA,
                tool_choice="auto"
            )

            message = response.choices[0].message

            if not message.tool_calls:
                assistant_response = message.content or ""
                self.messages.append({
                    "role": "assistant",
                    "content": assistant_response
                })
                return assistant_response

            self.messages.append(
                message.model_dump(exclude_none=True)
            )

            for tool_call in message.tool_calls:

                tool_name = tool_call.function.name

                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"\nExecuting tool: {tool_name}")

                try:
                    result = execute_tool(
                        tool_name,
                        arguments
                    )

                    tool_result = {
                        "success": True,
                        "result": result
                    }

                except Exception as error:
                    error_message = str(error)

                    tool_result = {
                        "success": False,
                        "error": error_message
                    }

                    if "daily budget exhausted" in error_message.lower():
                        self.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": json.dumps(
                                tool_result,
                                ensure_ascii=False
                            )
                        })

                        return (
                            "OpenAlex daily API budget has been exhausted. "
                            "Please try again after the daily quota resets."
                        )

                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(
                        tool_result,
                        ensure_ascii=False,
                        default=str
                    )
                })

        return (
            "I could not complete the request "
            "within the maximum number of tool iterations."
        )
