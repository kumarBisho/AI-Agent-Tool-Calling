
import json
from llm import client, MODEL
from agent_tools import TOOLS, TOOL_FUNCTIONS


messages = [
    {
        "role": "system",
        "content": (
            "You are a helpful AI agent. "
            "Use available tools when necessary. "
            "Never invent tool results. "
            "Use the calculator for arithmetic operations."
        )
    }
]


def run_agent(user_input):

    messages.append({
        "role": "user",
        "content": user_input
    })

    for _ in range(10):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            temperature=0.1
        )

        message = response.choices[0].message

        messages.append(
            message.model_dump(exclude_none=True)
        )

        if not message.tool_calls:
            return message.content or ""

        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"\n[Tool] {tool_name}")
                print(f"[Arguments] {arguments}")

                function = TOOL_FUNCTIONS[tool_name]
                result = function(**arguments)

            except Exception as error:
                result = {"error": str(error)}

            print(f"[Result] {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    return "Maximum agent iterations reached."


if __name__ == "__main__":

    print("Local AI Agent Started!")
    print("Type 'exit' to quit.")
    print("Type 'reset' to clear memory.")

    while True:

        query = input("\nYou: ").strip()

        if query.lower() == "exit":
            break

        if query.lower() == "reset":
            del messages[1:]
            print("Memory cleared.")
            continue

        if not query:
            continue

        # Preserve history if execution fails.
        checkpoint = len(messages)

        try:
            answer = run_agent(query)
            print(f"\nAgent: {answer}")

        except Exception as error:
            del messages[checkpoint:]
            print(f"Error: {error}")
