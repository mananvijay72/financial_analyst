from model.event_extraction import EventExtraction

from llm.llm_client import LLMClient

client = LLMClient()

# prompt = "Apple's stock surged by 5% after the launch of the new iPhone."
prompt = "The weather is nice today."
response = client.generate_content(
    model="gemini-2.5-pro",
    contents=f"Analyze if the text describes a quantitative (stock and crypto related) event: {prompt}",
    config={
        "response_mime_type": "application/json",
        "response_schema": EventExtraction,
    },
)
# Use the response as a JSON string.
print(response.text)

# Use instantiated objects.
