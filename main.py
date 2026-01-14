import os
import argparse
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function
from helper import handle_response


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key == None:
        raise RuntimeError("Missing API key in environment. Make sure it is set in .env!")
    client = genai.Client(api_key=api_key)

    # setting up use of `args.user_prompt`
    parser = argparse.ArgumentParser(description="My Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(20):
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt),
            )
        if len(response.candidates) != 0:
            for con in response.candidates:
                messages.append(con.content)
    
        if response.usage_metadata == None:
            raise RuntimeError("Possible failed API request")
        if args.verbose == True:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")    
        if response.function_calls == None or len(response.function_calls) == 0:
            print(response.text)
            sys.exit()
            return
        function_results = []
        for call in response.function_calls:
            function_call_results = call_function(call, args.verbose)
            if len(function_call_results.parts) == 0:
                raise Exception(f"Error: {function_call_results} has an empty list")
            if function_call_results.parts[0].function_response == None:
                raise Exception(f"Error: {function_call_results} is None")
            if function_call_results.parts[0].function_response.response == None:
                raise Exception(f"Error: {function_call_results} respons field is None")
            function_results.append(function_call_results.parts[0])
            if args.verbose:
                print(f"-> {function_call_results.parts[0].function_response.response}")
        messages.append(types.Content(role="user", parts=function_results))    
    else:
        print("Maximum number of tries were used")
        sys.exit(1)
        return
    
if __name__ == "__main__":
    main()
