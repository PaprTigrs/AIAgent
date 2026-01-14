from google.genai import types
from call_function import call_function


def handle_response(response, verbose):
    if not response.function_calls:
        print(response.text)
        return

    function_results = []
        
    for function_call in response.function_calls:
        function_call_results = call_function(function_call, verbose)
        if len(function_call_results.parts) == 0:
            raise Exception(f"Error: {function_call_results} has an empty list")
            pass
        if function_call_results.parts[0].function_response == None:
            raise Exception(f"Error: {function_call_results} is None")
        if function_call_results.parts[0].function_response.response == None:
            raise Exception(f"Error: {function_call_results} respons field is None")
        function_results.append(function_call_results.parts[0])
        if verbose:
            print(f"-> {function_call_results.parts[0].function_response.response}")
