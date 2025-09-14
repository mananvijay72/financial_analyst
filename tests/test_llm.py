from google.genai import types
from tools.quant_function import QuantFunctions
from datetime import datetime, timedelta
from llm.llm_client import LLMClient

tools = types.Tool(function_declarations= QuantFunctions.FUNCTIONS)
config = types.GenerateContentConfig(tools=[tools])

current_date = datetime.now()

llm_client = LLMClient()  # Create an instance

# Define user prompt
contents = [ 
    types.Content(
        role="user",
        parts=[types.Part(text="You are a helpful assistant that can call functions to fetch stock or crypto data. Assume some parameters by your own if not given. E.g., default crypto second pair to USDT, timeframe 1d, and in stock previous year"
                    f"current_date: {current_date}, Fetch the ohlc info of BTC for one month")]
    )
]

# Send request with function declarations
response = llm_client.generate_content(
    model="gemini-2.5-pro",
    contents=contents,
    config=config,
)

print('response:', response)
print(response.candidates[0].content.parts[0].function_call.args)  # Print the function call arguments
print(response.candidates[0].content.parts[0].function_call.name)  # Print the function call name
