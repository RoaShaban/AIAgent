import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from functions.call_function import available_functions, call_function


def main():

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError("GEMINI_API_KEY not found")

    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser()
    parser.add_argument("user_prompt", type=str)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    messages = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=0,
        tools=[available_functions]
    )

    for _ in range(20):

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=config
        )

        if response.usage_metadata is None:
            raise RuntimeError("Failed API request")

        if args.verbose:
            print(f'User prompt: {args.user_prompt}')
            print(f'Prompt tokens: {response.usage_metadata.prompt_token_count}')
            print(f'Response tokens: {response.usage_metadata.candidates_token_count}')

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if not response.function_calls:
            if response.text:
                print(response.text)
            return

        function_responses = []

        for function_call in response.function_calls:

            function_call_result = call_function(function_call, args.verbose)

            if not function_call_result.parts:
                raise Exception("Empty function result")

            function_response = function_call_result.parts[0].function_response

            if function_response is None or function_response.response is None:
                raise Exception("Invalid function response")

            if args.verbose:
                print(f"-> {function_response.response}")

            function_responses.append(function_call_result.parts[0])

        messages.append(
            types.Content(
                role="user",
                parts=function_responses
            )
        )

    print("Maximum iterations reached without a final response.")
    raise SystemExit(1)


if __name__ == "__main__":
    main()