import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")

if api_key is None:
    raise RuntimeError("GEMINI_API_KEY not found")

# Create Gemini client
client = genai.Client(api_key=api_key)

# Create argument parser
parser = argparse.ArgumentParser(description="Chatbot CLI tool")

# Positional argument
parser.add_argument(
    "user_prompt",
    type=str,
    help="User prompt for Gemini AI"
)

# Optional argument
parser.add_argument(
    "--verbose",
    action="store_true",
    help="Enable verbose output"
)


def main():
    args = parser.parse_args()

    messages: list[types.Content] = [
        types.Content(
            role="user",
            parts=[types.Part(text=args.user_prompt)]
        )
    ]


    for _ in range(20):  # limit iterations

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=[available_functions],
                temperature=0,
            ),
        )

        # -------------------------
        # 1. Add candidates to memory
        # -------------------------
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        # -------------------------
        # 2. Handle function calls
        # -------------------------
        if response.function_calls:

            function_responses = []

            for function_call in response.function_calls:

                function_call_result = call_function(
                    function_call,
                    args.verbose,
                )

                if not function_call_result.parts:
                    raise RuntimeError("No function response parts")

                if function_call_result.parts[0].function_response is None:
                    raise RuntimeError("No function response")

                if (
                    function_call_result.parts[0]
                    .function_response.response
                    is None
                ):
                    raise RuntimeError("No function response data")

                function_responses.append(
                    function_call_result.parts[0]
                )

                if args.verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}"
                    )

            messages.append(
                types.Content(
                    role="user",
                    parts=function_responses,
                )
            )

            continue

        # -------------------------
        # 3. Final answer
        # -------------------------
        print("Final response:")
        print(response.text)
        return

    # -------------------------
    # 4. Safety stop
    # -------------------------
    print("Error: max iterations reached without final response")
    exit(1)


if __name__ == "__main__":
    main()
