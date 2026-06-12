import os
from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    open_google,
    search_google,
    click_first_result,
    extract_product_answer
)

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

tools = {
    "open_google": open_google,
    "search_google": search_google,
    "click_first_result": click_first_result,
    "extract_product_answer": extract_product_answer
}

SYSTEM_PROMPT = """
You are a browser automation AI agent.

Available tools:
- open_google
- search_google|query
- click_first_result
- extract_product_answer

Rules:
1. First call open_google.
2. Then call search_google|query.
3. Then call click_first_result.
4. Finally call extract_product_answer.
5. Output only one tool call per step.
6. Format: tool_name or tool_name|input.
"""


def ask_llm(history):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": history
            }
        ]
    )

    return response.choices[0].message.content.strip()


def run(task):
    history = task

    for _ in range(8):

        action = ask_llm(history)

        parts = action.split("|")

        tool_name = parts[0].strip()
        tool_input = parts[1].strip() if len(parts) > 1 else None

        if tool_name in tools:

            if tool_name == "extract_product_answer":
                return tools[tool_name](task)

            result = (
                tools[tool_name](tool_input)
                if tool_input
                else tools[tool_name]()
            )

            history += f"\nExecuted: {action}"

    return None


if __name__ == "__main__":

    user_query = input("Ask your question: ")

    result = run(user_query)

    print("\n📦 FINAL RESULT:\n")

    print(f"Question:")
    print(result["query"])

    print("\nRecommended Product:")
    print(result["recommended_product"])

    print("\nPrice:")
    print(result["price"])

    print("\nFor more products visit:")
    print("https://www.flipkart.com")